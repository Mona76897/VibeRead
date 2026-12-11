"""Phase 2 step 2: build a sheet of baseline results for you to judge by hand.

Run:  python make_pool.py
Then open eval_pool.csv in Excel and type 1 (good match) or 0 (not a match)
in the 'relevant' column for every row.
"""
import csv

from baseline import search

QUERIES = [
    "cozy mystery in a small village",
    "found family fantasy with no romance",
    "a dark thriller with zero gore",
    "rainy-day mystery with a bookshop",
    "slow burn romance set in a small town",
    "funny and heartwarming story about friends",
    "atmospheric gothic horror in an old house",
    "cozy fantasy with a baker or cafe",
    "historical fiction about war and family",
    "a gritty crime novel with a morally gray detective",
    "whimsical fantasy with talking animals",
    "space adventure with a crew that becomes family",
    "psychological thriller with an unreliable narrator",
    "young adult story about friendship and growing up",
    "enemies to lovers romance with banter",
    "a quiet literary novel about grief",
    "witty humorous mystery, not too dark",
    "dystopian future with a rebellion",
    "spooky but not too scary ghost story",
    "light-hearted romance with no explicit scenes",
]

with open("eval_pool.csv", "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f)
    w.writerow(["query", "book_id", "title", "authors", "method", "relevant"])
    for q in QUERIES:
        for _, r in search(q, k=10).iterrows():
            w.writerow([q, r.book_id, r.title, r.authors, "bm25", ""])

print("wrote eval_pool.csv with", len(QUERIES) * 10, "rows")