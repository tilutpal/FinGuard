# FinGuard — Credit Card Fraud Detection & Analytics

## Project Overview

FinGuard is an end-to-end financial transaction analytics
and machine learning project designed to identify fraudulent
credit card transactions, analyse transaction patterns and
evaluate fraud detection performance through interactive
Power BI dashboards.

The project integrates Python, SQL, machine learning and
business intelligence into a single analytical pipeline.

## Project Objectives

- Clean and validate historical financial transaction data.
- Identify transaction patterns using exploratory data analysis.
- Perform financial transaction analysis using SQL.
- Develop and compare fraud detection models.
- Optimise the classification threshold using validation data.
- Evaluate the selected model on an unseen test dataset.
- Build interactive dashboards for transaction monitoring
  and fraud investigation.

## Technology Stack

| Technology | Application |
|---|---|
| Python | Data processing and automation |
| Pandas | Data manipulation |
| NumPy | Numerical operations |
| Matplotlib and Seaborn | Exploratory data analysis |
| SQLite | Database management |
| SQL | Transaction analytics |
| Scikit-learn | Machine learning |
| Joblib | Model persistence |
| Power BI | Business intelligence and dashboards |
| Jupyter Notebook | Experimentation and analysis |
| Git and GitHub | Version control |

## Project Architecture

Raw Dataset
    |
Data Validation and Preprocessing
    |
Cleaned Dataset
    |
SQLite Database and SQL Analytics
    |
Exploratory Data Analysis
    |
Machine Learning and Threshold Optimisation
    |
Saved Random Forest Model
    |
Prediction Pipeline
    |
SQL Prediction Storage and CSV Exports
    |
Power BI Dashboards

## Dataset

Source: [Credit Card Fraud Detection - Kaggle](https://www.kaggle.com/datasets/mlg-ulb/creditcardfraud)

The dataset contains anonymised credit card transactions
recorded over approximately two days.

### Dataset Summary

| Metric | Value |
|---|---:|
| Original transactions | 284,807 |
| Original features and target columns | 31 |
| Duplicate records removed | 1,081 |
| Cleaned transactions | 283,726 |
| Legitimate transactions | 283,253 |
| Fraudulent transactions | 473 |
| Fraud rate | 0.167% |
| Model input features | 30 |

The dataset is highly imbalanced, making conventional
accuracy insufficient as the sole evaluation metric.

## Data Preprocessing

The preprocessing pipeline performs:

- Missing value validation
- Infinite value validation
- Negative amount and time validation
- Target label validation
- Duplicate removal
- Chronological sorting
- Unique transaction ID generation

Zero-amount transactions and unusually large transactions
were retained because insufficient information was available
to justify removing them.

The original dataset was preserved without modification.

Exact duplicate removal was an analytical assumption,
as transaction-level identifiers were unavailable in the
original dataset.

## SQL Analytics

The cleaned dataset was stored in a SQLite database.

SQL analysis included:

- Transaction volume analysis
- Fraud rate calculation
- Transaction amount analysis
- Hourly fraud patterns
- Fraudulent versus legitimate transaction analysis
- Common table expressions
- Window functions
- Running totals
- Rolling fraud rates
- SQL views

## Exploratory Data Analysis

Exploratory analysis focused on:

- Class imbalance
- Transaction amount distributions
- Hourly transaction patterns
- Fraud frequency
- Correlation analysis
- Differences between fraudulent and legitimate transactions

## Machine Learning Methodology

Two classification models were developed:

1. Logistic Regression
2. Random Forest

The dataset was split chronologically into training,
validation and testing subsets to reduce the risk of
temporal data leakage.

| Dataset | Transactions | Fraud Cases |
|---|---:|---:|
| Training | 170,235 | 342 |
| Validation | 56,745 | 57 |
| Testing | 56,746 | 74 |

Class weighting was used to address class imbalance.

Classification thresholds were optimised using the
validation dataset, with F1 score as the selection criterion.

## Model Comparison — Validation Dataset

| Model | Precision | Recall | F1 Score | Average Precision |
|---|---:|---:|---:|---:|
| Logistic Regression | 93.02% | 70.18% | 80.00% | 77.27% |
| Random Forest | 95.56% | 75.44% | 84.31% | 75.83% |

Random Forest was selected based on its superior validation
F1 score.

Optimised classification threshold: 0.239761

## Final Model Performance — Test Dataset

| Evaluation Metric | Result |
|---|---:|
| Accuracy | 99.96% |
| Precision | 90.32% |
| Recall | 75.68% |
| F1 Score | 82.35% |
| Average Precision | 82.19% |

### Confusion Matrix

| Actual / Predicted | Legitimate | Fraudulent |
|---|---:|---:|
| Legitimate | 56,666 | 6 |
| Fraudulent | 18 | 56 |

The model correctly detected 56 out of 74 fraudulent
transactions in the held-out test dataset, while generating
only six false positives.

However, 18 fraudulent transactions remained undetected.

## Automated Prediction Pipeline

The prediction pipeline:

- Loads the trained Random Forest model.
- Retrieves the held-out test transactions.
- Generates model scores.
- Applies the optimised classification threshold.
- Classifies prediction outcomes.
- Stores prediction records in SQLite.
- Exports datasets for Power BI reporting.

## Power BI Dashboards

### Page 1 — Transaction Overview

Provides transaction volume, fraud rate, transaction amounts,
hourly trends and fraudulent transaction analysis.

![Transaction Overview](reports/screenshots/transaction_overview.png)

### Page 2 — Model Performance

Displays model evaluation metrics, validation model comparison,
confusion matrix and prediction outcomes.

![Model Performance](reports/screenshots/model_performance.png)

### Page 3 — Transaction Review

Provides individual transaction inspection using interactive
filters for predicted class, prediction outcome and elapsed hour.

![Transaction Review](reports/screenshots/transaction_review.png)

## How to Run the Project

1. Clone or download the repository.
2. Create a Python virtual environment.
3. Install the required dependencies:

   `python -m pip install -r requirements.txt`

4. Download creditcard.csv from the dataset source.
5. Place the dataset inside data/Raw/.
6. Run src/preprocess.py.
7. Run src/load_data.py.
8. Execute the notebooks in numerical order.
9. Run src/generate_predictions.py.
10. Import the exported reporting datasets into Power BI.

Raw datasets, generated database files and trained model
artifacts are excluded from version control.

## Limitations

- The dataset covers a short historical period.
- Anonymised features limit business-level interpretation.
- Duplicate records may represent genuine repeated transactions.
- The selected model misses some fraudulent transactions.
- Model scores are not calibrated fraud probabilities.
- Performance on future real-world transactions is unverified.

FinGuard is an educational analytics project and is not a
production-ready fraud prevention system.

## Future Improvements

- Model explainability using SHAP
- Additional classification model comparisons
- Probability calibration
- Cost-sensitive threshold optimisation
- Model monitoring and drift detection
- Real-time prediction API

## Author

Tilutpal Borpatra

B.Tech — Electronics and Communication Engineering

Interests: Data Analytics, SQL, Machine Learning and
Business Intelligence.