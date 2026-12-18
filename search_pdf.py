import pprint
import re

import pymupdf
from sentence_transformers import SentenceTransformer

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

# Extract text only from chunkdata
chunk_text_only = [chunk["text"] for chunk in chunkdata]

# Create embeddings for chunk_text_only
model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")
embeddings = model.encode(chunk_text_only)


def search_pdf(query, k=3):
    query_embeddings = model.encode(query)
    scores = embeddings @ query_embeddings

    top = scores.argsort()[::-1][
        :k
    ]  # Reverse the ascending sort to make it descending and get top kscores

    if scores[top[0]] < 0.25:
        return []

    results = []
    for i in top:
        chunk = chunkdata[i]
        results.append(
            {
                "doc_id": chunk["doc_id"],
                "page_no": chunk["page_no"],
                "text": chunk["text"],
                "score": float(scores[i]),
            }
        )

    return results


if __name__ == "__main__":
    pprint.pprint(search_pdf("Hat brim width"))
