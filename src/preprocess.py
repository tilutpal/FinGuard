import pandas as pd 
import numpy as np 
from pathlib import Path 

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_FILE=BASE_DIR/"data"/"Raw"/"creditcard.csv"
OUTPUT_FILE=BASE_DIR/"data"/"processed"/"creditcard_cleaned.csv"

df=pd.read_csv(RAW_FILE)
print("Original Shape :" , df.shape)

if df.isnull().any().any():
    raise ValueError("Missing values detected")
if np.isinf(df.select_dtypes(include="number")).any().any():
    raise ValueError ("Infinite values detected")
if(df["Amount"] < 0).any():
    raise ValueError("Negative transaction amounts detected")
if(df["Time"] < 0).any():
    raise ValueError("Negative time values detected")
if not df["Class"].isin([0,1]).all():
    raise ValueError("Invalid class lebels detected")

df_clean = df.drop_duplicates().copy()

df_clean = df_clean.sort_values(
    by="Time",kind="stable"
).reset_index(drop=True)

df_clean.insert(
    0,
    "transaction_id",
    range(1 , len(df_clean)+1 )
)

OUTPUT_FILE.parent.mkdir(parents=True , exist_ok=True)
df_clean.to_csv(OUTPUT_FILE , index=False)

print("Original transactions:", len(df))
print("Duplicates removed:", len(df) - len(df_clean))
print("Cleaned transactions:", len(df_clean))
print("Fraudulent transactions:", df_clean["Class"].sum())
print("Fraud percentage:", df_clean["Class"].mean() * 100)

print("End of script reached")

