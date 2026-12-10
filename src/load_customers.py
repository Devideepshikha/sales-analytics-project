import pandas as pd
from sqlalchemy import text

from src.db import get_engine

CSV_PATH = "data/telco_churn.csv"

# CSV column name -> your SQL column name
COLUMN_NAMES = {
    "customerID": "customer_id", "gender": "gender", "SeniorCitizen": "senior_citizen",
    "Partner": "partner", "Dependents": "dependents", "tenure": "tenure_months",
    "PhoneService": "phone_service", "MultipleLines": "multiple_lines",
    "InternetService": "internet_service", "OnlineSecurity": "online_security",
    "OnlineBackup": "online_backup", "DeviceProtection": "device_protection",
    "TechSupport": "tech_support", "StreamingTV": "streaming_tv",
    "StreamingMovies": "streaming_movies", "Contract": "contract",
    "PaperlessBilling": "paperless_billing", "PaymentMethod": "payment_method",
    "MonthlyCharges": "monthly_charges", "TotalCharges": "total_charges", "Churn": "churn",
}


def read_customers(path=CSV_PATH):
    df = pd.read_csv(path).rename(columns=COLUMN_NAMES)
    # The 11 blank TotalCharges (" ") become empty values, stored as NULL in PostgreSQL
    df["total_charges"] = pd.to_numeric(df["total_charges"], errors="coerce")
    return df


def main():
    customers = read_customers()
    engine = get_engine()
    with engine.begin() as conn:
        conn.execute(text("TRUNCATE billing, customers"))  # start empty, so re-running is safe
        customers.to_sql("customers", conn, if_exists="append", index=False)
    print("Loaded customers:", len(customers))
    print("Customers with blank total_charges:", customers["total_charges"].isna().sum())


if __name__ == "__main__":
    main()