import pandas as pd
import matplotlib.pyplot as plt

# Load revenue analysis
df = pd.read_csv("data/customer_revenue_by_segment.csv")

# Sort by revenue
df = df.sort_values("Total_Revenue", ascending=False)

# Create chart
plt.figure(figsize=(10, 6))

bars = plt.bar(
    df["Customer_Segment"],
    df["Total_Revenue"]
)

plt.title("Revenue Contribution by Customer Segment")
plt.xlabel("Customer Segment")
plt.ylabel("Total Revenue")

plt.xticks(rotation=25, ha="right")

# Add percentage labels
for bar, percentage in zip(bars, df["Revenue_Percentage"]):
    plt.text(
        bar.get_x() + bar.get_width() / 2,
        bar.get_height() + 50000,
        f"{percentage:.1f}%",
        ha="center"
    )

plt.tight_layout()
plt.savefig("data/customer_revenue_by_segment.png", dpi=300)
plt.show()

print("Revenue visualization saved successfully!")