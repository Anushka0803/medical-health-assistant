
import requests
from bs4 import BeautifulSoup
from pathlib import Path

# High blood pressure page from MedlinePlus
url = "https://medlineplus.gov/highbloodpressure.html"

# Download webpage
response = requests.get(
    url,
    headers={"User-Agent": "MedicalHealthAssistant/1.0"},
    timeout=20
)

response.raise_for_status()

# Read webpage
soup = BeautifulSoup(response.text, "html.parser")

# Remove unnecessary elements
for element in soup(["script", "style", "nav", "footer"]):
    element.decompose()

# Find main medical content
content = (
    soup.find("main")
    or soup.find(id="maincontent")
    or soup.find("article")
)

if content is None:
    raise ValueError("Could not find the main webpage content.")

# Extract readable text
medical_text = content.get_text(separator="\n", strip=True)

# Save extracted information
output_folder = Path("rag/processed")
output_folder.mkdir(parents=True, exist_ok=True)

output_file = output_folder / "high_blood_pressure.txt"

output_file.write_text(medical_text, encoding="utf-8")

print("High blood pressure extraction successful!")
print("Extracted characters:", len(medical_text))
print("Saved to:", output_file)
print("\nPreview:")
print(medical_text[:1000])
