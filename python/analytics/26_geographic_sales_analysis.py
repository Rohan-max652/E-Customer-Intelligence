import pandas as pd
import matplotlib.pyplot as plt

# Load cleaned datasets
orders = pd.read_csv("data/cleaned_orders.csv")
customers = pd.read_csv("data/cleaned_customers.csv")
payments = pd.read_csv("data/cleaned_payments.csv")

# Keep delivered orders
delivered_orders = orders[
    orders["order_status"] == "delivered"
][["order_id", "customer_id"]].copy()

# Calculate total payment value per order
order_payments = (
    payments.groupby("order_id")
    .agg(order_payment_value=("payment_value", "sum"))
    .reset_index()
)

# Attach payment values to delivered orders
sales_data = delivered_orders.merge(
    order_payments,
    on="order_id",
    how="left"
)

# Attach customer location
sales_data = sales_data.merge(
    customers[
        ["customer_id", "customer_unique_id",
         "customer_city", "customer_state"]
    ],
    on="customer_id",
    how="left"
)

sales_data["order_payment_value"] = (
    sales_data["order_payment_value"].fillna(0)
)

# --------------------------------
# STATE-LEVEL ANALYSIS
# --------------------------------

state_analysis = (
    sales_data.groupby("customer_state")
    .agg(
        total_orders=("order_id", "nunique"),
        unique_customers=("customer_unique_id", "nunique"),
        total_payment_value=("order_payment_value", "sum"),
        average_order_value=("order_payment_value", "mean")
    )
    .reset_index()
)

total_payment = state_analysis["total_payment_value"].sum()

state_analysis["sales_contribution_percent"] = (
    state_analysis["total_payment_value"] /
    total_payment * 100
)

state_analysis = state_analysis.sort_values(
    "total_payment_value",
    ascending=False
)

print("\nTOP 15 BRAZILIAN STATES BY PAYMENT VALUE")
print("----------------------------------------")
print(state_analysis.head(15).round(2).to_string(index=False))

state_analysis.to_csv(
    "data/state_sales_analysis.csv",
    index=False
)

# --------------------------------
# CITY-LEVEL ANALYSIS
# --------------------------------

city_analysis = (
    sales_data.groupby(["customer_state", "customer_city"])
    .agg(
        total_orders=("order_id", "nunique"),
        unique_customers=("customer_unique_id", "nunique"),
        total_payment_value=("order_payment_value", "sum"),
        average_order_value=("order_payment_value", "mean")
    )
    .reset_index()
)

city_analysis = city_analysis.sort_values(
    "total_payment_value",
    ascending=False
)

print("\nTOP 15 BRAZILIAN CITIES BY PAYMENT VALUE")
print("----------------------------------------")
print(city_analysis.head(15).round(2).to_string(index=False))

city_analysis.to_csv(
    "data/city_sales_analysis.csv",
    index=False
)

# --------------------------------
# VISUALIZATION 1: TOP 10 STATES
# --------------------------------

top_states = state_analysis.head(10).sort_values(
    "total_payment_value"
)

plt.figure(figsize=(12, 7))

plt.barh(
    top_states["customer_state"],
    top_states["total_payment_value"]
)

plt.title("Top 10 Brazilian States by Payment Value")
plt.xlabel("Total Payment Value")
plt.ylabel("State")

plt.tight_layout()
plt.savefig("data/top_10_states_sales.png", dpi=300)
plt.show()

# --------------------------------
# VISUALIZATION 2: TOP 10 CITIES
# --------------------------------

top_cities = city_analysis.head(10).sort_values(
    "total_payment_value"
)

plt.figure(figsize=(12, 7))

plt.barh(
    top_cities["customer_city"] + " (" +
    top_cities["customer_state"] + ")",
    top_cities["total_payment_value"]
)

plt.title("Top 10 Brazilian Cities by Payment Value")
plt.xlabel("Total Payment Value")
plt.ylabel("City and State")

plt.tight_layout()
plt.savefig("data/top_10_cities_sales.png", dpi=300)
plt.show()

# --------------------------------
# VISUALIZATION 3: CUSTOMER COUNT
# --------------------------------

customer_distribution = (
    sales_data.groupby("customer_state")["customer_unique_id"]
    .nunique()
    .sort_values(ascending=False)
    .head(10)
    .sort_values()
)

plt.figure(figsize=(12, 7))

plt.barh(
    customer_distribution.index,
    customer_distribution.values
)

plt.title("Top 10 States by Unique Customer Count")
plt.xlabel("Number of Unique Customers")
plt.ylabel("State")

plt.tight_layout()
plt.savefig("data/top_10_states_customers.png", dpi=300)
plt.show()

print("\nGeographic sales analysis completed!")
print("Saved two CSV reports and three charts in data/")