import pandas as pd

# Load cleaned datasets
orders = pd.read_csv("data/cleaned_orders.csv")
customers = pd.read_csv("data/cleaned_customers.csv")

# Convert delivery dates
orders["order_delivered_customer_date"] = pd.to_datetime(
    orders["order_delivered_customer_date"], errors="coerce"
)

# Keep delivered orders only for delivery performance calculations
delivered = orders[
    orders["delivery_status"].isin(["On Time", "Late"])
].copy()

# Overall delivery KPIs
total_delivered = len(delivered)
on_time_orders = (delivered["delivery_status"] == "On Time").sum()
late_orders = (delivered["delivery_status"] == "Late").sum()

overall_summary = pd.DataFrame([{
    "total_delivered_orders": total_delivered,
    "on_time_orders": on_time_orders,
    "late_orders": late_orders,
    "on_time_rate_pct": round(on_time_orders / total_delivered * 100, 2),
    "late_delivery_rate_pct": round(late_orders / total_delivered * 100, 2),
    "average_delivery_days": round(delivered["delivery_days"].mean(), 2),
    "median_delivery_days": round(delivered["delivery_days"].median(), 2)
}])

# Add customer state to each order
delivery_by_state = delivered.merge(
    customers[["customer_id", "customer_state"]],
    on="customer_id",
    how="left"
)

# State-level delivery performance
state_summary = (
    delivery_by_state
    .groupby("customer_state")
    .agg(
        total_delivered_orders=("order_id", "nunique"),
        late_orders=("delivery_status", lambda x: (x == "Late").sum()),
        on_time_orders=("delivery_status", lambda x: (x == "On Time").sum()),
        average_delivery_days=("delivery_days", "mean")
    )
    .reset_index()
)

state_summary["late_delivery_rate_pct"] = (
    state_summary["late_orders"] /
    state_summary["total_delivered_orders"] * 100
).round(2)

state_summary["average_delivery_days"] = (
    state_summary["average_delivery_days"].round(2)
)

# Sort by late-delivery rate
state_summary = state_summary.sort_values(
    "late_delivery_rate_pct", ascending=False
)

# Save outputs
overall_summary.to_csv(
    "data/delivery_performance_overall.csv", index=False
)

state_summary.to_csv(
    "data/delivery_performance_by_state.csv", index=False
)

print("OVERALL DELIVERY PERFORMANCE")
print(overall_summary.to_string(index=False))

print("\nSTATE-LEVEL DELIVERY PERFORMANCE")
print(state_summary.to_string(index=False))

print("\nFiles saved successfully!")

delivery = orders[
    orders["delivery_status"].isin(["On Time", "Late"])
].copy()

delivery = orders[
    orders["delivery_status"].isin(["On Time", "Late"])
].copy()