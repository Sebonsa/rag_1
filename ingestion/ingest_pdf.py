from pypdf import PdfReader

reader = PdfReader("data/ASTU_Ent_1.pdf")

chunks = []

for page_num, page in enumerate(reader.pages):
    text = page.extract_text()

    if text:
        chunks.append({
            "page": page_num + 1,
            "text": text
        })

print("Total chunks:", len(chunks))

for chunk in chunks:
    print(f"\n--- Page {chunk['page']} ---")
    print(chunk["text"][:200])