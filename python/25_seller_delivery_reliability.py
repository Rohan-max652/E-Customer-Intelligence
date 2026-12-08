import pandas as pd
import matplotlib.pyplot as plt

# Load cleaned datasets
items = pd.read_csv("data/cleaned_order_items.csv")
orders = pd.read_csv("data/cleaned_orders.csv")
sellers = pd.read_csv("data/cleaned_sellers.csv")

# Keep delivered orders only
delivered_orders = orders[
    orders["order_status"] == "delivered"
][["order_id", "delivery_status", "delivery_days"]].copy()

# Attach delivery information to order items
seller_orders = items.merge(
    delivered_orders,
    on="order_id",
    how="inner"
)

# Keep one record per seller per order
seller_orders = seller_orders.drop_duplicates(
    subset=["seller_id", "order_id"]
)

# Create late-delivery flag
seller_orders["is_late"] = (
    seller_orders["delivery_status"].str.lower() == "late"
).astype(int)

# Calculate seller delivery performance
reliability = (
    seller_orders.groupby("seller_id")
    .agg(
        delivered_orders=("order_id", "nunique"),
        late_orders=("is_late", "sum"),
        average_delivery_days=("delivery_days", "mean")
    )
    .reset_index()
)

# Calculate late-delivery percentage
reliability["late_delivery_rate_percent"] = (
    reliability["late_orders"] /
    reliability["delivered_orders"] * 100
)

# Add seller location
reliability = reliability.merge(
    sellers[["seller_id", "seller_city", "seller_state"]],
    on="seller_id",
    how="left"
)

# Flag sellers with at least 10 delivered orders
reliability["has_minimum_sample"] = (
    reliability["delivered_orders"] >= 10
)

# Save all seller results
reliability = reliability.sort_values(
    "late_delivery_rate_percent",
    ascending=False
)

reliability.to_csv(
    "data/seller_delivery_reliability.csv",
    index=False
)

# Show worst-performing sellers with at least 10 orders
qualified = reliability[
    reliability["has_minimum_sample"]
]

print("\nTOP 15 SELLERS BY LATE-DELIVERY RATE")
print("------------------------------------")

print(
    qualified[
        [
            "seller_id",
            "seller_city",
            "seller_state",
            "delivered_orders",
            "late_orders",
            "late_delivery_rate_percent",
            "average_delivery_days"
        ]
    ].head(15).to_string(index=False)
)

# Visualize 10 sellers with highest late-delivery rates
top_late = qualified.head(10).sort_values(
    "late_delivery_rate_percent"
)

plt.figure(figsize=(12, 7))

plt.barh(
    top_late["seller_id"].astype(str),
    top_late["late_delivery_rate_percent"]
)

plt.title("10 Sellers with Highest Late-Delivery Rates")
plt.xlabel("Late-Delivery Rate (%)")
plt.ylabel("Seller ID")

plt.tight_layout()

plt.savefig(
    "data/top_10_sellers_late_delivery.png",
    dpi=300,
    bbox_inches="tight"
)

plt.show()

print("\nSeller delivery reliability analysis completed!")
print("Saved: data/seller_delivery_reliability.csv")
print("Saved: data/top_10_sellers_late_delivery.png")