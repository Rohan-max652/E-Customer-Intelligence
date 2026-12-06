
import pandas as pd
import matplotlib.pyplot as plt

# Load cleaned datasets
orders = pd.read_csv("data/cleaned_orders.csv")
customers = pd.read_csv("data/cleaned_customers.csv")

# Keep delivered orders with valid delivery metrics
delivery = orders[
    (orders["order_status"] == "delivered") &
    (orders["delivery_days"].notna())
].copy()

delivery["order_purchase_timestamp"] = pd.to_datetime(
    delivery["order_purchase_timestamp"],
    errors="coerce"
)

# --------------------------------
# OVERALL DELIVERY PERFORMANCE
# --------------------------------

total_orders = len(delivery)

on_time = (delivery["delivery_status"] == "On Time").sum()
late = (delivery["delivery_status"] == "Late").sum()

print("\nOVERALL DELIVERY PERFORMANCE")
print("--------------------------------")
print(f"Delivered orders analyzed: {total_orders:,}")
print(f"On-time deliveries: {on_time:,}")
print(f"Late deliveries: {late:,}")
print(f"On-time rate: {on_time / total_orders * 100:.2f}%")
print(f"Late-delivery rate: {late / total_orders * 100:.2f}%")
print(f"Average delivery time: {delivery['delivery_days'].mean():.2f} days")
print(f"Median delivery time: {delivery['delivery_days'].median():.2f} days")
print(f"Average delay: {delivery['estimated_delay_days'].mean():.2f} days")

# --------------------------------
# MONTHLY DELIVERY PERFORMANCE
# --------------------------------

delivery["purchase_month"] = (
    delivery["order_purchase_timestamp"].dt.to_period("M").astype(str)
)

monthly = (
    delivery.groupby("purchase_month")
    .agg(
        delivered_orders=("order_id", "nunique"),
        average_delivery_days=("delivery_days", "mean"),
        late_orders=("delivery_status", lambda x: (x == "Late").sum())
    )
    .reset_index()
)

monthly["late_rate_percent"] = (
    monthly["late_orders"] / monthly["delivered_orders"] * 100
)

monthly.to_csv(
    "data/monthly_delivery_performance.csv",
    index=False
)

print("\nMONTHLY DELIVERY PERFORMANCE")
print(monthly.round(2).to_string(index=False))

# --------------------------------
# DELIVERY PERFORMANCE BY STATE
# --------------------------------

delivery = delivery.merge(
    customers[["customer_id", "customer_state"]],
    on="customer_id",
    how="left"
)

state_delivery = (
    delivery.groupby("customer_state")
    .agg(
        delivered_orders=("order_id", "nunique"),
        average_delivery_days=("delivery_days", "mean"),
        late_orders=("delivery_status", lambda x: (x == "Late").sum())
    )
    .reset_index()
)

state_delivery["late_rate_percent"] = (
    state_delivery["late_orders"] /
    state_delivery["delivered_orders"] * 100
)

# Exclude states with fewer than 30 delivered orders
state_delivery = state_delivery[
    state_delivery["delivered_orders"] >= 30
]

state_delivery = state_delivery.sort_values(
    "late_rate_percent",
    ascending=False
)

state_delivery.to_csv(
    "data/state_delivery_performance.csv",
    index=False
)

print("\nTOP 10 STATES BY LATE-DELIVERY RATE")
print(state_delivery.head(10).round(2).to_string(index=False))

# --------------------------------
# CHART 1: ON-TIME VS LATE
# --------------------------------

plt.figure(figsize=(8, 6))

plt.bar(
    ["On Time", "Late"],
    [on_time, late]
)

plt.title("On-Time vs Late Deliveries")
plt.xlabel("Delivery Status")
plt.ylabel("Number of Orders")
plt.tight_layout()
plt.savefig("data/on_time_vs_late_deliveries.png", dpi=300)
plt.show()

# --------------------------------
# CHART 2: MONTHLY DELIVERY TIME
# --------------------------------

plt.figure(figsize=(14, 6))

plt.plot(
    monthly["purchase_month"],
    monthly["average_delivery_days"],
    marker="o"
)

plt.title("Monthly Average Delivery Time")
plt.xlabel("Purchase Month")
plt.ylabel("Average Delivery Days")
plt.xticks(rotation=60)
plt.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig("data/monthly_average_delivery_time.png", dpi=300)
plt.show()

# --------------------------------
# CHART 3: STATES WITH HIGHEST LATE RATE
# --------------------------------

top_states = state_delivery.head(10).sort_values(
    "late_rate_percent"
)

plt.figure(figsize=(12, 7))

plt.barh(
    top_states["customer_state"],
    top_states["late_rate_percent"]
)

plt.title("Top 10 States by Late-Delivery Rate")
plt.xlabel("Late-Delivery Rate (%)")
plt.ylabel("Customer State")
plt.tight_layout()
plt.savefig("data/top_states_late_delivery_rate.png", dpi=300)
plt.show()

print("\nDelivery performance analysis completed!")
print("Two CSV reports and three charts saved in data/")
