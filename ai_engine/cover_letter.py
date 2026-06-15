"""
AI-powered cover letter generator.
Creates personalized cover letters for each job application.
"""

from openai import OpenAI

from config.settings import settings
from config.user_profile import UserProfile
from utils.helpers import setup_logger

logger = setup_logger("ai.cover_letter")


class CoverLetterGenerator:
    """Generate tailored cover letters using AI."""

    def __init__(self):
        self.client = None
        if settings.OPENAI_API_KEY:
            self.client = OpenAI(api_key=settings.OPENAI_API_KEY)

    def generate(self, job: dict, profile: UserProfile, style: str = "professional") -> str:
        """
        Generate a cover letter for a specific job.
        
        Args:
            job: Job listing dict with title, company, description, etc.
            profile: User's profile data
            style: "professional", "casual", "enthusiastic"
        
        Returns: Cover letter text
        """
        if not self.client:
            return self._template_cover_letter(job, profile)

        try:
            prompt = f"""Write a compelling cover letter for this job application.

CANDIDATE:
{profile.get_resume_summary()}

JOB:
Title: {job.get('title', '')}
Company: {job.get('company', '')}
Location: {job.get('location', '')}
Description: {job.get('description', '')[:3000]}

STYLE: {style}

REQUIREMENTS:
- 3-4 paragraphs maximum
- Highlight 2-3 relevant experiences that match the job
- Show genuine interest in the company
- Include specific skills from the job description that the candidate has
- Professional but personable tone
- Do NOT include placeholder text like [Company Name] — use the actual company name
- Do NOT include the date or address headers — just the letter body
- End with a strong closing statement

Write the cover letter now:"""

            response = self.client.chat.completions.create(
                model=settings.LLM_MODEL,
                messages=[{"role": "user", "content": prompt}],
                temperature=settings.LLM_TEMPERATURE,
                max_tokens=1000,
            )

            cover_letter = response.choices[0].message.content.strip()
            logger.info(f"Generated cover letter for {job.get('title', '')} @ {job.get('company', '')}")
            return cover_letter

        except Exception as e:
            logger.error(f"Cover letter generation error: {e}")
            return self._template_cover_letter(job, profile)

    def _template_cover_letter(self, job: dict, profile: UserProfile) -> str:
        """Fallback template-based cover letter (no AI)."""
        skills_str = ", ".join(profile.skills[:5]) if profile.skills else "relevant skills"
        experience = profile.work_experience[0] if profile.work_experience else {}
        last_role = experience.get("title", "my previous role")
        last_company = experience.get("company", "my previous company")

        return f"""Dear Hiring Manager,

I am writing to express my strong interest in the {job.get('title', 'open')} position at {job.get('company', 'your company')}. With {profile.years_of_experience} years of experience and expertise in {skills_str}, I am confident I would be a valuable addition to your team.

In my role as {last_role} at {last_company}, I developed strong capabilities that directly align with this position's requirements. My background has equipped me with both the technical skills and collaborative mindset needed to contribute effectively from day one.

I am particularly drawn to {job.get('company', 'your organization')} and the opportunity to bring my skills in {skills_str} to your team. I am eager to discuss how my experience and enthusiasm can contribute to your continued success.

Thank you for considering my application. I look forward to the opportunity to speak with you.

Best regards,
{profile.full_name}
{profile.email}
{profile.phone}"""


class ResumeOptimizer:
    """Suggest resume improvements for specific jobs."""

    def __init__(self):
        self.client = None
        if settings.OPENAI_API_KEY:
            self.client = OpenAI(api_key=settings.OPENAI_API_KEY)

    def get_suggestions(self, job: dict, profile: UserProfile) -> str:
        """Get AI suggestions for tailoring resume to a specific job."""
        if not self.client:
            return "AI not configured — set OPENAI_API_KEY for resume optimization suggestions."

        try:
            prompt = f"""Analyze this job description and the candidate's profile. 
Provide specific, actionable suggestions to tailor the resume for this job.

JOB:
Title: {job.get('title', '')}
Company: {job.get('company', '')}
Description: {job.get('description', '')[:2000]}

CANDIDATE:
{profile.get_resume_summary()}

Provide 5-7 specific suggestions to improve the resume for this job.
Focus on: keywords to add, experiences to highlight, skills to emphasize."""

            response = self.client.chat.completions.create(
                model=settings.LLM_MODEL,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.5,
                max_tokens=800,
            )

            return response.choices[0].message.content.strip()

        except Exception as e:
            logger.error(f"Resume optimization error: {e}")
            return f"Error generating suggestions: {e}"
