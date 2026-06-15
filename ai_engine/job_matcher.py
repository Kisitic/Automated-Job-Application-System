"""
AI-powered job matching engine.
Scores how well a job matches your profile and preferences.
"""

from openai import OpenAI

from config.settings import settings
from config.user_profile import UserProfile
from utils.helpers import setup_logger

logger = setup_logger("ai.matcher")


class JobMatcher:
    """Uses LLM to score job-to-profile match quality."""

    def __init__(self):
        self.client = None
        if settings.OPENAI_API_KEY:
            self.client = OpenAI(api_key=settings.OPENAI_API_KEY)

    def score_job(self, job: dict, profile: UserProfile) -> dict:
        """
        Score a job against the user's profile.
        Returns: {"score": float, "reasons": str, "skills_matched": str, "skills_missing": str}
        """
        if not self.client:
            return self._basic_score(job, profile)

        try:
            prompt = f"""You are a job matching expert. Score how well this job matches the candidate's profile.

CANDIDATE PROFILE:
{profile.get_resume_summary()}

Desired titles: {', '.join(profile.desired_titles)}
Desired locations: {', '.join(profile.desired_locations)}
Remote preference: {profile.remote_preference}
Salary range: ${profile.desired_salary_min:,} - ${profile.desired_salary_max:,}

JOB LISTING:
Title: {job.get('title', '')}
Company: {job.get('company', '')}
Location: {job.get('location', '')}
Salary: {job.get('salary_text', 'Not specified')}
Description: {job.get('description', '')[:2000]}

Respond in this EXACT JSON format (no other text):
{{
    "score": <0-100 integer>,
    "reasons": "<2-3 sentence explanation of the match quality>",
    "skills_matched": "<comma-separated list of matching skills>",
    "skills_missing": "<comma-separated list of required skills the candidate lacks>"
}}"""

            response = self.client.chat.completions.create(
                model=settings.LLM_MODEL,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.3,
                max_tokens=500,
            )

            import json
            result_text = response.choices[0].message.content.strip()
            # Handle markdown code blocks
            if result_text.startswith("```"):
                result_text = result_text.split("```")[1]
                if result_text.startswith("json"):
                    result_text = result_text[4:]
            result = json.loads(result_text)
            return {
                "score": float(result.get("score", 0)),
                "reasons": result.get("reasons", ""),
                "skills_matched": result.get("skills_matched", ""),
                "skills_missing": result.get("skills_missing", ""),
            }

        except Exception as e:
            logger.error(f"AI scoring error: {e}")
            return self._basic_score(job, profile)

    def _basic_score(self, job: dict, profile: UserProfile) -> dict:
        """Fallback scoring without AI — simple keyword matching."""
        score = 0
        reasons = []
        matched = []
        missing = []

        title = job.get("title", "").lower()
        description = (job.get("description", "") + " " + title).lower()

        # Title match
        for desired in profile.desired_titles:
            if desired.lower() in title:
                score += 30
                reasons.append(f"Title matches '{desired}'")
                break

        # Skills match
        for skill in profile.skills:
            if skill.lower() in description:
                score += 5
                matched.append(skill)
            else:
                missing.append(skill)

        # Cap skill score contribution
        score = min(score, 80)

        # Location match
        job_location = job.get("location", "").lower()
        if job.get("remote") and profile.remote_preference in ["remote", "flexible"]:
            score += 10
            reasons.append("Remote position matches preference")
        else:
            for loc in profile.desired_locations:
                if loc.lower() in job_location:
                    score += 10
                    reasons.append(f"Location matches '{loc}'")
                    break

        # Experience level match
        if profile.years_of_experience > 0:
            if "senior" in title and profile.years_of_experience >= 5:
                score += 10
            elif "junior" in title and profile.years_of_experience < 3:
                score += 10
            elif "mid" in title and 2 <= profile.years_of_experience <= 6:
                score += 10

        score = min(score, 100)

        return {
            "score": score,
            "reasons": "; ".join(reasons) if reasons else "Basic keyword matching",
            "skills_matched": ", ".join(matched),
            "skills_missing": ", ".join(missing[:10]),
        }

    def score_jobs_batch(self, jobs: list, profile: UserProfile) -> list:
        """Score multiple jobs and return sorted by score."""
        scored = []
        for job in jobs:
            result = self.score_job(job, profile)
            job["match_score"] = result["score"]
            job["match_reasons"] = result["reasons"]
            job["skills_matched"] = result["skills_matched"]
            job["skills_missing"] = result["skills_missing"]
            scored.append(job)

        return sorted(scored, key=lambda x: x["match_score"], reverse=True)
