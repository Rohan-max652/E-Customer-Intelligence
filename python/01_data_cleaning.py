import pandas as pd

# Load the orders dataset
orders = pd.read_csv("olist_orders_dataset.csv")

# Basic inspection
print("Shape:", orders.shape)
print("\nColumns:")
print(orders.columns.tolist())

print("\nMissing values:")
print(orders.isnull().sum())

print("\nOrder status:")
print(orders["order_status"].value_counts())

# Convert date columns to datetime
date_columns = [
    "order_purchase_timestamp",
    "order_approved_at",
    "order_delivered_carrier_date",
    "order_delivered_customer_date",
    "order_estimated_delivery_date"
]

for column in date_columns:
    orders[column] = pd.to_datetime(orders[column], errors="coerce")

print("\nData types after date conversion:")
print(orders[date_columns].dtypes)

# Check for duplicate rows
print("\nDuplicate rows:", orders.duplicated().sum())

# Check duplicate order IDs
print("Duplicate order IDs:", orders["order_id"].duplicated().sum())

# Check duplicate customer IDs
print("Duplicate customer IDs:", orders["customer_id"].duplicated().sum())

# Check date sequence problems
print("\nDelivery before purchase:",
      (orders["order_delivered_customer_date"] <
       orders["order_purchase_timestamp"]).sum())

print("Approval before purchase:",
      (orders["order_approved_at"] <
       orders["order_purchase_timestamp"]).sum())

print("Carrier before approval:",
      (orders["order_delivered_carrier_date"] <
       orders["order_approved_at"]).sum())

print("Delivery before carrier:",
      (orders["order_delivered_customer_date"] <
       orders["order_delivered_carrier_date"]).sum())

# Inspect carrier-before-approval records
problem = orders[
    orders["order_delivered_carrier_date"] < orders["order_approved_at"]
]

print("\nCarrier before approval examples:")
print(
    problem[
        [
            "order_id",
            "order_status",
            "order_purchase_timestamp",
            "order_approved_at",
            "order_delivered_carrier_date"
        ]
    ].head(10)
)

# Create data-quality flags
orders["carrier_before_approval"] = (
    orders["order_delivered_carrier_date"]
    < orders["order_approved_at"]
)

orders["delivery_before_carrier"] = (
    orders["order_delivered_customer_date"]
    < orders["order_delivered_carrier_date"]
)

print("\nData-quality flags:")
print("Carrier before approval:",
      orders["carrier_before_approval"].sum())
print("Delivery before carrier:",
      orders["delivery_before_carrier"].sum())


# Delivery features
orders["delivery_days"] = (
    orders["order_delivered_customer_date"]
    - orders["order_purchase_timestamp"]
).dt.days

orders["estimated_delay_days"] = (
    orders["order_delivered_customer_date"]
    - orders["order_estimated_delivery_date"]
).dt.days

orders["is_late"] = orders["estimated_delay_days"] > 0

print("\nDelivery feature summary:")
print(orders[[
    "delivery_days",
    "estimated_delay_days",
    "is_late"
]].describe())


# Create delivery status
orders["delivery_status"] = orders["estimated_delay_days"].apply(
    lambda x: "Late" if x > 0 else "On Time"
)

print("\nDelivery status:")
print(orders["delivery_status"].value_counts())

print("\nDelivery status percentage:")
print(
    orders["delivery_status"]
    .value_counts(normalize=True)
    .mul(100)
    .round(2)
)

# Create delivery status including undelivered orders
orders["delivery_status"] = orders.apply(
    lambda row: (
        "Not Delivered"
        if pd.isna(row["order_delivered_customer_date"])
        else "Late"
        if row["estimated_delay_days"] > 0
        else "On Time"
    ),
    axis=1
)

print("\nFinal delivery status:")
print(orders["delivery_status"].value_counts())


# Save cleaned orders dataset
orders.to_csv(
    "data/cleaned_orders.csv",
    index=False
)

print("\nCleaned orders dataset saved successfully.")

# Verify the cleaned dataset
cleaned_orders = pd.read_csv("data/cleaned_orders.csv")

print("\nCleaned dataset validation:")
print("Rows:", cleaned_orders.shape[0])
print("Columns:", cleaned_orders.shape[1])
print("File exists and loads successfully.")
print("\nDelivery status counts:")
print(cleaned_orders["delivery_status"].value_counts())