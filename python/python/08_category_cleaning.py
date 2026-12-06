import pandas as pd

# 1. Load original dataset
categories = pd.read_csv("product_category_name_translation.csv")

# 2. Inspect dataset
print("Original shape:", categories.shape)

# 3. Standardize text columns
categories["product_category_name"] = (
    categories["product_category_name"].str.strip()
)

categories["product_category_name_english"] = (
    categories["product_category_name_english"].str.strip().str.lower()
)

# 4. Check missing values
print("\nMissing values:")
print(categories.isnull().sum())

# 5. Check duplicates
print("\nDuplicate rows:", categories.duplicated().sum())

# 6. Validate unique category names
print(
    "\nDuplicate Portuguese categories:",
    categories["product_category_name"].duplicated().sum()
)

print(
    "\nDuplicate English categories:",
    categories["product_category_name_english"].duplicated().sum()
)

# 7. Save cleaned dataset
categories.to_csv("data/cleaned_category_translation.csv", index=False)

print("\nCleaned dataset saved successfully!")
print("Final shape:", categories.shape)
