"""Phase 1, step 2: clean the raw data and store it in SQLite.

Output: data/books.db with one table, `books`.
"""
import glob
import html
import json
import os
import re
import sqlite3

import pandas as pd

RAW_GLOB = os.path.join("data", "raw", "*.jsonl")
DB_PATH = os.path.join("data", "books.db")
MIN_DESC_CHARS = 200  # shorter descriptions carry too little mood signal

FICTION_WORDS = ("fiction", "novel", "stories", "mystery", "romance", "thriller", "fantasy", "suspense")
BLOCK_WORDS = ("juvenile", "nonfiction", "non-fiction", "study aids", "criticism", "biography")


def is_adult_fiction(categories):
    c = str(categories).lower()
    if not c.strip() or any(w in c for w in BLOCK_WORDS):
        return False
    return any(w in c for w in FICTION_WORDS)


def load_raw():
    rows = []
    for path in glob.glob(RAW_GLOB):
        subject = os.path.basename(path).replace(".jsonl", "").split("__")[0].replace("_", " ")
        with open(path, encoding="utf-8") as f:
            for line in f:
                v = json.loads(line)
                info = v.get("volumeInfo", {})
                rows.append({
                    "gb_id": v.get("id"),
                    "title": info.get("title"),
                    "authors": ", ".join(info.get("authors", [])),
                    "description": info.get("description"),
                    "categories": ", ".join(info.get("categories", [])),
                    "avg_rating": info.get("averageRating"),
                    "ratings_count": info.get("ratingsCount"),
                    "page_count": info.get("pageCount"),
                    "published": info.get("publishedDate"),
                    "language": info.get("language"),
                    "source_subject": subject,
                })
    return pd.DataFrame(rows)


def strip_html(text):
    text = re.sub(r"<[^>]+>", " ", text)
    text = html.unescape(text)
    return re.sub(r"\s+", " ", text).strip()


def normalize(s):
    return re.sub(r"[^a-z0-9]+", " ", str(s).lower()).strip()


def main():
    df = load_raw()
    print("raw rows:", len(df))

    # Keep every subject a book appeared under, then collapse duplicate ids.
    subjects = df.groupby("gb_id")["source_subject"].apply(
        lambda s: ", ".join(sorted(set(s)))
    )
    df = df.drop_duplicates("gb_id").drop(columns="source_subject")
    df["source_subjects"] = df["gb_id"].map(subjects)

    df = df.dropna(subset=["title", "description"])
    df = df[df["language"] == "en"].copy()

    df = df[df["categories"].map(is_adult_fiction)].copy()
    print("after fiction filter:", len(df))

    df["description"] = df["description"].map(strip_html)
    df = df[df["description"].str.len() >= MIN_DESC_CHARS]

    # Same book under different editions: match on title + first author.
    df["dedupe_key"] = (
        df["title"].map(normalize) + "|" + df["authors"].str.split(",").str[0].map(normalize)
    )
    df = df.drop_duplicates("dedupe_key").drop(columns="dedupe_key")

    df = df.reset_index(drop=True)
    df.insert(0, "book_id", df.index + 1)

    os.makedirs("data", exist_ok=True)
    with sqlite3.connect(DB_PATH) as conn:
        df.to_sql("books", conn, if_exists="replace", index=False)

    print("clean rows:", len(df))
    print("description length (chars):")
    print(df["description"].str.len().describe().round(0).to_string())
    print("books per source subject (top 10):")
    print(df["source_subjects"].str.split(", ").explode().value_counts().head(10).to_string())
    print("share with a rating:", round(df["avg_rating"].notna().mean(), 2))
    print(f"saved to {DB_PATH}")


if __name__ == "__main__":
    main()