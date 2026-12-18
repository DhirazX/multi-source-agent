import pprint
import re

import pymupdf

# 1 : Extract data from pdfs
# 2 : Tokenize and Embed
# 3 : Tokenize input query
# 4 : Return search results


# Extract Data
def extract_pages(path):
    with pymupdf.open(path) as doc:
        out = []
        for i, page in enumerate(doc, start=1):
            out.append((i, page.get_text(sort=True).strip()))
        return out


# Chunk ( input will be an arr of tuple [(1, text), (2, text),...])
def chunk_data(data):
    chunks = []  # arr of dictionaries
    for i, page in data:
        # Find Doc id
        doc_id = re.search(r"DOC-\w+-\d+", page).group()

        paragraphs = [p.strip() for p in page.split("\n\n")]

        for para in paragraphs:
            # Dont chunk the title and all
            if not para or para.startswith(
                ("DzCore Dynamics", "Page ", "DOC", "Document ID")
            ):
                continue

            chunks.append(
                {"doc_id": doc_id, "page_no": i, "text": " ".join(para.split())}
            )

    return chunks


pagedata = extract_pages("./pdfs/hr.pdf")
chunkdata = chunk_data(pagedata)
pprint.pprint(chunkdata)
print(len(chunkdata))
