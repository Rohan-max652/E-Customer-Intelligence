import pandas as pd
import matplotlib.pyplot as plt

# Load cleaned datasets
items = pd.read_csv("data/cleaned_order_items.csv")
products = pd.read_csv("data/cleaned_products_enriched.csv")
orders = pd.read_csv("data/cleaned_orders.csv")

# Keep delivered orders only
delivered_orders = orders[
    orders["order_status"] == "delivered"
][["order_id"]]

# Keep order items belonging to delivered orders
items = items.merge(
    delivered_orders,
    on="order_id",
    how="inner"
)

# Attach product categories
items = items.merge(
    products[["product_id", "product_category_name_english"]],
    on="product_id",
    how="left"
)

# Replace missing category labels
items["product_category_name_english"] = (
    items["product_category_name_english"].fillna("unknown")
)

# Calculate category performance
category_performance = (
    items.groupby("product_category_name_english")
    .agg(
        total_sales=("price", "sum"),
        total_orders=("order_id", "nunique"),
        total_items_sold=("order_item_id", "count"),
        average_item_price=("price", "mean"),
        total_freight=("freight_value", "sum")
    )
    .reset_index()
)

# Rank categories by sales
category_performance = category_performance.sort_values(
    "total_sales",
    ascending=False
)

# Calculate sales contribution
total_sales = category_performance["total_sales"].sum()

category_performance["sales_contribution_percent"] = (
    category_performance["total_sales"] / total_sales * 100
)

# Save results
category_performance.to_csv(
    "data/category_performance.csv",
    index=False
)

# Display top 15 categories
print("\nTOP 15 PRODUCT CATEGORIES BY SALES")
print("----------------------------------")

print(
    category_performance[
        [
            "product_category_name_english",
            "total_sales",
            "total_orders",
            "total_items_sold",
            "average_item_price",
            "sales_contribution_percent"
        ]
    ].head(15).to_string(index=False)
)

# Visualize top 10 categories
top_categories = category_performance.head(10).sort_values(
    "total_sales"
)

plt.figure(figsize=(12, 7))

plt.barh(
    top_categories["product_category_name_english"],
    top_categories["total_sales"]
)

plt.title("Top 10 Product Categories by Sales")
plt.xlabel("Total Item Sales")
plt.ylabel("Product Category")

plt.tight_layout()

plt.savefig(
    "data/top_10_product_categories.png",
    dpi=300,
    bbox_inches="tight"
)

plt.show()

print("\nCategory performance analysis completed!")
print("Saved: data/category_performance.csv")
print("Saved: data/top_10_product_categories.png")