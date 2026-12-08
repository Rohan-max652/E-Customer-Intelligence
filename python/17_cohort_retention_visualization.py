
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# Load cohort retention data
retention = pd.read_csv(
    "data/customer_cohort_retention.csv",
    index_col=0
)

# Convert cohort index to numeric columns
retention.columns = retention.columns.astype(int)

# Create heatmap
plt.figure(figsize=(16, 9))

sns.heatmap(
    retention,
    annot=True,
    fmt=".1f",
    cmap="YlGnBu",
    linewidths=0.5,
    vmin=0,
    vmax=100,
    cbar_kws={"label": "Customer Retention (%)"}
)

plt.title(
    "Customer Cohort Retention Analysis",
    fontsize=16,
    fontweight="bold"
)
plt.xlabel("Months Since First Purchase")
plt.ylabel("Customer Acquisition Cohort")

plt.tight_layout()

# Save chart
plt.savefig(
    "data/customer_cohort_retention_heatmap.png",
    dpi=300,
    bbox_inches="tight"
)

plt.show()

print("Cohort retention heatmap saved successfully!")
