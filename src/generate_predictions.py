# ==================================================
# FinGuard - Prediction Pipeline Integration
# ==================================================

import pandas as pd
import sqlite3
import joblib

from pathlib import Path
from contextlib import closing


# 1. Define project paths

BASE_DIR = Path(__file__).resolve().parent.parent

DB_FILE = BASE_DIR / "database" / "fraud.db"

MODEL_FILE = (
    BASE_DIR / "models" / "random_forest_model.joblib"
)

REPORT_DIR = BASE_DIR / "reports"

REPORT_DIR.mkdir(parents=True, exist_ok=True)


# 2. Load trained model

bundle = joblib.load(MODEL_FILE)

model = bundle["model"]
features = bundle["features"]
threshold = bundle["threshold"]
model_version = bundle["model_version"]

print("Model loaded successfully!")


# 3. Connect to database

if not DB_FILE.is_file():
    raise FileNotFoundError(DB_FILE)

with closing(sqlite3.connect(DB_FILE,timeout=30)) as conn:

    conn.execute("PRAGMA foreign_keys = ON")

    df = pd.read_sql_query(
        "SELECT * FROM transactions ORDER BY Time, transaction_id",
        conn
    )

    # 4. Reconstruct original held-out test dataset

    if len(df) != bundle["dataset_rows"]:
        raise ValueError("Dataset size has changed")

    test = df[
        df["Time"] >= bundle["test_start_time"]
    ].copy()

    if len(test) != bundle["test_rows"]:
        raise ValueError("Test dataset size has changed")

    print("Test transactions:", len(test))


    # 5. Generate predictions

    X = test[features]

    scores = model.predict_proba(X)[:, 1]

    predictions = (scores >= threshold).astype(int)


    # 6. Prepare prediction records

    results = pd.DataFrame({
        "transaction_id": test["transaction_id"].values,
        "predicted_class": predictions,
        "model_score": scores,
        "model_version": model_version
    })


    # 7. Create prediction table and insert records

    with conn:

        conn.execute("""
            CREATE TABLE IF NOT EXISTS fraud_predictions (
                transaction_id INTEGER NOT NULL,
                predicted_class INTEGER NOT NULL
                    CHECK (predicted_class IN (0, 1)),
                model_score REAL NOT NULL
                    CHECK (model_score BETWEEN 0 AND 1),
                model_version TEXT NOT NULL,

                PRIMARY KEY (transaction_id, model_version),

                FOREIGN KEY (transaction_id)
                    REFERENCES transactions(transaction_id)
            )
        """)

        records = [
            (
                int(row.transaction_id),
                int(row.predicted_class),
                float(row.model_score),
                row.model_version
            )
            for row in results.itertuples(index=False)
        ]

        conn.executemany("""
            INSERT INTO fraud_predictions (
                transaction_id,
                predicted_class,
                model_score,
                model_version
            )
            VALUES (?, ?, ?, ?)

            ON CONFLICT(transaction_id, model_version)
            DO UPDATE SET
                predicted_class = excluded.predicted_class,
                model_score = excluded.model_score
        """, records)

    print("Predictions stored in SQL successfully!")


    # 8. Join transactions and predictions

    prediction_report = pd.read_sql_query("""
        SELECT
            t.transaction_id,
            t.Time,
            CAST(t.Time / 3600 AS INTEGER) AS elapsed_hour,
            t.Amount,
            t.Class,
            p.predicted_class,
            p.model_score,
            p.model_version,

            CASE
                WHEN t.Class = 1 AND p.predicted_class = 1
                    THEN 'True Positive'
                WHEN t.Class = 0 AND p.predicted_class = 0
                    THEN 'True Negative'
                WHEN t.Class = 0 AND p.predicted_class = 1
                    THEN 'False Positive'
                ELSE 'False Negative'
            END AS prediction_outcome

        FROM transactions AS t

        JOIN fraud_predictions AS p
            ON t.transaction_id = p.transaction_id

        WHERE p.model_version = ?

        ORDER BY t.transaction_id

    """, conn, params=(model_version,))


    # 9. Export predictions for Power BI

    prediction_report.to_csv(
        REPORT_DIR / "fraud_predictions.csv",
        index=False
    )


    # 10. Create full-dataset transaction overview

    overview = pd.read_sql_query("""
        SELECT
            CAST(Time / 3600 AS INTEGER) AS elapsed_hour,

            COUNT(*) AS total_transactions,

            SUM(Class) AS fraudulent_transactions,

            COUNT(*) - SUM(Class)
                AS legitimate_transactions,

            SUM(Amount) AS total_amount,

            SUM(
                CASE WHEN Class = 1
                    THEN Amount ELSE 0
                END
            ) AS fraud_amount

        FROM transactions

        GROUP BY elapsed_hour

        ORDER BY elapsed_hour

    """, conn)

    overview.to_csv(
        REPORT_DIR / "transaction_overview.csv",
        index=False
    )


# 11. Execution summary

print("\nPrediction records:", len(prediction_report))

print("\nPrediction outcomes:")

print(
    prediction_report["prediction_outcome"].value_counts()
)

print("\nPower BI datasets exported successfully!")

print("Prediction pipeline completed!")