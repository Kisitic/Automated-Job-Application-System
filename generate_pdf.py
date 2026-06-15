"""Generate cover letter PDF — delegates to the cover-letter-pdf skill."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from github.cover_letter_pdf.scripts.generate_pdf import (
    CoverLetterPDF,
    generate_from_job_id,
    main as skill_main,
)


def generate_cover_letter_pdf(
    job_id: int,
    style: str = "modern",
    accent_color: tuple = None,
    font_family: str = "Helvetica",
    output_dir: str = None,
) -> str:
    """
    Generate a professional cover letter PDF for a saved job.

    Parameters
    ----------
    job_id : int
        Database job ID.
    style : str
        Visual style: classic, modern, executive, minimal.
    accent_color : tuple
        Optional (R, G, B) override for accent color.
    font_family : str
        Helvetica, Times, or Courier.
    output_dir : str
        Output directory (defaults to data/cover_letters).

    Returns
    -------
    str
        Absolute path to the generated PDF.
    """
    result = generate_from_job_id(
        job_id=job_id,
        style=style,
        accent_color=accent_color,
        font_family=font_family,
        output_dir=output_dir,
    )
    print(f"✅ Cover letter PDF generated!")
    print(f"   Style:  {style}")
    print(f"   Font:   {font_family}")
    print(f"   Output: {result}")
    return result


if __name__ == "__main__":
    # Pass through to the skill's full CLI (--job-id, --style, --font, etc.)
    skill_main()
