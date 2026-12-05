
from pathlib import Path
from pypdf import PdfReader

# Project folders
BASE_DIR = Path(__file__).resolve().parent.parent

PDF_FILE = BASE_DIR / "rag" / "documents" / "medical_health_knowledge_base.pdf"
OUTPUT_FOLDER = BASE_DIR / "rag" / "processed"

OUTPUT_FOLDER.mkdir(parents=True, exist_ok=True)

# Read PDF
reader = PdfReader(str(PDF_FILE))

medical_text = ""

for page in reader.pages:
    page_text = page.extract_text() or ""
    medical_text += page_text + "\n"

# Save extracted text
OUTPUT_FILE = OUTPUT_FOLDER / "medical_health_knowledge_base.txt"

OUTPUT_FILE.write_text(
    medical_text,
    encoding="utf-8"
)

print("Medical PDF extraction successful!")
print("Total pages:", len(reader.pages))
print("Extracted characters:", len(medical_text))
print("Saved to:", OUTPUT_FILE)

print("\nPreview:")
print(medical_text[:1500])
