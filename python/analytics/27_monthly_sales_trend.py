import pandas as pd
import matplotlib.pyplot as plt

# Load cleaned datasets
orders = pd.read_csv("data/cleaned_orders.csv")
payments = pd.read_csv("data/cleaned_payments.csv")

# Convert purchase timestamp to datetime
orders["order_purchase_timestamp"] = pd.to_datetime(
    orders["order_purchase_timestamp"],
    errors="coerce"
)

# Keep delivered orders only
delivered_orders = orders[
    orders["order_status"] == "delivered"
].copy()

# Calculate total payment value per order
order_payments = (
    payments.groupby("order_id")
    .agg(total_payment_value=("payment_value", "sum"))
    .reset_index()
)

# Merge payment values with delivered orders
sales_data = delivered_orders.merge(
    order_payments,
    on="order_id",
    how="left"
)

sales_data["total_payment_value"] = (
    sales_data["total_payment_value"].fillna(0)
)

# Extract purchase month
sales_data["purchase_month"] = (
    sales_data["order_purchase_timestamp"].dt.to_period("M")
)

# --------------------------------
# MONTHLY SALES ANALYSIS
# --------------------------------

monthly_sales = (
    sales_data.groupby("purchase_month")
    .agg(
        total_orders=("order_id", "nunique"),
        total_customers=("customer_id", "nunique"),
        total_payment_value=("total_payment_value", "sum"),
        average_order_value=("total_payment_value", "mean")
    )
    .reset_index()
)

monthly_sales["purchase_month"] = (
    monthly_sales["purchase_month"].astype(str)
)

monthly_sales = monthly_sales.sort_values("purchase_month")

# Calculate month-over-month payment growth
monthly_sales["sales_growth_percent"] = (
    monthly_sales["total_payment_value"].pct_change() * 100
)

# Save monthly report
monthly_sales.to_csv(
    "data/monthly_sales_analysis.csv",
    index=False
)

# --------------------------------
# NUMERICAL RESULTS
# --------------------------------

print("\nMONTHLY SALES PERFORMANCE")
print("--------------------------------")

print(
    monthly_sales.round(2).to_string(index=False)
)

# Strongest and weakest months
best_month = monthly_sales.loc[
    monthly_sales["total_payment_value"].idxmax()
]

worst_month = monthly_sales.loc[
    monthly_sales["total_payment_value"].idxmin()
]

print("\nBEST SALES MONTH")
print("----------------")
print(f"Month: {best_month['purchase_month']}")
print(f"Payment value: {best_month['total_payment_value']:,.2f}")
print(f"Orders: {best_month['total_orders']:,}")

print("\nLOWEST SALES MONTH")
print("------------------")
print(f"Month: {worst_month['purchase_month']}")
print(f"Payment value: {worst_month['total_payment_value']:,.2f}")
print(f"Orders: {worst_month['total_orders']:,}")

print("\nOVERALL PERFORMANCE")
print("-------------------")
print(f"Total payment value: {monthly_sales['total_payment_value'].sum():,.2f}")
print(f"Total delivered orders: {monthly_sales['total_orders'].sum():,}")
print(f"Average monthly payment value: {monthly_sales['total_payment_value'].mean():,.2f}")

# --------------------------------
# VISUALIZATION 1: MONTHLY SALES
# --------------------------------

plt.figure(figsize=(14, 6))

plt.plot(
    monthly_sales["purchase_month"],
    monthly_sales["total_payment_value"],
    marker="o"
)

plt.title("Monthly E-commerce Payment Value Trend")
plt.xlabel("Month")
plt.ylabel("Total Payment Value")
plt.xticks(rotation=60)
plt.grid(True, alpha=0.3)

plt.tight_layout()

plt.savefig(
    "data/monthly_sales_trend.png",
    dpi=300,
    bbox_inches="tight"
)

plt.show()

# --------------------------------
# VISUALIZATION 2: MONTHLY ORDERS
# --------------------------------

plt.figure(figsize=(14, 6))

plt.bar(
    monthly_sales["purchase_month"],
    monthly_sales["total_orders"]
)

plt.title("Monthly Delivered Order Volume")
plt.xlabel("Month")
plt.ylabel("Number of Delivered Orders")
plt.xticks(rotation=60)

plt.tight_layout()

plt.savefig(
    "data/monthly_order_volume.png",
    dpi=300,
    bbox_inches="tight"
)

plt.show()

# --------------------------------
# VISUALIZATION 3: AVERAGE ORDER VALUE
# --------------------------------

plt.figure(figsize=(14, 6))

plt.plot(
    monthly_sales["purchase_month"],
    monthly_sales["average_order_value"],
    marker="o"
)

plt.title("Monthly Average Order Value")
plt.xlabel("Month")
plt.ylabel("Average Payment Value per Order")
plt.xticks(rotation=60)
plt.grid(True, alpha=0.3)

plt.tight_layout()

plt.savefig(
    "data/monthly_average_order_value.png",
    dpi=300,
    bbox_inches="tight"
)

plt.show()

print("\nMonthly sales analysis completed!")
print("One CSV report and three charts saved in data/")