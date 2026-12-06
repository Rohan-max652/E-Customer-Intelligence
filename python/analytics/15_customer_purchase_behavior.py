import pandas as pd

# Load customer RFM data
rfm = pd.read_csv("data/customer_rfm_segments.csv")

# 1. Purchase frequency analysis
print("\nPURCHASE FREQUENCY ANALYSIS")
print("---------------------------")

print("Total customers:", len(rfm))
print("One-time buyers:", (rfm["Frequency"] == 1).sum())
print("Repeat buyers:", (rfm["Frequency"] > 1).sum())
print("Maximum orders by one customer:", rfm["Frequency"].max())

# 2. Customer spending analysis
print("\nCUSTOMER SPENDING ANALYSIS")
print("--------------------------")

print("Average spending:", round(rfm["Monetary"].mean(), 2))
print("Median spending:", round(rfm["Monetary"].median(), 2))
print("Highest customer spending:", round(rfm["Monetary"].max(), 2))

# 3. Purchase frequency distribution
print("\nORDERS PER CUSTOMER")
print("-------------------")

print(rfm["Frequency"].value_counts().sort_index())

# 4. Customer segment purchase behavior
print("\nPURCHASE BEHAVIOR BY SEGMENT")
print("----------------------------")

segment_analysis = rfm.groupby("Customer_Segment").agg(
    Customers=("customer_unique_id", "count"),
    Average_Orders=("Frequency", "mean"),
    Average_Spending=("Monetary", "mean"),
    Total_Spending=("Monetary", "sum")
).round(2)

print(segment_analysis.to_string())

# Save results
segment_analysis.to_csv("data/customer_purchase_behavior.csv")

print("\nPurchase behavior analysis saved successfully!")