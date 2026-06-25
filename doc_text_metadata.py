import fitz

pdf = fitz.open("./data/CoEEC_Programs_PEO_and_SO.pdf")

for page_num, page in enumerate(pdf):
    blocks = page.get_text("dict")["blocks"]

    for block in blocks:
        if "lines" not in block:
            continue

        for line in block["lines"]:
            for span in line["spans"]:
                print(
                    span["text"],
                    span["size"],
                    span["font"]
                )