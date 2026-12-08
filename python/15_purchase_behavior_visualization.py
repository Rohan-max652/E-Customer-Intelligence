import pandas as pd
import matplotlib.pyplot as plt

# Load customer RFM data
df = pd.read_csv("data/customer_rfm_segments.csv")

# Chart 1: One-time vs repeat buyers
one_time = (df["Frequency"] == 1).sum()
repeat = (df["Frequency"] > 1).sum()

plt.figure(figsize=(8, 5))

plt.bar(
    ["One-time Buyers", "Repeat Buyers"],
    [one_time, repeat]
)

plt.title("One-time vs Repeat Customers")
plt.ylabel("Number of Customers")

for i, value in enumerate([one_time, repeat]):
    plt.text(i, value + 500, f"{value:,}", ha="center")

plt.tight_layout()
plt.savefig("data/one_time_vs_repeat_buyers.png", dpi=300)
plt.show()

# Chart 2: Orders per customer
frequency_counts = df["Frequency"].value_counts().sort_index()

plt.figure(figsize=(9, 5))

plt.bar(
    frequency_counts.index.astype(str),
    frequency_counts.values
)

plt.title("Purchase Frequency Distribution")
plt.xlabel("Number of Orders")
plt.ylabel("Number of Customers")

plt.tight_layout()
plt.savefig("data/customer_order_frequency.png", dpi=300)
plt.show()

print("Both purchase behavior charts saved successfully!")