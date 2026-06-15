# Formatting Guide

Detailed reference for all formatting options in the Cover Letter PDF generator.

## Table of Contents

- [Style Palettes](#style-palettes)
- [Font Options](#font-options)
- [Custom Accent Colors](#custom-accent-colors)
- [Layout Dimensions](#layout-dimensions)
- [Signature Block Detection](#signature-block-detection)
- [CLI Examples](#cli-examples)

## Style Palettes

Each style defines a coordinated set of colors and line weights:

### Classic

```
Name color:     (0, 0, 0)       — Black
Contact color:  (80, 80, 80)    — Dark grey
Divider color:  (0, 0, 0)       — Black
Heading color:  (0, 0, 0)       — Black
Body color:     (30, 30, 30)    — Near-black
Divider width:  0.4pt           — Thin
```

Best for: banking, legal, government, academia.

### Modern

```
Name color:     (0, 102, 204)   — Blue
Contact color:  (100, 100, 100) — Medium grey
Divider color:  (0, 102, 204)   — Blue
Heading color:  (0, 102, 204)   — Blue
Body color:     (40, 40, 40)    — Dark grey
Divider width:  0.8pt           — Medium
```

Best for: tech, startups, creative agencies, product roles.

### Executive

```
Name color:     (0, 51, 102)    — Navy
Contact color:  (80, 80, 80)    — Dark grey
Divider color:  (0, 51, 102)    — Navy
Heading color:  (0, 51, 102)    — Navy
Body color:     (30, 30, 30)    — Near-black
Accent color:   (178, 143, 64)  — Gold
Divider width:  1.0pt           — Thick (double line with gold accent)
```

Best for: C-level, senior management, finance, consulting.

### Minimal

```
Name color:     (50, 50, 50)    — Medium dark
Contact color:  (130, 130, 130) — Light grey
Divider color:  (200, 200, 200) — Very light grey
Heading color:  (50, 50, 50)    — Medium dark
Body color:     (60, 60, 60)    — Medium grey
Divider width:  0.3pt           — Very thin
```

Best for: design roles, architecture, understated elegance.

## Font Options

Three built-in PDF font families are available (no external font files required):

| Font | Flag | Character | Best For |
|---|---|---|---|
| Helvetica | `--font Helvetica` | Clean, modern sans-serif | Tech, general use |
| Times | `--font Times` | Traditional serif | Academic, legal, formal |
| Courier | `--font Courier` | Monospaced | Technical, developer roles |

Font sizes used in the layout:

| Element | Size | Weight |
|---|---|---|
| Name | 24pt | Bold |
| Contact info | 9pt | Regular |
| Date | 11pt | Regular |
| Job reference (RE:) | 11pt | Bold |
| Company/location | 11pt | Regular |
| Body paragraphs | 11pt | Regular |
| Signature lines | 11pt | Regular |

## Custom Accent Colors

Override the accent color with `--accent-color "R,G,B"`. This changes the name, headings, and divider to a unified custom color.

Common professional colors:

| Color | RGB | Use Case |
|---|---|---|
| Corporate blue | `0,102,204` | General professional |
| Navy | `0,51,102` | Finance, law |
| Teal | `0,128,128` | Healthcare, sustainability |
| Burgundy | `128,0,32` | Luxury, wine industry |
| Forest green | `34,139,34` | Environmental, agriculture |
| Slate | `70,80,90` | Engineering, neutral |
| Charcoal | `54,69,79` | Conservative, understated |
| Purple | `102,0,153` | Creative, arts |

Example:

```bash
python generate_pdf.py --job-id 14 --style modern --accent-color "0,128,128"
```

## Layout Dimensions

| Property | Value |
|---|---|
| Page size | A4 (210mm × 297mm) |
| Margins | 25mm all sides |
| Content width | 160mm |
| Body line height | 6.5pt |
| Paragraph spacing | 3pt gap |
| Header-to-divider gap | 5pt |
| Divider-to-date gap | 4pt (6pt for executive) |
| Date-to-recipient gap | 3pt |
| Recipient-to-body gap | 5pt |

## Signature Block Detection

The generator automatically detects signature blocks by matching paragraph opening words:

- "Best regards"
- "Sincerely"
- "Kind regards"
- "Warm regards"
- "Thank you"
- "Yours truly"
- "Respectfully"

When detected, the closing and subsequent lines (name, email, phone) render as single-line cells instead of wrapped paragraphs, preserving proper letter formatting.

## CLI Examples

```bash
# Modern style (default) from database
python generate_pdf.py --job-id 14

# Executive style with Times font
python generate_pdf.py --job-id 14 --style executive --font Times

# Classic style with custom output path
python generate_pdf.py --job-id 14 --style classic -o "my_letter.pdf"

# Custom teal accent color
python generate_pdf.py --job-id 14 --accent-color "0,128,128"

# From raw text with profile auto-loaded
python generate_pdf.py --text "Dear Hiring Manager..." --name "Isaac Izunna" -o letter.pdf

# From a text file
python generate_pdf.py --text @draft_letter.txt --name "Isaac Izunna" --style minimal

# All options combined
python generate_pdf.py --job-id 14 --style executive --font Times --accent-color "0,51,102" -o "data/cover_letters/executive_letter.pdf"
```
