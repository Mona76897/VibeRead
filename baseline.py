"""Phase 2 baseline: keyword search (BM25) over title + description.

Usage:  python baseline.py cozy mystery in a small village
"""
import re
import sqlite3
import sys

import pandas as pd
from rank_bm25 import BM25Okapi

df = pd.read_sql(
    "SELECT book_id, title, authors, description FROM books",
    sqlite3.connect("data/books.db"),
)


def tokenize(text):
    return re.findall(r"[a-z0-9']+", str(text).lower())


corpus = [tokenize(f"{t} {d}") for t, d in zip(df["title"], df["description"])]
bm25 = BM25Okapi(corpus)


def search(query, k=10):
    scores = bm25.get_scores(tokenize(query))
    top = scores.argsort()[::-1][:k]
    return df.iloc[top].assign(score=scores[top])


if __name__ == "__main__":
    q = " ".join(sys.argv[1:]) or "cozy mystery in a small village"
    print("query:", q, "\n")
    for _, r in search(q).iterrows():
        print(f"{r.score:5.1f}  [{r.book_id}] {r.title} - {r.authors}")