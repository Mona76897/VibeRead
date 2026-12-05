import sqlite3
import pandas as pd

df = pd.read_sql("SELECT * FROM books", sqlite3.connect("data/books.db"))
print(df["categories"].str.split(", ").explode().value_counts().head(15))

for _, r in df.sample(10, random_state=1).iterrows():
    print(f"\n[{r.book_id}] {r.title} - {r.authors}")
    print(r.categories)
    print(r.description[:300])