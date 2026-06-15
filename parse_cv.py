"""Extract text from CV PDF and display it."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))

import fitz  # PyMuPDF

pdf_path = Path("ai_engine/cv/Isaac_Izunna CV.pdf")
if not pdf_path.exists():
    print(f"File not found: {pdf_path}")
    sys.exit(1)

doc = fitz.open(str(pdf_path))
full_text = ""
for page_num, page in enumerate(doc):
    text = page.get_text()
    full_text += text
    print(f"--- PAGE {page_num + 1} ---")
    print(text)
    print()

doc.close()

# Save extracted text
out_path = Path("ai_engine/cv/cv_text.txt")
out_path.write_text(full_text, encoding="utf-8")
print(f"\n✅ Saved extracted text to {out_path}")
