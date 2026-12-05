
from pathlib import Path
import json
import re

# Project folders
BASE_DIR = Path(__file__).resolve().parent.parent
PROCESSED_FOLDER = BASE_DIR / "rag" / "processed"

INPUT_FILE = PROCESSED_FOLDER / "medical_health_knowledge_base.txt"
OUTPUT_FILE = PROCESSED_FOLDER / "chunks.json"

# Read extracted PDF text
text = INPUT_FILE.read_text(encoding="utf-8")

lines = text.splitlines()

# Remove repeated PDF page headers and footers
lines = [
    line.strip()
    for line in lines
    if "Medical Health Knowledge Base | Educational use only Page" not in line
]

# Find actual topic headings.
# A real topic heading is followed by "Overview".
topic_starts = []

for i, line in enumerate(lines):
    if re.match(r"^\d+\.\s+.+$", line):
        next_lines = [
            item.strip()
            for item in lines[i + 1:i + 4]
            if item.strip()
        ]

        if next_lines and next_lines[0] == "Overview":
            topic_starts.append(i)

if not topic_starts:
    raise ValueError("No medical topics found in the extracted PDF.")

# Chunk settings
CHUNK_SIZE = 1000
CHUNK_OVERLAP = 150

chunks = []

# Process each topic separately
for position, start in enumerate(topic_starts):

    if position + 1 < len(topic_starts):
        end = topic_starts[position + 1]
    else:
        end = len(lines)

    topic_lines = lines[start:end]

    topic_name = re.sub(
        r"^\d+\.\s*",
        "",
        topic_lines[0]
    )

    topic_text = "\n".join(topic_lines).strip()

    # Extract source name
    source = "Medical Health Knowledge Base"

    for line in topic_lines:
        if line.startswith("Reference:"):
            source = line.replace("Reference:", "").strip()
            break

    # Extract actual source URLs
    urls = []

    for line in topic_lines:
        found_urls = re.findall(r"https?://[^\s]+", line)

        for url in found_urls:
            url = url.rstrip(".,;)")
            if url not in urls:
                urls.append(url)

    source_url = "; ".join(urls) if urls else "Source URL unavailable"

    # Divide this topic into chunks only
    start_position = 0

    while start_position < len(topic_text):

        end_position = start_position + CHUNK_SIZE
        chunk_text = topic_text[start_position:end_position].strip()

        if chunk_text:
            chunks.append({
                "id": len(chunks) + 1,
                "topic": topic_name,
                "text": chunk_text,
                "source": source,
                "url": source_url
            })

        start_position += CHUNK_SIZE - CHUNK_OVERLAP

    print("Processed:", topic_name)

# Save all topic chunks
OUTPUT_FILE.write_text(
    json.dumps(chunks, indent=4, ensure_ascii=False),
    encoding="utf-8"
)

print("\nTopic-based chunking completed!")
print("Total topics:", len(topic_starts))
print("Total chunks:", len(chunks))
print("Saved to:", OUTPUT_FILE)
