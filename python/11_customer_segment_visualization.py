"""
Customer Distribution by RFM Segment.

Reads the final RFM output (customer_segment_summary.csv) and writes the
bar chart used in the README. Values come straight from the RFM table, so
re-running the pipeline reproduces the published chart exactly.
"""

import os

import matplotlib
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import pandas as pd

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")

TEAL = "#2F6B73"

# Segment summary is produced by 10_customer_segmentation.py
df = pd.read_csv(os.path.join(DATA_DIR, "customer_segment_summary.csv"))
df = df.sort_values("Customers", ascending=False).reset_index(drop=True)

total = df["Customers"].sum()
share = df["Customers"] / total * 100

fig, ax = plt.subplots(figsize=(11, 6.5), dpi=150)
bars = ax.bar(df["Customer_Segment"], df["Customers"], color=TEAL,
              edgecolor="black", linewidth=0.8)

for bar, count, pct in zip(bars, df["Customers"], share):
    label = f"{count:,}  ({pct:.2f}%)" if pct < 1 else f"{count:,}  ({pct:.1f}%)"
    ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height(), label,
            ha="center", va="bottom", fontsize=11)

ax.set_title("Customer Distribution by RFM Segment", fontsize=16)
ax.set_xlabel("Customer Segment", fontsize=12)
ax.set_ylabel("Number of Customers", fontsize=12)
ax.set_ylim(0, df["Customers"].max() * 1.12)
ax.yaxis.set_major_formatter(mtick.StrMethodFormatter("{x:,.0f}"))
plt.xticks(rotation=20, ha="right")
plt.tight_layout()

out_path = os.path.join(DATA_DIR, "customer_segment_distribution.png")
plt.savefig(out_path)
plt.close(fig)

print(f"Saved {out_path}")
print(df.assign(Share=share.round(2)).to_string(index=False))
