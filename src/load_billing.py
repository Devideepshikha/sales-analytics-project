import numpy as np
import pandas as pd
from sqlalchemy import text

from src.db import get_engine

LAST_BILL_MONTH = pd.Timestamp("2024-12-01")  # the most recent month in our data


def build_billing(customers, seed=42):
    """One bill per customer per month of tenure, plus some known mistakes."""
    rng = np.random.default_rng(seed)  # same mistakes every time you run it

    # One row per month of tenure (tenure 0 = no bills yet)
    billed = customers[customers["tenure_months"] > 0]
    bills = billed.loc[billed.index.repeat(billed["tenure_months"]),
                       ["customer_id", "monthly_charges"]].copy()
    months_back = bills.groupby("customer_id").cumcount(ascending=False)
    bills["bill_month"] = [LAST_BILL_MONTH - pd.DateOffset(months=int(m)) for m in months_back]
    bills = bills.rename(columns={"monthly_charges": "amount"})[["customer_id", "bill_month", "amount"]]
    bills = bills.reset_index(drop=True)

    # Mistake 1: 15 bills with the wrong amount
    wrong = rng.choice(bills.index, size=15, replace=False)
    bills.loc[wrong, "amount"] += rng.choice([5, 10, 15, 20], size=15)

    # Mistake 2: 8 bills with no amount
    rest = bills.index.difference(wrong)
    missing = rng.choice(rest, size=8, replace=False)
    bills.loc[missing, "amount"] = np.nan

    # Mistake 3: 20 bills charged twice
    dupes = bills.loc[rng.choice(rest.difference(missing), size=20, replace=False)]

    # Mistake 4: 10 bills for customers who don't exist
    ghosts = pd.DataFrame({
        "customer_id": [f"0000-GHOST{i}" for i in range(1, 11)],
        "bill_month": [LAST_BILL_MONTH] * 10,
        "amount": rng.choice([29.99, 49.99, 79.99], size=10),
    })

    bills = pd.concat([bills, dupes, ghosts], ignore_index=True)
    return bills.sample(frac=1, random_state=seed).reset_index(drop=True)  # shuffle the rows


def main():
    engine = get_engine()
    customers = pd.read_sql("SELECT customer_id, tenure_months, monthly_charges FROM customers", engine)
    bills = build_billing(customers)
    with engine.begin() as conn:
        conn.execute(text("TRUNCATE billing RESTART IDENTITY"))  # empty billing, restart bill_id at 1
        bills.to_sql("billing", conn, if_exists="append", index=False, chunksize=5000, method="multi")
    print("Loaded bills:", len(bills))


if __name__ == "__main__":
    main()