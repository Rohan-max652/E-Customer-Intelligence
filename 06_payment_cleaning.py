
import pandas as pd

# Load payment data
payments = pd.read_csv("olist_order_payments_dataset.csv")

print("Dataset shape:", payments.shape)
print("\nFirst 5 rows:")
print(payments.head())

print("\nColumn names:")
print(payments.columns.tolist())

print("\nMissing values:")
print(payments.isnull().sum())

print("\nDuplicate rows:", payments.duplicated().sum())

print("\nPayment types:")
print(payments["payment_type"].value_counts(dropna=False))

print("\nPayment installments summary:")
print(payments["payment_installments"].describe())

print("\nPayment value summary:")
print(payments["payment_value"].describe())

print("\nInvalid payment values:")
print("Zero or negative values:", (payments["payment_value"] <= 0).sum())
print("Negative installments:", (payments["payment_installments"] < 0).sum())

print("\nDuplicate order-payment records:")
print(
    payments.duplicated(
        subset=["order_id", "payment_sequential"]
    ).sum()
)

# Investigate zero or negative payment values
print("\nRecords with zero or negative payment values:")
print(
    payments.loc[
        payments["payment_value"] <= 0
    ].to_string(index=False)
)

# Investigate zero installments
print("\nRecords with zero installments:")
print(
    payments.loc[
        payments["payment_installments"] == 0
    ].to_string(index=False)
)

# Investigate undefined payment types
print("\nRecords with undefined payment types:")
print(
    payments.loc[
        payments["payment_type"] == "not_defined"
    ].to_string(index=False)
)

# Check payment sequential numbering
print("\nPayment sequential value counts:")
print(payments["payment_sequential"].value_counts().sort_index())

# Check repeated orders: these may have multiple legitimate payments
print("\nOrders with multiple payment records:")
print(
    payments.groupby("order_id").size()
    .value_counts()
    .sort_index()
)

import pandas as pd
from pathlib import Path

# Load the original dataset
payments = pd.read_csv("olist_order_payments_dataset.csv")

print("Original dataset shape:", payments.shape)

# 1. Standardize payment type text
payments["payment_type"] = (
    payments["payment_type"].astype("string").str.strip().str.lower()
)

# 2. Treat identifiers as text
payments["order_id"] = payments["order_id"].astype("string").str.strip()

# 3. Create quality flags instead of silently deleting questionable records
payments["is_zero_or_negative_payment"] = payments["payment_value"] <= 0

payments["is_undefined_payment_type"] = (
    payments["payment_type"].eq("not_defined")
)

payments["has_zero_installments"] = (
    payments["payment_installments"] == 0
)

# 4. Check required identifiers
payments["has_missing_order_id"] = (
    payments["order_id"].isna() | payments["order_id"].eq("")
)

# 5. Remove exact duplicate rows only
payments_cleaned = payments.drop_duplicates().copy()

# 6. Save the cleaned dataset
output_path = Path("data")
output_path.mkdir(parents=True, exist_ok=True)

payments_cleaned.to_csv(
    output_path / "cleaned_payments.csv",
    index=False
)

# 7. Validate and report
print("\nCleaning completed.")
print("Original rows:", len(payments))
print("Final rows:", len(payments_cleaned))
print("Exact duplicate rows removed:", len(payments) - len(payments_cleaned))
print(
    "Zero or negative payment records:",
    payments_cleaned["is_zero_or_negative_payment"].sum()
)
print(
    "Undefined payment types:",
    payments_cleaned["is_undefined_payment_type"].sum()
)
print(
    "Zero-installment records:",
    payments_cleaned["has_zero_installments"].sum()
)
print(
    "Missing order IDs:",
    payments_cleaned["has_missing_order_id"].sum()
)
print("Final shape:", payments_cleaned.shape)
print("Saved to: data/cleaned_payments.csv")
