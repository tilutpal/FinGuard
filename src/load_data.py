import pandas as pd 
import sqlite3
from pathlib import Path 

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_FILE = BASE_DIR / "data" / "processed" / "creditcard_cleaned.csv"
DB_FILE = BASE_DIR / "database" / "fraud.db"

df = pd.read_csv(DATA_FILE)
print("Dataset shape :" , df.shape)

DB_FILE.parent.mkdir(parents=True , exist_ok=True)
conn = sqlite3.connect(DB_FILE)
print("Database connected successfullly")

features = " ,  ".join(
    f"V{i} REAL NOT NULL " for i in range(1, 29)
)

conn.execute(f""" 
CREATE TABLE IF NOT EXISTS transactions (
transaction_id INTEGER PRIMARY KEY , 
Time REAL NOT NULL CHECK (Time >=0),
{features} , 
Amount REAL NOT NULL CHECK (Amount >=0) , 
Class INTEGER NOT NULL CHECK (CLASS IN (0,1))
)
""")

print("Table created successfully")

existing_rows = conn.execute("""
SELECT COUNT(*) FROM transactions
""").fetchone()[0]

if existing_rows == 0 :
    df.to_sql(
        "transactions",
        conn,
        if_exists="append",
        index=False
    )

    print("Data inserted successfully")
else :
    print("Table already contains data . Skipping insertion .") 

result = conn.execute("""
SELECT COUNT(*) 
FROM transactions 
""").fetchone()

print("Total database records:" , result[0])

result = conn.execute("""
SELECT Class , COUNT(*)
FROM transactions
GROUP BY Class 
ORDER BY Class 

""").fetchall()

print("Class distribution :" , result)

conn.commit()
conn.close()

print("Database connection closed")
print("Data loading completed successfully")
