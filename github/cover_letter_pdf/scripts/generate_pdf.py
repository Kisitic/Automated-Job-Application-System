#!/usr/bin/env python3
"""
Cover Letter PDF Generator
==========================
Converts cover letter text into a professionally formatted PDF.
Supports multiple visual styles and customizable layout options.

Usage:
    python generate_pdf.py --job-id 14
    python generate_pdf.py --job-id 14 --style modern
    python generate_pdf.py --text "Dear Hiring Manager..." --name "Isaac Izunna" --output letter.pdf
    python generate_pdf.py --job-id 14 --style executive --accent-color "0,51,102"

Styles: classic, modern, executive, minimal
"""

import argparse
import sys
import os
from pathlib import Path
from datetime import datetime

# Ensure project root is importable
# scripts/ -> cover_letter_pdf/ -> github/ -> project root
PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

try:
    from fpdf import FPDF
except ImportError:
    print("ERROR: fpdf2 is required. Install with: pip install fpdf2")
    sys.exit(1)


# ──────────────────────────────────────────────────────────────
#  Color palettes for each style
# ──────────────────────────────────────────────────────────────

STYLE_PALETTES = {
    "classic": {
        "name_color": (0, 0, 0),
        "contact_color": (80, 80, 80),
        "divider_color": (0, 0, 0),
        "heading_color": (0, 0, 0),
        "body_color": (30, 30, 30),
        "accent_color": (0, 0, 0),
        "divider_width": 0.4,
    },
    "modern": {
        "name_color": (0, 102, 204),
        "contact_color": (100, 100, 100),
        "divider_color": (0, 102, 204),
        "heading_color": (0, 102, 204),
        "body_color": (40, 40, 40),
        "accent_color": (0, 102, 204),
        "divider_width": 0.8,
    },
    "executive": {
        "name_color": (0, 51, 102),
        "contact_color": (80, 80, 80),
        "divider_color": (0, 51, 102),
        "heading_color": (0, 51, 102),
        "body_color": (30, 30, 30),
        "accent_color": (178, 143, 64),
        "divider_width": 1.0,
    },
    "minimal": {
        "name_color": (50, 50, 50),
        "contact_color": (130, 130, 130),
        "divider_color": (200, 200, 200),
        "heading_color": (50, 50, 50),
        "body_color": (60, 60, 60),
        "accent_color": (150, 150, 150),
        "divider_width": 0.3,
    },
}


# ──────────────────────────────────────────────────────────────
#  CoverLetterPDF class
# ──────────────────────────────────────────────────────────────

class CoverLetterPDF:
    """
    Professional cover letter PDF generator with multiple style presets.

    Parameters
    ----------
    style : str
        Visual style: "classic", "modern", "executive", or "minimal".
    accent_color : tuple[int,int,int] | None
        Override the accent/divider color as (R, G, B).
    font_family : str
        Base font: "Helvetica", "Times", or "Courier".
    font_size : int
        Body text font size (default 11).
    margin : float
        Page margins in mm (default 25).
    """

    def __init__(
        self,
        style: str = "modern",
        accent_color: tuple = None,
        font_family: str = "Helvetica",
        font_size: int = 11,
        margin: float = 25,
    ):
        self.style = style if style in STYLE_PALETTES else "modern"
        self.palette = STYLE_PALETTES[self.style].copy()
        if accent_color:
            self.palette["accent_color"] = accent_color
            self.palette["divider_color"] = accent_color
            self.palette["name_color"] = accent_color
            self.palette["heading_color"] = accent_color
        self.font_family = font_family
        self.font_size = font_size
        self.margin = margin

    @staticmethod
    def _sanitize_text(text: str) -> str:
        """Replace Unicode characters that built-in PDF fonts can't render."""
        replacements = {
            "\u2018": "'", "\u2019": "'",   # smart single quotes
            "\u201c": '"', "\u201d": '"',   # smart double quotes
            "\u2013": "-", "\u2014": "--",  # en-dash, em-dash
            "\u2026": "...",                 # ellipsis
            "\u00a0": " ",                   # non-breaking space
            "\u2022": "-",                   # bullet
            "\u00b7": "-",                   # middle dot
            "\u2010": "-",                   # hyphen
            "\u2011": "-",                   # non-breaking hyphen
            "\u2032": "'",                   # prime
            "\u2033": '"',                   # double prime
        }
        for char, replacement in replacements.items():
            text = text.replace(char, replacement)
        # Fallback: strip any remaining non-latin1 characters
        return text.encode("latin-1", errors="replace").decode("latin-1")

    def generate(
        self,
        cover_letter_text: str,
        full_name: str,
        email: str = "",
        phone: str = "",
        linkedin_url: str = "",
        portfolio_url: str = "",
        job_title: str = "",
        company_name: str = "",
        company_location: str = "",
        date_str: str = "",
        output_path: str = "cover_letter.pdf",
    ) -> str:
        """
        Generate the PDF and save to output_path.

        Returns the absolute path to the generated file.
        """
        pdf = FPDF()
        pdf.add_page()
        pdf.set_auto_page_break(auto=True, margin=self.margin)
        pdf.set_margins(self.margin, self.margin, self.margin)

        pal = self.palette
        fam = self.font_family

        # ── Header: Full name ──
        pdf.set_font(fam, "B", 24)
        pdf.set_text_color(*pal["name_color"])
        pdf.cell(0, 13, full_name, new_x="LMARGIN", new_y="NEXT", align="L")

        # ── Contact info line ──
        pdf.set_font(fam, "", 9)
        pdf.set_text_color(*pal["contact_color"])
        parts = [p for p in [email, phone, linkedin_url, portfolio_url] if p]
        contact_line = "  |  ".join(parts)
        pdf.cell(0, 6, contact_line, new_x="LMARGIN", new_y="NEXT", align="L")

        # ── Divider line ──
        pdf.ln(5)
        pdf.set_draw_color(*pal["divider_color"])
        pdf.set_line_width(pal["divider_width"])
        y = pdf.get_y()
        pdf.line(self.margin, y, 210 - self.margin, y)

        # Executive style: add a second thin accent line
        if self.style == "executive":
            pdf.set_draw_color(*pal["accent_color"])
            pdf.set_line_width(0.3)
            pdf.line(self.margin, y + 2, 210 - self.margin, y + 2)
            pdf.ln(6)
        else:
            pdf.ln(4)

        # ── Date ──
        pdf.set_text_color(*pal["body_color"])
        pdf.set_font(fam, "", self.font_size)
        if not date_str:
            date_str = datetime.now().strftime("%B %d, %Y")
        pdf.cell(0, 7, date_str, new_x="LMARGIN", new_y="NEXT")
        pdf.ln(3)

        # ── Recipient / Job Reference ──
        if job_title or company_name:
            pdf.set_font(fam, "B", self.font_size)
            pdf.set_text_color(*pal["heading_color"])
            if job_title:
                pdf.cell(0, 7, f"RE: {job_title}", new_x="LMARGIN", new_y="NEXT")
            pdf.set_font(fam, "", self.font_size)
            pdf.set_text_color(*pal["body_color"])
            if company_name:
                pdf.cell(0, 7, company_name, new_x="LMARGIN", new_y="NEXT")
            if company_location:
                pdf.cell(0, 7, company_location, new_x="LMARGIN", new_y="NEXT")
            pdf.ln(5)

        # ── Cover letter body ──
        pdf.set_font(fam, "", self.font_size)
        pdf.set_text_color(*pal["body_color"])

        paragraphs = cover_letter_text.strip().split("\n\n")
        for para in paragraphs:
            clean = self._sanitize_text(para.strip().replace("\n", " "))
            if not clean:
                continue

            # Detect signature block (starts with "Best regards" etc.)
            lower = clean.lower()
            is_sign = any(
                lower.startswith(s)
                for s in [
                    "best regards", "sincerely", "kind regards",
                    "warm regards", "thank you", "yours truly",
                    "respectfully",
                ]
            )

            if is_sign:
                # Render closing + signature lines individually
                lines = para.strip().split("\n")
                pdf.ln(3)
                for line in lines:
                    line = self._sanitize_text(line.strip())
                    if not line:
                        continue
                    pdf.cell(0, 7, line, new_x="LMARGIN", new_y="NEXT")
            else:
                # Body paragraph with line spacing
                pdf.multi_cell(0, 6.5, clean)
                pdf.ln(3)

        # ── Save ──
        out = Path(output_path)
        out.parent.mkdir(parents=True, exist_ok=True)
        pdf.output(str(out))
        return str(out.resolve())


# ──────────────────────────────────────────────────────────────
#  Database integration helper
# ──────────────────────────────────────────────────────────────

def generate_from_job_id(
    job_id: int,
    style: str = "modern",
    accent_color: tuple = None,
    font_family: str = "Helvetica",
    output_dir: str = None,
) -> str:
    """
    Pull job + profile from the CV Applier database and generate a PDF.
    Returns the absolute path to the generated file.
    """
    from database.models import db
    from config.user_profile import UserProfile

    job = db.get_job_by_id(job_id)
    if not job:
        raise ValueError(f"Job #{job_id} not found in database.")
    if not job.cover_letter:
        raise ValueError(
            f"No cover letter saved for job #{job_id}. "
            "Generate one first with: python cli.py cover-letter {job_id}"
        )

    profile = UserProfile.load()

    if output_dir is None:
        output_dir = str(PROJECT_ROOT / "data" / "cover_letters")

    safe = lambda s: "".join(c for c in s if c.isalnum() or c in " _-").strip()
    filename = f"Cover_Letter_{safe(job.company)}_{safe(job.title)}.pdf"
    output_path = str(Path(output_dir) / filename)

    gen = CoverLetterPDF(
        style=style,
        accent_color=accent_color,
        font_family=font_family,
    )

    result = gen.generate(
        cover_letter_text=job.cover_letter,
        full_name=profile.full_name,
        email=profile.email,
        phone=profile.phone,
        linkedin_url=profile.linkedin_url,
        portfolio_url=profile.portfolio_url,
        job_title=job.title,
        company_name=job.company,
        company_location=job.location or "",
        output_path=output_path,
    )

    return result


# ──────────────────────────────────────────────────────────────
#  CLI entry point
# ──────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(
        description="Generate professional cover letter PDFs",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python generate_pdf.py --job-id 14
  python generate_pdf.py --job-id 14 --style executive
  python generate_pdf.py --job-id 14 --style modern --font Times
  python generate_pdf.py --text "Dear Hiring Manager..." --name "Isaac Izunna" -o letter.pdf
  python generate_pdf.py --job-id 14 --accent-color "0,51,102"
        """,
    )

    # Source: either --job-id or --text
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--job-id", type=int, help="Job ID from database")
    source.add_argument("--text", type=str, help="Cover letter text (inline or @filepath)")

    # Formatting
    parser.add_argument(
        "--style", choices=["classic", "modern", "executive", "minimal"],
        default="modern", help="Visual style preset (default: modern)",
    )
    parser.add_argument("--font", default="Helvetica",
                        choices=["Helvetica", "Times", "Courier"],
                        help="Font family (default: Helvetica)")
    parser.add_argument("--accent-color", default=None,
                        help="Accent color as 'R,G,B' e.g. '0,102,204'")

    # Profile overrides (for --text mode)
    parser.add_argument("--name", default="", help="Full name")
    parser.add_argument("--email", default="", help="Email address")
    parser.add_argument("--phone", default="", help="Phone number")
    parser.add_argument("--job-title", default="", help="Job title for header")
    parser.add_argument("--company", default="", help="Company name for header")

    # Output
    parser.add_argument("-o", "--output", default=None, help="Output file path")

    args = parser.parse_args()

    # Parse accent color
    accent = None
    if args.accent_color:
        try:
            accent = tuple(int(x.strip()) for x in args.accent_color.split(","))
        except ValueError:
            print("ERROR: --accent-color must be 'R,G,B' e.g. '0,102,204'")
            sys.exit(1)

    # ── Generate from database ──
    if args.job_id is not None:
        try:
            out_dir = str(Path(args.output).parent) if args.output else None
            result = generate_from_job_id(
                job_id=args.job_id,
                style=args.style,
                accent_color=accent,
                font_family=args.font,
                output_dir=out_dir,
            )
            print(f"✅ Cover letter PDF generated!")
            print(f"   Style:  {args.style}")
            print(f"   Font:   {args.font}")
            print(f"   Output: {result}")
        except ValueError as e:
            print(f"ERROR: {e}")
            sys.exit(1)

    # ── Generate from raw text ──
    else:
        text = args.text
        # Support @filepath syntax
        if text.startswith("@"):
            filepath = Path(text[1:])
            if not filepath.exists():
                print(f"ERROR: File not found: {filepath}")
                sys.exit(1)
            text = filepath.read_text(encoding="utf-8")

        name = args.name
        if not name:
            # Try loading from profile
            try:
                from config.user_profile import UserProfile
                profile = UserProfile.load()
                name = profile.full_name
                args.email = args.email or profile.email
                args.phone = args.phone or profile.phone
            except Exception:
                name = "Applicant"

        output_path = args.output or "cover_letter.pdf"

        gen = CoverLetterPDF(
            style=args.style,
            accent_color=accent,
            font_family=args.font,
        )
        result = gen.generate(
            cover_letter_text=text,
            full_name=name,
            email=args.email,
            phone=args.phone,
            job_title=args.job_title,
            company_name=args.company,
            output_path=output_path,
        )
        print(f"✅ Cover letter PDF generated!")
        print(f"   Style:  {args.style}")
        print(f"   Font:   {args.font}")
        print(f"   Output: {result}")


if __name__ == "__main__":
    main()
