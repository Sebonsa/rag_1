from pypdf import PdfReader

reader = PdfReader("data/ASTU_Ent_1.pdf")

print("Pages:", len(reader.pages))

text = reader.pages[0].extract_text()

print(text[:1000])