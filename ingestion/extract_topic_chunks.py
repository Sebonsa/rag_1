import fitz
import json
from pathlib import Path

PDF_PATH = "data/ASTU_Ent_1.pdf"


def is_heading(span):
    return (
        "Bold" in span["font"]
        and len(span["text"].strip()) > 3
    )


pdf = fitz.open(PDF_PATH)

all_chunks = []

for page_num, page in enumerate(pdf, start=1):

    current_topic = None
    current_text = []

    blocks = page.get_text("dict")["blocks"]

    for block in blocks:

        if "lines" not in block:
            continue

        for line in block["lines"]:

            for span in line["spans"]:

                text = span["text"].strip()

                if not text:
                    continue

                if is_heading(span):

                    if current_topic and current_text:

                        all_chunks.append(
                            {
                                "document": Path(PDF_PATH).name,
                                "page": page_num,
                                "topic": current_topic,
                                "text": " ".join(current_text)
                            }
                        )

                    current_topic = text
                    current_text = []

                else:
                    current_text.append(text)

    if current_topic and current_text:

        all_chunks.append(
            {
                "document": Path(PDF_PATH).name,
                "page": page_num,
                "topic": current_topic,
                "text": " ".join(current_text)
            }
        )

with open("topic_chunks.json", "w", encoding="utf-8") as f:
    json.dump(all_chunks, f, indent=2, ensure_ascii=False)

print(f"Saved {len(all_chunks)} chunks")

# for chunk in all_chunks:
#     print("=" * 50)
#     print(chunk["topic"])
#     print(chunk["text"][:150])