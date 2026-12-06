import pandas as pd
import matplotlib.pyplot as plt

# Load segment summary
df = pd.read_csv("data/customer_segment_summary.csv")

# Sort by customer count
df = df.sort_values("Customers", ascending=False)

# Create bar chart
plt.figure(figsize=(10, 6))

plt.bar(df["Customer_Segment"], df["Customers"])

plt.title("Customer Distribution by Segment")
plt.xlabel("Customer Segment")
plt.ylabel("Number of Customers")
plt.xticks(rotation=25, ha="right")

plt.tight_layout()

# Save chart
plt.savefig("data/customer_segment_distribution.png", dpi=300)

plt.show()

print("Customer segment visualization saved successfully!")