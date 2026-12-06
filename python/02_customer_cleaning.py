import pandas as pd

# Load customers dataset
customers = pd.read_csv("olist_customers_dataset.csv")

print("Dataset shape:", customers.shape)

print("\nFirst 5 rows:")
print(customers.head())

print("\nMissing values:")
print(customers.isnull().sum())

print("\nDuplicate rows:", customers.duplicated().sum())
print("Duplicate customer IDs:",
      customers["customer_id"].duplicated().sum())

print("Unique customer IDs:",
      customers["customer_id"].nunique())

print("Unique customer identities:",
      customers["customer_unique_id"].nunique())

# Check repeated customer identities
identity_counts = customers["customer_unique_id"].value_counts()

print("\nRepeated customer identities:")
print("Identities appearing more than once:",
      (identity_counts > 1).sum())

print("\nTop repeated identities:")
print(identity_counts[identity_counts > 1].head(10))

# Check missing and blank values
print("\nBlank customer IDs:",
      customers["customer_id"].eq("").sum())

print("Blank customer identities:",
      customers["customer_unique_id"].eq("").sum())

# Check customer location data
print("\nUnique customer cities:",
      customers["customer_city"].nunique())

print("Unique customer states:",
      customers["customer_state"].nunique())

print("\nTop 10 cities by customer records:")
print(customers["customer_city"].value_counts().head(10))

print("\nCustomer records by state:")
print(customers["customer_state"].value_counts())

# Validate customer location fields
print("\nMissing location values:")
print(customers[["customer_city", "customer_state",
                 "customer_zip_code_prefix"]].isnull().sum())

print("\nBlank city names:",
      customers["customer_city"].str.strip().eq("").sum())

print("\nInvalid state codes:")
print(sorted(set(customers["customer_state"].dropna()) -
             set([
                 "AC", "AL", "AP", "AM", "BA", "CE", "DF",
                 "ES", "GO", "MA", "MT", "MS", "MG", "PA",
                 "PB", "PR", "PE", "PI", "RJ", "RN", "RS",
                 "RO", "RR", "SC", "SP", "SE", "TO"
             ])))
# Save validated customer dataset
customers.to_csv(
    "data/cleaned_customers.csv",
    index=False
)

print("\nCleaned customer dataset saved successfully.")