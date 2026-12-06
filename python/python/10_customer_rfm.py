import pandas as pd

# Load cleaned datasets
orders = pd.read_csv("data/cleaned_orders.csv")
payments = pd.read_csv("data/cleaned_payments.csv")
customers = pd.read_csv("data/cleaned_customers.csv")

# Convert order purchase date
orders["order_purchase_timestamp"] = pd.to_datetime(
    orders["order_purchase_timestamp"]
)

# Keep only delivered orders
delivered_orders = orders[
    orders["order_status"] == "delivered"
].copy()

# Merge customer IDs
customer_orders = delivered_orders.merge(
    customers[["customer_id", "customer_unique_id"]],
    on="customer_id",
    how="left"
)

# Calculate order value from payments
order_payments = payments.groupby("order_id")[
    "payment_value"
].sum().reset_index()

customer_orders = customer_orders.merge(
    order_payments,
    on="order_id",
    how="left"
)

# Reference date for recency
snapshot_date = customer_orders[
    "order_purchase_timestamp"
].max() + pd.Timedelta(days=1)

# Calculate RFM metrics
rfm = customer_orders.groupby("customer_unique_id").agg(
    Recency=("order_purchase_timestamp",
             lambda x: (snapshot_date - x.max()).days),
    Frequency=("order_id", "nunique"),
    Monetary=("payment_value", "sum")
).reset_index()

# Save RFM dataset
rfm.to_csv("data/customer_rfm.csv", index=False)

print("RFM dataset created successfully!")
print("Customers:", len(rfm))
print(rfm.describe())
print("\nFirst 10 customers:")
print(rfm.head(10))