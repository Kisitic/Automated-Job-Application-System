"""
Agentic browser automation — uses an LLM to see, reason, and act
on web pages via Playwright.

Instead of hardcoded selectors the agent:
  1. Extracts the accessible structure of the page (text, links, buttons, forms)
  2. Sends a snapshot + context to the LLM
  3. Receives a structured action (click, fill, select, upload, done, etc.)
  4. Executes the action via Playwright
  5. Loops until the job is done or max steps are reached
"""

import asyncio
import json
import re
from openai import OpenAI
from config.settings import settings
from config.user_profile import UserProfile
from utils.helpers import setup_logger

logger = setup_logger("ai.browser_agent")

MAX_STEPS = 15  # safety cap per job


# ── page snapshot ──────────────────────────────────────────────────

async def extract_page_snapshot(page) -> str:
    """
    Build a compact text representation of the current page that the
    LLM can reason about.  Includes:
      - URL & title
      - All visible interactive elements (buttons, links, inputs, selects, textareas)
        with an index number so the LLM can refer to them
      - Visible body text (truncated)
    """
    snapshot_js = """
    () => {
        const els = [];
        const seen = new Set();

        // Collect interactive elements
        const selectors = [
            'a[href]', 'button', 'input', 'textarea', 'select',
            '[role="button"]', '[role="link"]', '[role="tab"]',
            '[onclick]', '[data-action]'
        ];

        for (const sel of selectors) {
            for (const el of document.querySelectorAll(sel)) {
                if (seen.has(el)) continue;
                seen.add(el);

                const rect = el.getBoundingClientRect();
                if (rect.width === 0 && rect.height === 0) continue;
                if (el.offsetParent === null && el.tagName !== 'INPUT' && el.type !== 'hidden') continue;

                const tag = el.tagName.toLowerCase();
                const type = el.getAttribute('type') || '';
                const name = el.getAttribute('name') || '';
                const id = el.getAttribute('id') || '';
                const ariaLabel = el.getAttribute('aria-label') || '';
                const placeholder = el.getAttribute('placeholder') || '';
                const text = (el.innerText || '').trim().substring(0, 80);
                const href = el.getAttribute('href') || '';
                const value = (el.value || '').substring(0, 40);

                // For selects, grab options
                let options = '';
                if (tag === 'select') {
                    options = Array.from(el.options)
                        .map(o => o.text.trim())
                        .filter(t => t)
                        .join(' | ');
                }

                let desc = `[${els.length}] <${tag}`;
                if (type) desc += ` type="${type}"`;
                if (name) desc += ` name="${name}"`;
                if (id) desc += ` id="${id}"`;
                if (ariaLabel) desc += ` aria-label="${ariaLabel}"`;
                if (placeholder) desc += ` placeholder="${placeholder}"`;
                if (href) desc += ` href="${href.substring(0, 80)}"`;
                desc += '>';
                if (text) desc += ` "${text}"`;
                if (value) desc += ` value="${value}"`;
                if (options) desc += ` options=[${options}]`;

                els.push(desc);
            }
        }

        // Also scan same-origin iframes (embedded forms)
        try {
            const iframes = document.querySelectorAll('iframe');
            for (const iframe of iframes) {
                try {
                    const iDoc = iframe.contentDocument || iframe.contentWindow?.document;
                    if (!iDoc) continue;
                    for (const sel of selectors) {
                        for (const el of iDoc.querySelectorAll(sel)) {
                            if (seen.has(el)) continue;
                            seen.add(el);
                            const rect = el.getBoundingClientRect();
                            if (rect.width === 0 && rect.height === 0) continue;
                            const tag = el.tagName.toLowerCase();
                            const type = el.getAttribute('type') || '';
                            const name = el.getAttribute('name') || '';
                            const id = el.getAttribute('id') || '';
                            const ariaLabel = el.getAttribute('aria-label') || '';
                            const placeholder = el.getAttribute('placeholder') || '';
                            const text = (el.innerText || '').trim().substring(0, 80);
                            const value = (el.value || '').substring(0, 40);
                            let options = '';
                            if (tag === 'select') {
                                options = Array.from(el.options).map(o => o.text.trim()).filter(t => t).join(' | ');
                            }
                            let desc = `[${els.length}] <${tag}`;
                            if (type) desc += ` type="${type}"`;
                            if (name) desc += ` name="${name}"`;
                            if (id) desc += ` id="${id}"`;
                            if (ariaLabel) desc += ` aria-label="${ariaLabel}"`;
                            if (placeholder) desc += ` placeholder="${placeholder}"`;
                            desc += '> [iframe]';
                            if (text) desc += ` "${text}"`;
                            if (value) desc += ` value="${value}"`;
                            if (options) desc += ` options=[${options}]`;
                            els.push(desc);
                        }
                    }
                } catch(e) { /* cross-origin iframe — skip */ }
            }
        } catch(e) {}

        // Visible text (condensed)
        const bodyText = document.body.innerText || '';
        const lines = bodyText.split('\\n')
            .map(l => l.trim())
            .filter(l => l.length > 0)
            .slice(0, 60)
            .join('\\n');

        return JSON.stringify({
            url: location.href,
            title: document.title,
            elements: els,
            text: lines.substring(0, 3000)
        });
    }
    """
    try:
        raw = await page.evaluate(snapshot_js)
        data = json.loads(raw) if isinstance(raw, str) else raw

        # Also scan cross-origin iframes via Playwright's frame API
        for frame in page.frames[1:]:  # skip main frame (index 0)
            try:
                frame_snapshot = await frame.evaluate(snapshot_js)
                frame_data = json.loads(frame_snapshot) if isinstance(frame_snapshot, str) else frame_snapshot
                frame_url = frame_data.get("url", "")
                # Re-index elements to continue numbering from main snapshot
                base_idx = len(data["elements"])
                for fe in frame_data.get("elements", []):
                    # Rewrite [N] index to continue from main count
                    fe = re.sub(r'^\[\d+\]', f'[{base_idx}]', fe)
                    fe = fe.replace('>',  f'> [iframe:{frame_url[:40]}]', 1)
                    data["elements"].append(fe)
                    base_idx += 1
                # Append frame text
                ft = frame_data.get("text", "")
                if ft:
                    data["text"] += f"\n--- iframe: {frame_url[:60]} ---\n{ft[:1000]}"
            except Exception:
                pass  # frame may have navigated or been detached

        return json.dumps(data)
    except Exception as e:
        logger.warning(f"Snapshot extraction failed: {e}")
        return json.dumps({"url": page.url, "title": "", "elements": [], "text": ""})


# ── LLM decision ──────────────────────────────────────────────────

SYSTEM_PROMPT = """\
You are an AI agent controlling a web browser to apply for a job.
You will receive:
  - CANDIDATE PROFILE (name, email, skills, experience …)
  - JOB INFO (title, company)
  - COVER LETTER (paste into cover-letter fields)
  - PAGE SNAPSHOT (URL, interactive elements with [index], page text)

Decide the SINGLE best next action. Respond with **only** valid JSON, no markdown:

{"action": "<type>", ...params}

Action types:
  click     – {"action":"click","index":<n>,"reason":"..."}
  fill      – {"action":"fill","index":<n>,"value":"...","reason":"..."}
  select    – {"action":"select","index":<n>,"value":"option text","reason":"..."}
  upload    – {"action":"upload","index":<n>,"reason":"..."}  (uploads resume)
  scroll    – {"action":"scroll","direction":"down"|"up","reason":"..."}
  wait      – {"action":"wait","seconds":2,"reason":"..."}
  done      – {"action":"done","success":true|false,"summary":"..."}

Rules:
  - ALWAYS pick ONE action per turn.

  FORM DETECTION (CRITICAL — follow this order):
  1. FIRST, check if the snapshot already contains form fields (input, textarea, select
     with names like first_name, last_name, email, phone, resume, cover_letter, etc.).
     If YES → start filling them immediately. Do NOT click an "Apply" link.
  2. If no form fields are visible, SCROLL DOWN first to check for embedded forms
     below the fold (many sites embed JotForm, Typeform, or Greenhouse forms at the
     bottom of the job page). Scroll at least 2-3 times before concluding no form.
  3. Look for elements marked [iframe] — these are embedded forms. Fill them.
  4. Only click an "Apply" or "Easy Apply" button if NO form fields are visible
     after scrolling the entire page.

  FILLING RULES:
  - For fill: use profile data for name/email/phone/linkedin/github/location fields.
  - "First name" / "first_name" → candidate's first name from profile.
  - "Last name" / "last_name" → candidate's last name from profile.
  - For cover-letter / message textareas: paste the COVER LETTER text.
  - If you see a file-upload input, use upload (the system will attach the resume).
  - Do NOT click Submit/Send unless ALL visible required fields are filled.
  - After submitting, return done with success=true.

  NAVIGATION RULES:
  - If there is an "Apply with Google" or "Sign in with Google" button, click it.
  - If the page has no application form and no Apply button, return done with success=false.
  - Keep reasons short (< 15 words).
  - Return done after at most 12 actions.

  LOOP DETECTION:
  - Look at PREVIOUS ACTIONS. If you see the same URL or same click repeated 2+ times,
    STOP. Return {"action":"done","success":false,"summary":"Stuck in navigation loop"}.
  - If clicking "Apply" navigates away from the form instead of opening one, do NOT
    keep clicking it. Scroll down on the original page to look for an embedded form.
  - If a Google sign-in page shows "blocked" or "rejected", return done with success=false.
"""


def ask_llm(profile: UserProfile, job: dict, cover_letter: str,
            snapshot: str, history: list) -> dict:
    """Send the page snapshot + context to the LLM and get a structured action.
    This is a SYNC function — call via ask_llm_async() from async code
    to avoid blocking the event loop.
    """
    client = OpenAI(api_key=settings.OPENAI_API_KEY)

    user_msg = f"""
CANDIDATE PROFILE:
{profile.get_resume_summary()}
Email: {profile.email}
Phone: {profile.phone}
LinkedIn: {profile.linkedin_url}
GitHub: {profile.github_url}

JOB INFO:
Title: {job.get('title','')}
Company: {job.get('company','')}

COVER LETTER:
{cover_letter[:2000] if cover_letter else '(none)'}

PAGE SNAPSHOT:
{snapshot[:6000]}

PREVIOUS ACTIONS THIS SESSION ({len(history)} so far):
{chr(10).join(history[-6:]) if history else '(none)'}

What is the single best next action? Respond with JSON only.
"""

    try:
        resp = client.chat.completions.create(
            model=settings.LLM_MODEL,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_msg},
            ],
            temperature=0.1,
            max_tokens=300,
        )
        text = resp.choices[0].message.content.strip()
        # Strip markdown fences if present
        text = re.sub(r"^```(?:json)?\s*", "", text)
        text = re.sub(r"\s*```$", "", text)
        return json.loads(text)
    except json.JSONDecodeError:
        logger.error(f"LLM returned non-JSON: {text[:200]}")
        return {"action": "done", "success": False, "summary": "LLM response parse error"}
    except Exception as e:
        logger.error(f"LLM call failed: {e}")
        return {"action": "done", "success": False, "summary": f"LLM error: {e}"}


async def ask_llm_async(profile: UserProfile, job: dict, cover_letter: str,
                        snapshot: str, history: list) -> dict:
    """Run the blocking LLM call in a thread executor so it doesn't
    block the event loop (prevents CancelledError on Windows/Python 3.13).
    Uses asyncio.shield() + retry to survive spurious CancelledErrors.
    """
    import functools
    loop = asyncio.get_event_loop()
    fn = functools.partial(ask_llm, profile, job, cover_letter, snapshot, history)
    for attempt in range(3):
        try:
            return await asyncio.shield(loop.run_in_executor(None, fn))
        except asyncio.CancelledError:
            if attempt < 2:
                logger.warning(f"LLM call cancelled (attempt {attempt+1}/3), retrying...")
                await asyncio.sleep(1)
            else:
                logger.error("LLM call cancelled 3 times, giving up")
                return {"action": "done", "success": False,
                        "summary": "LLM call cancelled (asyncio signal issue)"}


# ── action executor ───────────────────────────────────────────────

async def execute_action(page, action: dict, profile: UserProfile) -> str:
    """Execute a single browser action and return a short status string."""
    act = action.get("action", "done")
    idx = action.get("index")
    reason = action.get("reason", "")

    try:
        if act == "click":
            el = await _get_element_by_index(page, idx)
            if el:
                try:
                    # Scroll into view first to avoid viewport issues
                    await el.scroll_into_view_if_needed(timeout=3000)
                except Exception:
                    pass
                try:
                    await el.click(timeout=8000)
                except Exception as click_err:
                    # Fallback: force JS click when native click fails
                    # (handles sticky headers, viewport issues, overlays)
                    logger.warning(f"  Native click [{idx}] failed, using JS click: {click_err}")
                    try:
                        await el.evaluate("el => el.click()")
                    except Exception as js_err:
                        return f"click [{idx}] failed: {js_err}"
                await asyncio.sleep(2)  # asyncio.sleep is safe even if page navigates
                return f"clicked [{idx}]"
            return f"element [{idx}] not found"

        elif act == "fill":
            el = await _get_element_by_index(page, idx)
            if el:
                value = action.get("value", "")
                await el.fill(value)
                await asyncio.sleep(0.3)
                return f"filled [{idx}] with '{value[:30]}...'"
            return f"element [{idx}] not found"

        elif act == "select":
            el = await _get_element_by_index(page, idx)
            if el:
                value = action.get("value", "")
                await el.select_option(label=value)
                return f"selected [{idx}] → '{value}'"
            return f"element [{idx}] not found"

        elif act == "upload":
            el = await _get_element_by_index(page, idx)
            if el and profile.resume_pdf_path:
                await el.set_input_files(profile.resume_pdf_path)
                return f"uploaded resume to [{idx}]"
            return "upload skipped (no file input or no resume path)"

        elif act == "scroll":
            direction = action.get("direction", "down")
            delta = 600 if direction == "down" else -600
            try:
                await page.evaluate(f"window.scrollBy(0, {delta})")
            except Exception:
                # Fallback to mouse wheel if evaluate fails
                await page.mouse.wheel(0, delta)
            await asyncio.sleep(1)
            return f"scrolled {direction}"

        elif act == "wait":
            secs = min(action.get("seconds", 2), 5)
            await asyncio.sleep(secs)
            return f"waited {secs}s"

        elif act == "done":
            return "agent says done"

        else:
            return f"unknown action: {act}"

    except Exception as e:
        logger.warning(f"Action '{act}' raised {type(e).__name__}: {e}")
        return f"action error: {type(e).__name__}: {e}"


async def _get_element_by_index(page, index: int):
    """
    Re-query interactive elements in the same order as the snapshot
    and return the element at `index`.
    """
    if index is None:
        return None

    js = """
    (targetIdx) => {
        const seen = new Set();
        const selectors = [
            'a[href]', 'button', 'input', 'textarea', 'select',
            '[role="button"]', '[role="link"]', '[role="tab"]',
            '[onclick]', '[data-action]'
        ];
        let i = 0;
        // Search main document
        for (const sel of selectors) {
            for (const el of document.querySelectorAll(sel)) {
                if (seen.has(el)) continue;
                seen.add(el);
                const rect = el.getBoundingClientRect();
                if (rect.width === 0 && rect.height === 0) continue;
                if (el.offsetParent === null && el.tagName !== 'INPUT' && el.type !== 'hidden') continue;
                if (i === targetIdx) return el;
                i++;
            }
        }
        // Search same-origin iframes
        try {
            const iframes = document.querySelectorAll('iframe');
            for (const iframe of iframes) {
                try {
                    const iDoc = iframe.contentDocument || iframe.contentWindow?.document;
                    if (!iDoc) continue;
                    for (const sel of selectors) {
                        for (const el of iDoc.querySelectorAll(sel)) {
                            if (seen.has(el)) continue;
                            seen.add(el);
                            const rect = el.getBoundingClientRect();
                            if (rect.width === 0 && rect.height === 0) continue;
                            if (i === targetIdx) return el;
                            i++;
                        }
                    }
                } catch(e) {}
            }
        } catch(e) {}
        return null;
    }
    """
    try:
        handle = await page.evaluate_handle(js, index)
        el = handle.as_element()
        if el:
            return el

        # Fallback: search cross-origin iframes via Playwright frames
        # Count how many elements were found in main document + same-origin iframes
        main_count_js = """
        () => {
            const seen = new Set();
            const selectors = [
                'a[href]', 'button', 'input', 'textarea', 'select',
                '[role="button"]', '[role="link"]', '[role="tab"]',
                '[onclick]', '[data-action]'
            ];
            let count = 0;
            for (const sel of selectors) {
                for (const el of document.querySelectorAll(sel)) {
                    if (seen.has(el)) continue;
                    seen.add(el);
                    const rect = el.getBoundingClientRect();
                    if (rect.width === 0 && rect.height === 0) continue;
                    if (el.offsetParent === null && el.tagName !== 'INPUT' && el.type !== 'hidden') continue;
                    count++;
                }
            }
            // same-origin iframes
            try {
                for (const iframe of document.querySelectorAll('iframe')) {
                    try {
                        const iDoc = iframe.contentDocument || iframe.contentWindow?.document;
                        if (!iDoc) continue;
                        for (const sel of selectors) {
                            for (const el of iDoc.querySelectorAll(sel)) {
                                if (seen.has(el)) continue;
                                seen.add(el);
                                const rect = el.getBoundingClientRect();
                                if (rect.width === 0 && rect.height === 0) continue;
                                count++;
                            }
                        }
                    } catch(e) {}
                }
            } catch(e) {}
            return count;
        }
        """
        main_count = await page.evaluate(main_count_js)
        if index >= main_count:
            # Element is inside a cross-origin iframe — use Playwright frames
            frame_offset = main_count
            for frame in page.frames[1:]:
                try:
                    frame_handle = await frame.evaluate_handle(js, index - frame_offset)
                    frame_el = frame_handle.as_element()
                    if frame_el:
                        return frame_el
                    # Count elements in this frame to advance offset
                    frame_count = await frame.evaluate("""
                    () => {
                        const seen = new Set();
                        const sels = ['a[href]','button','input','textarea','select',
                                      '[role="button"]','[role="link"]','[role="tab"]',
                                      '[onclick]','[data-action]'];
                        let c = 0;
                        for (const s of sels) {
                            for (const el of document.querySelectorAll(s)) {
                                if (seen.has(el)) continue;
                                seen.add(el);
                                const r = el.getBoundingClientRect();
                                if (r.width === 0 && r.height === 0) continue;
                                c++;
                            }
                        }
                        return c;
                    }
                    """)
                    frame_offset += frame_count
                except Exception:
                    pass
        return None
    except Exception as e:
        logger.warning(f"Element lookup [{index}] failed: {e}")
        return None


# ── main agent loop ───────────────────────────────────────────────

async def run_agent(page, profile: UserProfile, job: dict,
                    cover_letter: str = "", screenshot_fn=None) -> dict:
    """
    Agentic loop: observe → think → act → repeat.
    Automatically switches to new tabs when clicks open them.

    Args:
        page: Playwright page, already navigated to the job URL
        profile: user profile with resume info
        job: job dict (title, company, url …)
        cover_letter: pre-generated cover letter text
        screenshot_fn: async callable(stage) to save a screenshot

    Returns: {"success": bool, "action": str, "details": str, "steps": int}
    """
    history = []
    url_nav_counts = {}  # track navigations to each URL (not scrolls)
    last_url = None  # track last URL to detect actual navigations
    context = page.context  # keep reference to detect new tabs

    # Pre-scroll: discover embedded forms below the fold
    # Many sites (AskVinny, etc.) embed JotForm/Typeform at the bottom
    try:
        # Get full page height and scroll through it
        page_height = await page.evaluate("document.body.scrollHeight")
        viewport_h = await page.evaluate("window.innerHeight")
        if page_height > viewport_h * 1.5:  # page is taller than 1.5 viewports
            logger.info("  Pre-scanning page for embedded forms (scrolling)...")
            # Scroll down in chunks, then back to top
            for y in range(0, min(page_height, viewport_h * 5), viewport_h):
                await page.evaluate(f"window.scrollTo(0, {y})")
                await asyncio.sleep(0.3)
            # Scroll back to top so the LLM sees the page from the beginning
            await page.evaluate("window.scrollTo(0, 0)")
            await asyncio.sleep(0.5)
    except Exception as e:
        logger.debug(f"Pre-scroll failed (non-critical): {e}")

    for step in range(1, MAX_STEPS + 1):
        # Use the most recently opened page in the context
        pages = context.pages
        if pages:
            page = pages[-1]

        try:
            current_url = page.url[:60]
        except Exception:
            current_url = "(detached)"
        logger.info(f"  Agent step {step}/{MAX_STEPS} — {current_url}")

        # Loop detection: only count actual NAVIGATIONS, not scrolls on the same page
        normalized_url = current_url.split('?')[0].rstrip('/')
        if normalized_url != last_url:
            # We actually navigated to a different page
            url_nav_counts[normalized_url] = url_nav_counts.get(normalized_url, 0) + 1
            last_url = normalized_url

        if url_nav_counts.get(normalized_url, 0) >= 3:
            logger.warning(f"  Loop detected: visited {normalized_url} {url_nav_counts[normalized_url]} times — giving up")
            if screenshot_fn:
                try:
                    await screenshot_fn("loop_detected")
                except Exception:
                    pass
            return {
                "success": False,
                "action": "no_form",
                "details": f"Navigation loop detected on {normalized_url}. No application form found.",
                "steps": step,
            }

        # 1) Observe
        try:
            snapshot = await extract_page_snapshot(page)
        except Exception as e:
            logger.warning(f"  Snapshot failed: {e}, trying latest page...")
            pages = context.pages
            if pages:
                page = pages[-1]
                try:
                    await asyncio.sleep(2)
                    snapshot = await extract_page_snapshot(page)
                except Exception as e2:
                    history.append(f"Step {step}: snapshot error — {e2}")
                    continue
            else:
                return {
                    "success": False, "action": "error",
                    "details": "All browser pages closed", "steps": step
                }

        # 2) Think (run LLM in thread to avoid blocking event loop)
        decision = await ask_llm_async(profile, job, cover_letter, snapshot, history)
        act = decision.get("action", "done")
        reason = decision.get("reason", decision.get("summary", ""))
        logger.info(f"  → LLM decision: {act} — {reason}")

        # 3) Early exit
        if act == "done":
            success = decision.get("success", False)
            summary = decision.get("summary", "")
            if screenshot_fn:
                try:
                    await screenshot_fn("done")
                except Exception:
                    pass
            return {
                "success": success,
                "action": "applied" if success else "no_form",
                "details": summary or ("Application submitted" if success
                                       else "No application form found"),
                "steps": step,
            }

        # 4) Act
        pages_before = len(context.pages)
        try:
            status = await execute_action(page, decision, profile)
        except asyncio.CancelledError:
            logger.warning(f"  Action '{act}' was cancelled (spurious signal), retrying...")
            await asyncio.sleep(1)
            try:
                status = await execute_action(page, decision, profile)
            except asyncio.CancelledError:
                status = f"action cancelled twice (signal issue)"
        history.append(f"Step {step}: {act} — {status}")
        logger.info(f"  → Result: {status}")

        # Check if a new tab was opened and switch to it
        try:
            await asyncio.sleep(1.5)  # use asyncio.sleep instead of page method
        except BaseException:
            pass
        pages_after = context.pages
        if len(pages_after) > pages_before:
            page = pages_after[-1]
            try:
                await asyncio.sleep(2)
            except BaseException:
                pass
            logger.info(f"  → Switched to new tab: {page.url[:60]}")
        else:
            page_closed = True
            try:
                page_closed = page.is_closed()
            except Exception:
                pass

            if not page_closed:
                # Page might have navigated — wait for it to stabilize
                await asyncio.sleep(1)
            else:
                # Original page closed — switch to latest available page
                if context.pages:
                    page = context.pages[-1]
                    logger.info(f"  → Original page closed, using: {page.url[:60]}")
                else:
                    return {
                        "success": False, "action": "error",
                        "details": "All browser pages closed", "steps": step
                    }

        # Optional mid-step screenshot
        if screenshot_fn and step % 3 == 0:
            try:
                await screenshot_fn(f"step_{step}")
            except Exception:
                pass

        await asyncio.sleep(1)

    # Exhausted steps
    if screenshot_fn:
        try:
            await screenshot_fn("max_steps")
        except Exception:
            pass
    return {
        "success": False,
        "action": "max_steps",
        "details": f"Reached {MAX_STEPS} steps without completing. Last: {history[-1] if history else '?'}",
        "steps": MAX_STEPS,
    }
