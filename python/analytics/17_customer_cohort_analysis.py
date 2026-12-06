
import pandas as pd

# Load cleaned datasets
orders = pd.read_csv("data/cleaned_orders.csv")
customers = pd.read_csv("data/cleaned_customers.csv")

# Keep delivered orders only
orders = orders[
    orders["order_status"] == "delivered"
].copy()

# Convert order date
orders["order_purchase_timestamp"] = pd.to_datetime(
    orders["order_purchase_timestamp"]
)

# Connect orders to unique customer identities
df = orders.merge(
    customers[["customer_id", "customer_unique_id"]],
    on="customer_id",
    how="left"
)

# Remove rows without customer identity
df = df.dropna(subset=["customer_unique_id"])

# Find each customer's first purchase month
df["Cohort_Month"] = (
    df.groupby("customer_unique_id")["order_purchase_timestamp"]
    .transform("min")
    .dt.to_period("M")
)

# Find each order's purchase month
df["Purchase_Month"] = (
    df["order_purchase_timestamp"].dt.to_period("M")
)

# Calculate months since first purchase
df["Cohort_Index"] = (
    (df["Purchase_Month"].dt.year - df["Cohort_Month"].dt.year) * 12
    + df["Purchase_Month"].dt.month
    - df["Cohort_Month"].dt.month
    + 1
)

# Count unique customers by cohort and month
cohort_data = df.groupby(
    ["Cohort_Month", "Cohort_Index"]
)["customer_unique_id"].nunique().reset_index()

# Create cohort table
cohort_counts = cohort_data.pivot(
    index="Cohort_Month",
    columns="Cohort_Index",
    values="customer_unique_id"
)

# Calculate retention percentages
cohort_sizes = cohort_counts[1]

retention = cohort_counts.divide(
    cohort_sizes, axis=0
) * 100

# Save results
cohort_counts.to_csv("data/customer_cohort_counts.csv")
retention.to_csv("data/customer_cohort_retention.csv")

# Display results
print("\nCUSTOMER COHORT COUNTS")
print(cohort_counts)

print("\nCUSTOMER COHORT RETENTION (%)")
print(retention.round(2))

print("\nCohort analysis completed successfully!")
