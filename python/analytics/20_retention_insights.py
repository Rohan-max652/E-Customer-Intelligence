import pandas as pd
import matplotlib.pyplot as plt

# Load cohort retention data
retention = pd.read_csv(
    "data/customer_cohort_retention.csv",
    index_col=0
)

retention.columns = retention.columns.astype(int)

# Calculate average retention for each month
monthly_average = retention.mean(axis=0)

print("\nAVERAGE CUSTOMER RETENTION BY MONTH")
print("-----------------------------------")

for month, value in monthly_average.items():
    print(f"Month {month}: {value:.2f}%")

# Identify cohorts with the best month-2 retention
if 2 in retention.columns:
    month_2 = retention[2].dropna().sort_values(ascending=False)

    print("\nTOP 5 COHORTS - MONTH 2 RETENTION")
    print("--------------------------------")

    print(month_2.head(5).to_string())

# Create summary table
summary = pd.DataFrame({
    "month_since_first_purchase": monthly_average.index,
    "average_retention_percent": monthly_average.values,
    "cohorts_available": retention.notna().sum().values
})

# Save summary
summary.to_csv(
    "data/customer_retention_insights.csv",
    index=False
)

# Create retention trend chart
# Create clearer retention trend chart
retention_trend = monthly_average.loc[
    (monthly_average.index >= 2) &
    (monthly_average.index <= 12)
]

plt.figure(figsize=(12, 6))

plt.plot(
    retention_trend.index,
    retention_trend.values,
    marker="o"
)

plt.title("Average Customer Retention: Months 2–12")
plt.xlabel("Months Since First Purchase")
plt.ylabel("Average Retention (%)")
plt.xticks(range(2, 13))
plt.grid(True, alpha=0.3)

plt.tight_layout()

plt.savefig(
    "data/customer_retention_trend.png",
    dpi=300,
    bbox_inches="tight"
)

plt.show()