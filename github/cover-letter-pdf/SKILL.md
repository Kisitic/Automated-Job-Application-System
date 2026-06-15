---
name: cover-letter-pdf
description: Convert cover letter text into professionally formatted PDF documents with multiple visual styles. Use this skill when the user wants to generate a PDF cover letter, export a cover letter to PDF, create a printable cover letter, or format a cover letter for job applications. Supports four styles (classic, modern, executive, minimal), customizable fonts, accent colors, and integration with the CV Applier Bot database.
---

# Cover Letter PDF Generator

Convert cover letter text into polished, print-ready PDF documents with professional formatting.

## Quick Start

### From a job in the database

Run the bundled script to generate a PDF for a saved job:

```bash
python github/cover-letter-pdf/scripts/generate_pdf.py --job-id 14
```

This pulls the cover letter, job details, and user profile from the database automatically.

### From raw text

```bash
python github/cover-letter-pdf/scripts/generate_pdf.py --text "Dear Hiring Manager..." --name "Isaac Izunna" -o letter.pdf
```

Or read text from a file:

```bash
python github/cover-letter-pdf/scripts/generate_pdf.py --text @my_letter.txt --name "Isaac Izunna"
```

## Workflow

Generating a cover letter PDF involves these steps:

1. Obtain the cover letter text (from database or user input)
2. Choose a visual style (modern, classic, executive, minimal)
3. Run `scripts/generate_pdf.py` with the desired options
4. PDF is saved to `data/cover_letters/` (database mode) or specified path

## Style Presets

Four built-in styles control colors, dividers, and overall feel:

| Style | Best For | Look |
|---|---|---|
| `modern` | Tech, startups, creative roles | Blue accents, clean divider |
| `classic` | Traditional, formal applications | Black text, thin divider |
| `executive` | Senior/C-level, finance, law | Navy + gold double divider |
| `minimal` | Design, understated elegance | Grey tones, subtle divider |

Select with `--style`:

```bash
python github/cover-letter-pdf/scripts/generate_pdf.py --job-id 14 --style executive
```

## Customization Options

| Option | Flag | Example |
|---|---|---|
| Style preset | `--style` | `--style executive` |
| Font family | `--font` | `--font Times` |
| Accent color | `--accent-color` | `--accent-color "0,51,102"` |
| Output path | `-o` / `--output` | `-o letter.pdf` |

Fonts available: `Helvetica` (default), `Times`, `Courier`.

For full formatting details, see [references/formatting-guide.md](references/formatting-guide.md).

## PDF Layout Structure

The generated PDF follows this layout:

```
┌──────────────────────────────────┐
│  Isaac Izunna               (24pt bold, accent color)
│  email | phone | linkedin   (9pt grey)
│  ─────────────────────────  (accent divider)
│
│  February 8, 2026            (date)
│
│  Senior AI Engineer      (bold heading)
│  AskVinny                    (company)
│  Remote                      (location)
│
│  Dear Hiring Manager,        (body paragraphs,
│  ...                          11pt, 6.5pt line height)
│
│  Best regards,               (signature block)
│  Isaac Izunna
│  email@example.com
│  +234...
└──────────────────────────────────┘
```

## Programmatic Usage

Import the class directly in Python:

```python
from github.cover_letter_pdf.scripts.generate_pdf import CoverLetterPDF

gen = CoverLetterPDF(style="modern")
path = gen.generate(
    cover_letter_text="Dear Hiring Manager...",
    full_name="Isaac Izunna",
    email="izunnaisaac4047@gmail.com",
    phone="+2348149053415",
    job_title="AI Engineer",
    company_name="AskVinny",
    output_path="data/cover_letters/askvinny.pdf",
)
```

Or use the database helper:

```python
from github.cover_letter_pdf.scripts.generate_pdf import generate_from_job_id

path = generate_from_job_id(job_id=14, style="executive")
```

## Dependencies

Requires `fpdf2`:

```bash
pip install fpdf2
```

## Resources

- **scripts/generate_pdf.py** — Main PDF generation script (run directly or import)
- **references/formatting-guide.md** — Detailed formatting options, color codes, and layout customization
