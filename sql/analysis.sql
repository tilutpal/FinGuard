-- ==================================================
-- FinGuard: Financial Fraud Detection and Analytics
-- ==================================================


-- LEVEL 1: BASIC SQL ANALYSIS
-- ==================================================


-- Query 1: Total number of transactions

SELECT COUNT(*) AS total_transactions
FROM transactions;


-- Query 2: Legitimate and fraudulent transaction counts

SELECT
    CASE
        WHEN Class = 0 THEN 'Legitimate'
        WHEN Class = 1 THEN 'Fraudulent'
    END AS transaction_type,
    COUNT(*) AS total_transactions
FROM transactions
GROUP BY Class;


-- Query 3: Overall fraud percentage

SELECT
    COUNT(*) AS total_transactions,
    SUM(Class) AS fraudulent_transactions,
    ROUND(SUM(Class) * 100.0 / COUNT(*), 6)
        AS fraud_percentage
FROM transactions;


-- Query 4: Total transaction amount by class

SELECT
    CASE
        WHEN Class = 0 THEN 'Legitimate'
        WHEN Class = 1 THEN 'Fraudulent'
    END AS transaction_type,
    ROUND(SUM(Amount), 2) AS total_amount
FROM transactions
GROUP BY Class;


-- Query 5: Statistical comparison of transaction amounts

SELECT
    CASE
        WHEN Class = 0 THEN 'Legitimate'
        WHEN Class = 1 THEN 'Fraudulent'
    END AS transaction_type,
    ROUND(AVG(Amount), 2) AS average_amount,
    MIN(Amount) AS minimum_amount,
    MAX(Amount) AS maximum_amount
FROM transactions
GROUP BY Class;



-- LEVEL 2: INTERMEDIATE SQL ANALYSIS
-- ==================================================


-- Query 6: Elapsed hours with the most fraudulent transactions

SELECT
    CAST(Time / 3600 AS INTEGER) AS elapsed_hour,
    SUM(Class) AS fraud_count
FROM transactions
GROUP BY elapsed_hour
ORDER BY fraud_count DESC;


-- Query 7: Fraud rate across transaction amount ranges

WITH amount_groups AS (
    SELECT
        CASE
            WHEN Amount = 0 THEN 'Zero'
            WHEN Amount < 100 THEN 'Below 100'
            WHEN Amount < 500 THEN '100-499.99'
            WHEN Amount < 1000 THEN '500-999.99'
            ELSE '1000 and above'
        END AS amount_range,
        Class
    FROM transactions
)

SELECT
    amount_range,
    COUNT(*) AS total_transactions,
    SUM(Class) AS fraud_count,
    ROUND(SUM(Class) * 100.0 / COUNT(*), 4)
        AS fraud_percentage
FROM amount_groups
GROUP BY amount_range
ORDER BY fraud_percentage DESC;


-- Query 8: Transactions above the overall average amount

SELECT
    Class,
    COUNT(*) AS above_average_transactions,
    ROUND(AVG(Amount), 2) AS average_amount
FROM transactions
WHERE Amount > (
    SELECT AVG(Amount)
    FROM transactions
)
GROUP BY Class;


-- Query 9: Top 10 highest-value fraudulent transactions

SELECT
    transaction_id,
    Time,
    Amount,
    Class
FROM transactions
WHERE Class = 1
ORDER BY Amount DESC
LIMIT 10;


-- Query 10: Hourly transaction volume and fraud trends

SELECT
    CAST(Time / 3600 AS INTEGER) AS elapsed_hour,
    COUNT(*) AS total_transactions,
    SUM(Class) AS fraud_count,
    COUNT(*) - SUM(Class) AS legitimate_count,
    ROUND(SUM(Class) * 100.0 / COUNT(*), 4)
        AS fraud_percentage
FROM transactions
GROUP BY elapsed_hour
ORDER BY elapsed_hour;



-- LEVEL 3: ADVANCED SQL ANALYSIS
-- ==================================================


-- Query 11: Running total of fraudulent transactions

WITH hourly_fraud AS (
    SELECT
        CAST(Time / 3600 AS INTEGER) AS elapsed_hour,
        SUM(Class) AS fraud_count
    FROM transactions
    GROUP BY elapsed_hour
)

SELECT
    elapsed_hour,
    fraud_count,
    SUM(fraud_count) OVER (
        ORDER BY elapsed_hour
        ROWS BETWEEN UNBOUNDED PRECEDING
        AND CURRENT ROW
    ) AS cumulative_fraud
FROM hourly_fraud
ORDER BY elapsed_hour;


-- Query 12: Rolling three-hour fraud rate

WITH hourly_data AS (
    SELECT
        CAST(Time / 3600 AS INTEGER) AS elapsed_hour,
        COUNT(*) AS total_transactions,
        SUM(Class) AS fraud_count
    FROM transactions
    GROUP BY elapsed_hour
)

SELECT
    elapsed_hour,
    total_transactions,
    fraud_count,

    ROUND(
        100.0 * SUM(fraud_count) OVER (
            ORDER BY elapsed_hour
            RANGE BETWEEN 2 PRECEDING AND CURRENT ROW
        )
        /
        SUM(total_transactions) OVER (
            ORDER BY elapsed_hour
            RANGE BETWEEN 2 PRECEDING AND CURRENT ROW
        ),
        4
    ) AS rolling_fraud_percentage

FROM hourly_data
ORDER BY elapsed_hour;


-- Query 13: Rank elapsed hours according to fraud rate

WITH hourly_data AS (
    SELECT
        CAST(Time / 3600 AS INTEGER) AS elapsed_hour,
        COUNT(*) AS total_transactions,
        SUM(Class) * 100.0 / COUNT(*) AS fraud_rate
    FROM transactions
    GROUP BY elapsed_hour
)

SELECT
    elapsed_hour,
    total_transactions,
    ROUND(fraud_rate, 4) AS fraud_percentage,
    DENSE_RANK() OVER (
        ORDER BY fraud_rate DESC
    ) AS fraud_rank
FROM hourly_data
ORDER BY fraud_rank, elapsed_hour;


-- Query 14: Compare hourly fraud rate with overall fraud rate

WITH overall AS (
    SELECT
        SUM(Class) * 100.0 / COUNT(*) AS overall_rate
    FROM transactions
),

hourly AS (
    SELECT
        CAST(Time / 3600 AS INTEGER) AS elapsed_hour,
        COUNT(*) AS total_transactions,
        SUM(Class) * 100.0 / COUNT(*) AS hourly_rate
    FROM transactions
    GROUP BY elapsed_hour
)

SELECT
    hourly.elapsed_hour,
    hourly.total_transactions,
    ROUND(hourly.hourly_rate, 4) AS hourly_fraud_rate,
    ROUND(overall.overall_rate, 4) AS overall_fraud_rate,

    ROUND(
        hourly.hourly_rate - overall.overall_rate, 4
    ) AS percentage_point_difference,

    CASE
        WHEN hourly.hourly_rate > overall.overall_rate
            THEN 'Above Average'
        WHEN hourly.hourly_rate < overall.overall_rate
            THEN 'Below Average'
        ELSE 'Equal to Average'
    END AS rate_comparison

FROM hourly
CROSS JOIN overall
ORDER BY elapsed_hour;


-- Query 15: Create a reusable hourly transaction summary view

CREATE VIEW IF NOT EXISTS transaction_summary AS

SELECT
    CAST(Time / 3600 AS INTEGER) AS elapsed_hour,
    COUNT(*) AS total_transactions,
    SUM(Class) AS fraudulent_transactions,
    COUNT(*) - SUM(Class) AS legitimate_transactions,
    ROUND(SUM(Amount), 2) AS total_amount,
    ROUND(AVG(Amount), 2) AS average_amount,
    ROUND(SUM(Class) * 100.0 / COUNT(*), 4)
        AS fraud_percentage
FROM transactions
GROUP BY elapsed_hour;


-- Retrieve data from the view

SELECT *
FROM transaction_summary
ORDER BY elapsed_hour;

