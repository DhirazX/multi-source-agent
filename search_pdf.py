import pprint
import re
from pathlib import Path

import pymupdf
from sentence_transformers import SentenceTransformer

# 1 : Extract data from pdfs
# 2 : Tokenize and Embed
# 3 : Tokenize input query
# 4 : Return search results


class SearchPdf:
    def __init__(self, folder_path):
        self.model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")
        self.pagedata = self.extract_pages(folder_path)
        self.chunks = self.chunk_data(self.pagedata)
        self.chunks_text_only = [chunk["text"] for chunk in self.chunks]
        self.embeddings = self.model.encode(self.chunks_text_only)

    # Extract Data
    def extract_pages(self, folder):
        out = []
        for path in sorted(Path(folder).glob("*.pdf")):
            with pymupdf.open(path) as doc:
                for i, page in enumerate(doc, start=1):
                    out.append((i, page.get_text(sort=True).strip()))
        return out

    # Chunk ( input will be an arr of tuple [(1, text), (2, text),...])
    def chunk_data(self, data):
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

    def search_pdf(self, query, k=3):
        query_embeddings = self.model.encode(query)
        scores = self.embeddings @ query_embeddings

        top = scores.argsort()[::-1][
            :k
        ]  # Reverse the ascending sort to make it descending and get top kscores

        if scores[top[0]] < 0.25:
            return []

        results = []
        for i in top:
            chunk = self.chunks[i]
            results.append(
                {
                    "doc_id": chunk["doc_id"],
                    "page_no": chunk["page_no"],
                    "text": chunk["text"],
                    "score": float(scores[i]),
                }
            )

        return results
