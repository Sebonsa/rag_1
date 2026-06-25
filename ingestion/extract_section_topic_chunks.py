import fitz  # PyMuPDF
import re
import json
import os

# =========================
# PATHS
# =========================
PDF_PATH = "data/CoEEC_Programs_PEO_and_SO.pdf"

OUTPUT_CHUNKS   = "extracted_texts/CoEEC_section_topic_chunks.json"
OUTPUT_SECTIONS = "extracted_texts/CoEEC_sections.json"

# =========================
# PATTERNS (FIXED)
# =========================
# FIX: was r"^\s*\d+\.\s+[A-Z].+"
# PDF has "1.Computer" (NO space after dot), so \s+ failed — changed to \s*
section_pattern = re.compile(r"^\s*\d+\.\s*[A-Za-z].+")

# Subsection: "1.1. Program Educational Objectives..."
# \d+\.\d+\. won't match "1.Computer" so no collision with section_pattern
subsection_pattern = re.compile(r"^\s*\d+\.\d+\.\s*")

# Topic: PEO-1 / SO-1
topic_pattern = re.compile(r"^(PEO|SO)-\d+")


# =========================
def clean(text):
    return re.sub(r"\s+", " ", text).strip()


def extract_pages():
    doc = fitz.open(PDF_PATH)
    pages = []
    for i in range(len(doc)):
        text = doc.load_page(i).get_text("text")
        pages.append({"page": i + 1, "text": text})
    return pages


# =========================
def build(pages):
    chunks   = []
    sections = {}

    current_section    = None
    current_section_id = None
    current_subsection = None

    current_topic      = None
    current_topic_text = []
    current_section_text = []

    section_counter = 1
    chunk_counter   = 1
    current_page    = None

    # FIX: was pages[5:-1] — skipped page 6 (index 5) where first section lives.
    # Changed to pages[4:-1] so processing starts at page 5 (index 4),
    # which means page 6 (the first section page) is included.
    pages = pages[4:-1]

    # =========================
    def flush_topic():
        nonlocal chunk_counter, current_topic, current_topic_text
        if current_topic:
            chunks.append({
                "chunk_id":  f"chunk_{chunk_counter}",
                "document":  "CoEEC_Programs_PEO_and_SO.pdf",
                "page":      current_page,
                "section_id": current_section_id,
                "section":   current_section,
                "subsection": current_subsection,
                "topic":     current_topic,
                "text":      clean(" ".join(current_topic_text))
            })
            chunk_counter += 1
        current_topic      = None
        current_topic_text = []

    # =========================
    def flush_section():
        # FIX: moved current_section_text reset INTO this function.
        # Previously the reset lived in the section-detection block AFTER
        # flush_section() was called, which was fine structurally but meant
        # flush_section() never owned its own cleanup.  Owning it here makes
        # the logic self-contained and prevents accidental stale text carry-over.
        nonlocal current_section_text
        if current_section_id:
            sections[current_section_id]["text"] = clean(
                " ".join(current_section_text)
            )
        current_section_text = []   # always reset, even before first section

    # =========================
    for p in pages:
        current_page = p["page"]
        lines = p["text"].split("\n")

        for line in lines:
            line = line.strip()
            if not line:
                continue

            # --- SECTION (check BEFORE subsection — patterns don't overlap) ---
            if section_pattern.match(line):
                flush_topic()
                flush_section()

                current_section    = re.sub(r"^\s*\d+\.\s*", "", line).strip()
                current_section_id = f"SEC_{section_counter}"
                section_counter   += 1

                sections[current_section_id] = {"section": current_section, "text": ""}
                current_subsection = None
                continue

            # --- SUBSECTION ---
            if subsection_pattern.match(line):
                flush_topic()
                current_subsection = re.sub(r"^\s*\d+\.\d+\.\s*", "", line).strip()
                continue

            # --- TOPIC ---
            if topic_pattern.match(line):
                flush_topic()
                topic, _, rest = line.partition(":")
                current_topic      = topic.strip()
                current_topic_text = [rest.strip()] if rest else []
                continue

            # --- CONTINUATION TEXT ---
            if current_topic:
                current_topic_text.append(line)
            if current_section_id:
                current_section_text.append(line)

    # Final flush
    flush_topic()
    flush_section()

    return chunks, sections


# =========================
def save_json(data, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


# =========================
def main():
    pages = extract_pages()

    print(f"Total pages in PDF : {len(pages)}")
    print(f"Processing pages   : {pages[4]['page']} → {pages[-2]['page']}")
    print(f"First page preview :\n{pages[4]['text'][:400]}\n{'='*50}")

    chunks, sections = build(pages)

    save_json(chunks,   OUTPUT_CHUNKS)
    save_json(sections, OUTPUT_SECTIONS)

    print(f"\nDONE ✔")
    print(f"Sections : {len(sections)}")
    print(f"Chunks   : {len(chunks)}")
    for sid, sec in sections.items():
        print(f"  {sid}: {sec['section']}")


if __name__ == "__main__":
    main()