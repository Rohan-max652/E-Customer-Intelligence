
import pandas as pd

# Load RFM data
rfm = pd.read_csv("data/customer_rfm.csv")

# Recency: lower days = better score
rfm["R_Score"] = pd.qcut(
    rfm["Recency"].rank(method="first"),
    5,
    labels=[5, 4, 3, 2, 1]
).astype(int)

# Frequency: score based on actual number of orders
# No artificial ranking of customers with identical frequency
def frequency_score(frequency):
    if frequency == 1:
        return 1
    elif frequency == 2:
        return 2
    elif frequency == 3:
        return 3
    elif frequency <= 5:
        return 4
    else:
        return 5

rfm["F_Score"] = rfm["Frequency"].apply(frequency_score)

# Monetary: higher spending = better score
rfm["M_Score"] = pd.qcut(
    rfm["Monetary"].rank(method="first"),
    5,
    labels=[1, 2, 3, 4, 5]
).astype(int)

# Combined score
rfm["RFM_Score"] = (
    rfm["R_Score"] +
    rfm["F_Score"] +
    rfm["M_Score"]
)

# Assign segments
def segment_customer(row):
    if (
        row["Frequency"] >= 2
        and row["R_Score"] >= 4
        and row["F_Score"] >= 4
        and row["M_Score"] >= 4
    ):
        return "Champions"

    elif row["Frequency"] >= 2 and row["R_Score"] >= 3:
        return "Loyal Customers"

    elif row["Frequency"] == 1 and row["R_Score"] >= 4:
        return "Potential Loyalists"

    elif row["Frequency"] >= 2 and row["R_Score"] <= 2:
        return "At Risk"

    else:
        return "Others"

rfm["Customer_Segment"] = rfm.apply(
    segment_customer, axis=1
)

# Segment summary
summary = rfm.groupby("Customer_Segment").agg(
    Customers=("customer_unique_id", "count"),
    Average_Recency=("Recency", "mean"),
    Average_Frequency=("Frequency", "mean"),
    Average_Monetary=("Monetary", "mean")
).round(2)

summary["Customer_Percentage"] = (
    summary["Customers"] / len(rfm) * 100
).round(2)

print("\nCUSTOMER SEGMENT SUMMARY")
print(summary)

# Save outputs
rfm.to_csv("data/customer_rfm_segments.csv", index=False)
summary.to_csv("data/customer_segment_summary.csv")

print("\nCorrected segmentation completed successfully!")
