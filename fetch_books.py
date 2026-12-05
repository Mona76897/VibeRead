"""Phase 1, step 1 (v3): download fiction book metadata from the Google Books API.

Every query requires the "fiction" label, with genre and mood as search words.
Each query is saved to data/raw/<genre>__<mood>__fic.jsonl.
Re-running skips finished queries and retries failed ones.
"""
import json
import os
import re
import time

import requests

API_KEY = os.environ["GOOGLE_BOOKS_KEY"]
URL = "https://www.googleapis.com/books/v1/volumes"
PAGE_SIZE = 20            # this API returns about 20 per page in practice
MAX_PER_QUERY = 100       # Google rarely returns more than ~100 per query
RAW_DIR = os.path.join("data", "raw")

GENRES = [
    "mystery", "thriller", "fantasy", "romance", "science fiction",
    "historical", "horror", "young adult", "crime", "adventure",
    "humorous", "literary",
]
MOODS = [
    "cozy", "found family", "dark", "atmospheric",
    "heartwarming", "slow burn", "whimsical", "small town",
]


def slug(text):
    return re.sub(r"[^a-z0-9]+", "_", text.lower()).strip("_")


def get_page(query, start):
    params = {
        "q": query,
        "maxResults": PAGE_SIZE,
        "startIndex": start,
        "langRestrict": "en",
        "printType": "books",
        "key": API_KEY,
    }
    for attempt in range(5):
        try:
            r = requests.get(URL, params=params, timeout=20)
        except requests.exceptions.RequestException:
            time.sleep(3 * (attempt + 1))   # dropped connection: wait, retry
            continue
        if r.status_code == 403:
            raise SystemExit(
                "Google refused the request (403). Likely the daily quota is used up "
                "or the key's API restriction is wrong. Stop and try again tomorrow."
            )
        if r.status_code in (429, 500, 503):
            time.sleep(5 * (attempt + 1))   # rate limit or server hiccup
            continue
        r.raise_for_status()
        return r.json().get("items", [])
    raise RuntimeError(f"gave up on {query!r} at start={start}")


def fetch_query(query):
    items = []
    for start in range(0, MAX_PER_QUERY, PAGE_SIZE):
        batch = get_page(query, start)
        if not batch:                # empty page means no more results
            break
        items.extend(batch)
        time.sleep(0.3)              # be polite to the API
    return items


def main():
    os.makedirs(RAW_DIR, exist_ok=True)
    jobs = [(g, m) for g in GENRES for m in MOODS]
    for i, (genre, mood) in enumerate(jobs, 1):
        path = os.path.join(RAW_DIR, f"{slug(genre)}__{slug(mood)}__fic.jsonl")
        if os.path.exists(path):
            continue
        query = f"subject:fiction {mood} {genre}"
        try:
            items = fetch_query(query)
        except Exception as e:
            print(f"[{i}/{len(jobs)}] FAILED {query}: {e}")
            continue                 # not saved, so a re-run will retry it
        with open(path, "w", encoding="utf-8") as f:
            for item in items:
                f.write(json.dumps(item, ensure_ascii=False) + "\n")
        print(f"[{i}/{len(jobs)}] {query}: saved {len(items)} items")


if __name__ == "__main__":
    main()