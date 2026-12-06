
import pandas as pd
import matplotlib.pyplot as plt

# Load cleaned datasets
items = pd.read_csv("data/cleaned_order_items.csv")
products = pd.read_csv("data/cleaned_products_enriched.csv")
orders = pd.read_csv("data/cleaned_orders.csv")

# Keep delivered orders only
delivered_orders = orders.loc[
    orders["order_status"] == "delivered",
    ["order_id"]
].drop_duplicates()

# Keep items belonging to delivered orders
sales = items.merge(
    delivered_orders,
    on="order_id",
    how="inner"
)

# Attach product categories
sales = sales.merge(
    products[["product_id", "product_category_name_english"]],
    on="product_id",
    how="left"
)

sales["product_category_name_english"] = (
    sales["product_category_name_english"].fillna("unknown")
)

# --------------------------------
# CATEGORY PERFORMANCE
# --------------------------------

category_analysis = (
    sales.groupby("product_category_name_english")
    .agg(
        units_sold=("order_item_id", "count"),
        unique_products=("product_id", "nunique"),
        total_item_sales=("price", "sum"),
        total_freight=("freight_value", "sum"),
        average_item_price=("price", "mean")
    )
    .reset_index()
)

category_analysis = category_analysis.sort_values(
    "total_item_sales",
    ascending=False
)

category_analysis.to_csv(
    "data/product_category_performance.csv",
    index=False
)

print("\nTOP 15 PRODUCT CATEGORIES BY ITEM SALES")
print(category_analysis.head(15).round(2).to_string(index=False))

# --------------------------------
# PRODUCT PERFORMANCE
# --------------------------------

product_analysis = (
    sales.groupby("product_id")
    .agg(
        units_sold=("order_item_id", "count"),
        total_item_sales=("price", "sum"),
        average_item_price=("price", "mean")
    )
    .reset_index()
    .sort_values("total_item_sales", ascending=False)
)

product_analysis.to_csv(
    "data/product_performance.csv",
    index=False
)

print("\nTOP 15 PRODUCTS BY ITEM SALES")
print(product_analysis.head(15).round(2).to_string(index=False))

# --------------------------------
# CHART 1: TOP 10 CATEGORIES
# --------------------------------

top_categories = category_analysis.head(10).sort_values(
    "total_item_sales"
)

plt.figure(figsize=(12, 7))
plt.barh(
    top_categories["product_category_name_english"],
    top_categories["total_item_sales"]
)
plt.title("Top 10 Product Categories by Item Sales")
plt.xlabel("Item Sales Value")
plt.ylabel("Product Category")
plt.tight_layout()
plt.savefig("data/top_10_product_categories_sales.png", dpi=300)
plt.show()

# --------------------------------
# CHART 2: TOP 10 PRODUCTS
# --------------------------------

top_products = product_analysis.head(10).sort_values(
    "total_item_sales"
)

plt.figure(figsize=(12, 7))
plt.barh(
    top_products["product_id"],
    top_products["total_item_sales"]
)
plt.title("Top 10 Products by Item Sales")
plt.xlabel("Item Sales Value")
plt.ylabel("Product ID")
plt.tight_layout()
plt.savefig("data/top_10_products_sales.png", dpi=300)
plt.show()

# --------------------------------
# CHART 3: TOP 10 CATEGORIES BY UNITS
# --------------------------------

top_units = category_analysis.sort_values(
    "units_sold",
    ascending=False
).head(10).sort_values("units_sold")

plt.figure(figsize=(12, 7))
plt.barh(
    top_units["product_category_name_english"],
    top_units["units_sold"]
)
plt.title("Top 10 Product Categories by Units Sold")
plt.xlabel("Units Sold")
plt.ylabel("Product Category")
plt.tight_layout()
plt.savefig("data/top_10_categories_units_sold.png", dpi=300)
plt.show()

print("\nProduct performance analysis completed!")
print("Two CSV reports and three charts saved in data/")
