import pandas as pd

# Load cleaned orders
orders = pd.read_csv("data/cleaned_orders.csv")

# Keep delivered orders with valid delivery dates
delivery = orders[
    orders["delivery_status"].isin(["On Time", "Late"])
].copy()

# Convert purchase date to datetime
delivery["order_purchase_timestamp"] = pd.to_datetime(
    delivery["order_purchase_timestamp"]
)

# Extract month
delivery["month"] = (
    delivery["order_purchase_timestamp"]
    .dt.to_period("M")
    .astype(str)
)

# Group data by month
monthly_delivery = delivery.groupby("month").agg(
    total_orders=("order_id", "nunique"),
    on_time_orders=("delivery_status", lambda x: (x == "On Time").sum()),
    late_orders=("delivery_status", lambda x: (x == "Late").sum()),
    average_delivery_days=("delivery_days", "mean")
).reset_index()

# Calculate late delivery rate
monthly_delivery["late_delivery_rate_pct"] = (
    monthly_delivery["late_orders"]
    / monthly_delivery["total_orders"] * 100
).round(2)

monthly_delivery["average_delivery_days"] = (
    monthly_delivery["average_delivery_days"].round(2)
)

# Save report
monthly_delivery.to_csv(
    "data/monthly_delivery_performance.csv",
    index=False
)

print(monthly_delivery.to_string(index=False))
print("\nMonthly delivery report saved successfully!")