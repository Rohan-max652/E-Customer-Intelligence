
import pandas as pd

# Load sellers dataset
sellers = pd.read_csv("olist_sellers_dataset.csv")

print("Dataset shape:", sellers.shape)

print("\nFirst 5 rows:")
print(sellers.head())

print("\nMissing values:")
print(sellers.isnull().sum())

print("\nDuplicate rows:", sellers.duplicated().sum())
print("Duplicate seller IDs:", sellers["seller_id"].duplicated().sum())

print("\nUnique seller IDs:", sellers["seller_id"].nunique())

print("\nBlank seller IDs:",
      sellers["seller_id"].fillna("").str.strip().eq("").sum())

print("\nMissing location values:")
location_cols = [
    "seller_zip_code_prefix",
    "seller_city",
    "seller_state"
]
print(sellers[location_cols].isnull().sum())

print("\nBlank city names:",
      sellers["seller_city"].fillna("").str.strip().eq("").sum())

print("\nSeller records by state:")
print(sellers["seller_state"].value_counts(dropna=False))

print("\nNumeric column summary:")
print(sellers.describe())


# Clean seller data

# Standardize text fields by removing accidental surrounding spaces.
sellers["seller_city"] = sellers["seller_city"].str.strip()
sellers["seller_state"] = sellers["seller_state"].str.strip().str.upper()

# Treat postal codes as strings because they are identifiers,
# not quantities used in arithmetic.
sellers["seller_zip_code_prefix"] = (
    sellers["seller_zip_code_prefix"].astype(str).str.zfill(5)
)

# Save cleaned dataset
sellers.to_csv("data/cleaned_sellers.csv", index=False)

print("\nCleaned seller dataset saved successfully.")
print("Final shape:", sellers.shape)
print("Duplicate seller IDs:", sellers["seller_id"].duplicated().sum())
print("Missing values after cleaning:", sellers.isnull().sum().sum())
