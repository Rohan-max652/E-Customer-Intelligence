import pandas as pd

# Load products dataset
products = pd.read_csv("olist_products_dataset.csv")

print("Dataset shape:", products.shape)

print("\nFirst 5 rows:")
print(products.head())

print("\nMissing values:")
print(products.isnull().sum())

print("\nDuplicate rows:", products.duplicated().sum())
print("Duplicate product IDs:",
      products["product_id"].duplicated().sum())

print("\nUnique product IDs:", products["product_id"].nunique())
print("Unique product categories:",
      products["product_category_name"].nunique())

print("\nNumeric column summary:")
print(products.describe())

print("\nBlank category names:",
      products["product_category_name"].fillna("").str.strip().eq("").sum())

# Inspect products with missing categories
print("\nProducts with missing categories:")
print(products[products["product_category_name"].isnull()].head(10))

# Count rows with missing product attributes
print("\nRows missing category:")
print(products["product_category_name"].isnull().sum())

print("\nRows missing any physical dimension:")
dimension_cols = [
    "product_weight_g",
    "product_length_cm",
    "product_height_cm",
    "product_width_cm"
]
print(products[dimension_cols].isnull().any(axis=1).sum())

# Check invalid physical measurements
print("\nNon-positive physical measurements:")
print((products[dimension_cols].le(0).any(axis=1)).sum())

# Inspect products with non-positive measurements
dimension_cols = [
    "product_weight_g",
    "product_length_cm",
    "product_height_cm",
    "product_width_cm"
]

invalid_dimensions = products[
    products[dimension_cols].le(0).any(axis=1)
]

print("\nProducts with non-positive measurements:")
print(invalid_dimensions[
    ["product_id"] + dimension_cols
])

print("\nProducts missing physical measurements:")
print(products[
    products[dimension_cols].isnull().any(axis=1)
][["product_id"] + dimension_cols])

# Clean product data

# Replace missing categories with an explicit label.
# This preserves products without inventing their category.
products["product_category_name"] = (
    products["product_category_name"].fillna("unknown")
)

# Keep the missing metadata fields as NaN.
# Missing information should not be replaced with invented values.

# Flag products with invalid or missing physical measurements.
dimension_cols = [
    "product_weight_g",
    "product_length_cm",
    "product_height_cm",
    "product_width_cm"
]

products["has_invalid_dimensions"] = (
    products[dimension_cols].isnull().any(axis=1)
    | products[dimension_cols].le(0).any(axis=1)
)

# Save the cleaned dataset
products.to_csv("data/cleaned_products.csv", index=False)

print("\nCleaned product dataset saved successfully.")
print("Final shape:", products.shape)
print(
    "Products with invalid or missing dimensions:",
    products["has_invalid_dimensions"].sum()
)
print(
    "Missing product categories:",
    products["product_category_name"].eq("unknown").sum()
)
