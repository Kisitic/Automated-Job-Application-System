"""
AI-powered form filler — answers common job application questions
using the user profile and AI reasoning.
"""

from openai import OpenAI

from config.settings import settings
from config.user_profile import UserProfile
from utils.helpers import setup_logger

logger = setup_logger("ai.form_filler")


class FormFiller:
    """Answer job application form questions automatically."""

    def __init__(self, profile: UserProfile):
        self.profile = profile
        self.client = None
        if settings.OPENAI_API_KEY:
            self.client = OpenAI(api_key=settings.OPENAI_API_KEY)

    def answer_question(self, question: str, field_type: str = "text",
                        options: list = None) -> str:
        """
        Generate an answer for a job application form question.
        
        Args:
            question: The question text from the form
            field_type: "text", "textarea", "select", "radio", "checkbox"
            options: Available options for select/radio/checkbox fields
        
        Returns: The best answer string
        """
        # Try common answers first
        answer = self._check_common_answers(question)
        if answer is not None:
            return str(answer)

        # Try profile data
        answer = self._check_profile_data(question)
        if answer is not None:
            return str(answer)

        # Use AI for complex questions
        if self.client:
            return self._ai_answer(question, field_type, options)

        return ""

    def _check_common_answers(self, question: str) -> str:
        """Check pre-configured common answers."""
        q = question.lower()
        answers = self.profile.common_answers

        mappings = {
            "authorized to work": answers.get("authorized_to_work"),
            "work authorization": answers.get("authorized_to_work"),
            "legally authorized": answers.get("authorized_to_work"),
            "sponsorship": answers.get("require_sponsorship"),
            "visa": answers.get("require_sponsorship"),
            "relocate": answers.get("willing_to_relocate"),
            "start date": answers.get("earliest_start_date"),
            "earliest": answers.get("earliest_start_date"),
            "salary": answers.get("salary_expectation") or str(self.profile.desired_salary_min),
            "compensation": answers.get("salary_expectation") or str(self.profile.desired_salary_min),
            "years of experience": str(self.profile.years_of_experience),
            "experience": str(self.profile.years_of_experience),
            "gender": answers.get("gender"),
            "ethnicity": answers.get("ethnicity"),
            "race": answers.get("ethnicity"),
            "veteran": answers.get("veteran_status"),
            "disability": answers.get("disability_status"),
            "education": answers.get("highest_education"),
        }

        for keyword, value in mappings.items():
            if keyword in q and value is not None:
                if isinstance(value, bool):
                    return "Yes" if value else "No"
                return str(value)

        return None

    def _check_profile_data(self, question: str) -> str:
        """Check if the question maps to profile fields."""
        q = question.lower()

        field_mappings = {
            "first name": self.profile.first_name,
            "last name": self.profile.last_name,
            "full name": self.profile.full_name,
            "email": self.profile.email,
            "phone": self.profile.phone,
            "location": self.profile.location,
            "city": self.profile.location,
            "linkedin": self.profile.linkedin_url,
            "github": self.profile.github_url,
            "portfolio": self.profile.portfolio_url,
            "website": self.profile.portfolio_url,
        }

        for keyword, value in field_mappings.items():
            if keyword in q and value:
                return value

        return None

    def _ai_answer(self, question: str, field_type: str, options: list = None) -> str:
        """Use AI to generate an answer for complex questions."""
        try:
            options_text = ""
            if options:
                options_text = f"\nAvailable options: {', '.join(options)}"

            prompt = f"""You are filling out a job application form for a candidate.
Answer the following question based on the candidate's profile.

CANDIDATE PROFILE:
{self.profile.get_resume_summary()}

QUESTION: {question}
FIELD TYPE: {field_type}{options_text}

Provide ONLY the answer, nothing else. Keep it concise.
If it's a select/radio field with options, pick the best matching option exactly as written.
If you're unsure, provide a reasonable professional answer."""

            response = self.client.chat.completions.create(
                model=settings.LLM_MODEL,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.3,
                max_tokens=200,
            )

            return response.choices[0].message.content.strip()

        except Exception as e:
            logger.error(f"AI form filling error: {e}")
            return ""
