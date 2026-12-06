import pandas as pd

# Load order items dataset
items = pd.read_csv("olist_order_items_dataset.csv")

print("Dataset shape:", items.shape)

print("\nFirst 5 rows:")
print(items.head())

print("\nMissing values:")
print(items.isnull().sum())

print("\nDuplicate rows:", items.duplicated().sum())

print("Duplicate order-item combinations:",
      items.duplicated(subset=["order_id", "order_item_id"]).sum())

print("\nUnique orders:", items["order_id"].nunique())
print("Unique products:", items["product_id"].nunique())
print("Unique sellers:", items["seller_id"].nunique())

print("\nPrice summary:")
print(items["price"].describe())

print("\nFreight summary:")
print(items["freight_value"].describe())

print("\nInvalid prices:", (items["price"] < 0).sum())
print("Invalid freight values:", (items["freight_value"] < 0).sum())

import pandas as pd

items = pd.read_csv("olist_order_items_dataset.csv")

print("Dataset shape:", items.shape)

print("\nMissing values:")
print(items.isnull().sum())

print("\nDuplicate rows:", items.duplicated().sum())

print("Duplicate order-item combinations:",
      items.duplicated(
          subset=["order_id", "order_item_id"]
      ).sum())

print("\nUnique orders:", items["order_id"].nunique())
print("Unique products:", items["product_id"].nunique())
print("Unique sellers:", items["seller_id"].nunique())

print("\nPrice summary:")
print(items["price"].describe())

print("\nFreight summary:")
print(items["freight_value"].describe())

print("\nNegative prices:", (items["price"] < 0).sum())
print("Negative freight values:",
      (items["freight_value"] < 0).sum())

# Save validated order items dataset
items.to_csv(
    "data/cleaned_order_items.csv",
    index=False
)

print("\nCleaned order items dataset saved successfully.")