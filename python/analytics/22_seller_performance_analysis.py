import pandas as pd
import matplotlib.pyplot as plt

# Load cleaned datasets
items = pd.read_csv("data/cleaned_order_items.csv")
orders = pd.read_csv("data/cleaned_orders.csv")
sellers = pd.read_csv("data/cleaned_sellers.csv")

# Keep delivered orders and required delivery fields
delivered_orders = orders[
    orders["order_status"] == "delivered"
][
    ["order_id", "order_delivered_customer_date",
     "order_purchase_timestamp", "delivery_days"]
].copy()

# Merge order items with delivered orders
seller_data = items.merge(
    delivered_orders,
    on="order_id",
    how="inner"
)

# Add seller location
seller_data = seller_data.merge(
    sellers[["seller_id", "seller_city", "seller_state"]],
    on="seller_id",
    how="left"
)

# Calculate seller performance
seller_performance = (
    seller_data.groupby("seller_id")
    .agg(
        total_sales=("price", "sum"),
        total_orders=("order_id", "nunique"),
        total_items_sold=("order_item_id", "count"),
        average_item_price=("price", "mean"),
        average_delivery_days=("delivery_days", "mean"),
        seller_city=("seller_city", "first"),
        seller_state=("seller_state", "first")
    )
    .reset_index()
)

# Calculate each seller's share of total item sales
total_sales = seller_performance["total_sales"].sum()

seller_performance["sales_contribution_percent"] = (
    seller_performance["total_sales"] / total_sales * 100
)

# Rank sellers by sales
seller_performance = seller_performance.sort_values(
    "total_sales",
    ascending=False
)

# Save seller performance results
seller_performance.to_csv(
    "data/seller_performance.csv",
    index=False
)

# Display top 15 sellers
print("\nTOP 15 SELLERS BY ITEM SALES")
print("----------------------------")

print(
    seller_performance[
        [
            "seller_id",
            "seller_city",
            "seller_state",
            "total_sales",
            "total_orders",
            "total_items_sold",
            "average_delivery_days"
        ]
    ].head(15).to_string(index=False)
)

# Visualize top 10 sellers
top_sellers = seller_performance.head(10).sort_values(
    "total_sales"
)

plt.figure(figsize=(12, 7))

plt.barh(
    top_sellers["seller_id"].astype(str),
    top_sellers["total_sales"]
)

plt.title("Top 10 Sellers by Item Sales")
plt.xlabel("Total Item Sales")
plt.ylabel("Seller ID")

plt.tight_layout()

plt.savefig(
    "data/top_10_sellers.png",
    dpi=300,
    bbox_inches="tight"
)

plt.show()

print("\nSeller performance analysis completed!")
print("Saved: data/seller_performance.csv")
print("Saved: data/top_10_sellers.png")