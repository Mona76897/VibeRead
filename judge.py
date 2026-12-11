"""Judge the eval sheet right in the terminal. You can quit any time and resume later.

Run:  python judge.py
For each book type: 1 = good match, 0 = not a match, s = skip, q = save and quit.
"""
import sqlite3

import pandas as pd

PATH = "eval_pool.csv"
df = pd.read_csv(PATH, encoding="utf-8-sig")
desc = dict(
    pd.read_sql("SELECT book_id, description FROM books", sqlite3.connect("data/books.db")).values
)

rank = df.groupby("query").cumcount()
todo = df.index[df["relevant"].isna() & (rank < 5)]
print(f"{len(todo)} left to judge. Type 1 = good match, 0 = no, s = skip, q = quit.\n")

for n, i in enumerate(todo, 1):
    r = df.loc[i]
    print("-" * 70)
    print(f"[{n}/{len(todo)}] QUERY: {r['query']}")
    print(f"{r['title']} - {r['authors']}")
    print(str(desc.get(r["book_id"], ""))[:450], "...")
    while True:
        a = input("1 / 0 / s / q > ").strip().lower()
        if a in ("1", "0", "s", "q"):
            break
    if a == "q":
        break
    if a != "s":
        df.loc[i, "relevant"] = int(a)
        df.to_csv(PATH, index=False, encoding="utf-8-sig")

df.to_csv(PATH, index=False, encoding="utf-8-sig")
print("saved.")