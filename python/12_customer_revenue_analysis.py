import pandas as pd

# Load segmented customer data
df = pd.read_csv("data/customer_rfm_segments.csv")

# Overall revenue analysis
total_revenue = df["Monetary"].sum()

repeat_customers = df[df["Frequency"] > 1]
one_time_customers = df[df["Frequency"] == 1]

repeat_revenue = repeat_customers["Monetary"].sum()
one_time_revenue = one_time_customers["Monetary"].sum()

print("\nOVERALL REVENUE ANALYSIS")
print("------------------------")
print("Total revenue:", round(total_revenue, 2))
print("Repeat customer revenue:", round(repeat_revenue, 2))
print("One-time customer revenue:", round(one_time_revenue, 2))
print(
    "Repeat customer revenue percentage:",
    round(repeat_revenue / total_revenue * 100, 2), "%"
)

# Revenue by customer segment
summary = df.groupby("Customer_Segment").agg(
    Customers=("customer_unique_id", "count"),
    Total_Revenue=("Monetary", "sum"),
    Average_Revenue=("Monetary", "mean"),
    Repeat_Customers=("Frequency", lambda x: (x > 1).sum())
).reset_index()

summary["Revenue_Percentage"] = (
    summary["Total_Revenue"] / total_revenue * 100
).round(2)

summary = summary.sort_values("Total_Revenue", ascending=False)

print("\nREVENUE BY CUSTOMER SEGMENT")
print(summary.round(2).to_string(index=False))

# Save results
summary.to_csv("data/customer_revenue_by_segment.csv", index=False)

print("\nRevenue analysis saved successfully!")