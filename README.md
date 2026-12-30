# Multi-source agent

A learning project: an AI agent that answers questions about a made-up company, DzCore Dynamics, using three kinds of data. The company is made up and has weird rules, so the model can't answer from what it learned in training. It has to use the tools.

## Tools

| Tool             | Data                                              | How it works                                 |
| ---------------- | ------------------------------------------------- | -------------------------------------------- |
| `search_pdf.py`  | HR and policy PDFs (`pdfs/`)                      | Semantic search with MiniLM embeddings       |
| `query_excel.py` | Leave records (`excel/leave_records.xlsx`)        | Filter rows, then sum or count with pandas   |
| `query_db.py`    | Customers and support tickets (`db/customers.db`) | Text-to-SQL on a read-only SQLite connection |

## Setup

Requires [uv](https://docs.astral.sh/uv/) and Python 3.14.

```sh
uv sync
uv run search_pdf.py
```
