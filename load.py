import sqlite3
import pandas as pd
import os

DB_PATH = "favorita.db"
DATA_DIR = "data"

# Remove existing DB if re-running
if os.path.exists(DB_PATH):
    os.remove(DB_PATH)

conn = sqlite3.connect(DB_PATH)
print("Connected to SQLite database.")

# 1. Load smaller dimension tables
small_tables = {
    "stores": "stores.csv",
    "oil": "oil.csv",
    "holidays": "holidays_events.csv",
    "transactions": "transactions.csv"
}

for table_name, file_name in small_tables.items():
    df = pd.read_csv(os.path.join(DATA_DIR, file_name))
    df.to_sql(table_name, conn, if_exists="replace", index=False)
    print(f"Loaded {table_name}: {len(df):,} rows")

# 2. Load train.csv in chunks to protect RAM
print("Loading train.csv in chunks...")
chunk_size = 250_000
for i, chunk in enumerate(pd.read_csv(os.path.join(DATA_DIR, "train.csv"), chunksize=chunk_size)):
    chunk.to_sql("sales", conn, if_exists="append", index=False)
    print(f"  Inserted chunk {i + 1}")

# 3. Create Indexes for fast SQL querying
print("Creating indexes...")
cursor = conn.cursor()
cursor.execute("CREATE INDEX idx_sales_date ON sales(date);")
cursor.execute("CREATE INDEX idx_sales_store ON sales(store_nbr);")
cursor.execute("CREATE INDEX idx_sales_family ON sales(family);")
cursor.execute("CREATE INDEX idx_oil_date ON oil(date);")
cursor.execute("CREATE INDEX idx_holidays_date ON holidays(date);")
conn.commit()

conn.close()
print("Database setup complete!")