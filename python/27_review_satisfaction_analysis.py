import pandas as pd
import matplotlib.pyplot as plt

# Load cleaned datasets
reviews = pd.read_csv("data/cleaned_reviews.csv")
orders = pd.read_csv("data/cleaned_orders.csv")

# Convert review score to numeric
reviews["review_score"] = pd.to_numeric(
    reviews["review_score"],
    errors="coerce"
)

# Remove rows without a valid review score
reviews = reviews[
    reviews["review_score"].between(1, 5)
].copy()

# Overall satisfaction statistics
print("\nOVERALL CUSTOMER SATISFACTION")
print("--------------------------------")
print(f"Total valid reviews: {len(reviews):,}")
print(f"Average review score: {reviews['review_score'].mean():.2f}/5")
print(f"Median review score: {reviews['review_score'].median():.0f}/5")

# Review score distribution
score_distribution = (
    reviews.groupby("review_score")
    .size()
    .reset_index(name="review_count")
)

score_distribution["percentage"] = (
    score_distribution["review_count"] /
    score_distribution["review_count"].sum() * 100
)

print("\nREVIEW SCORE DISTRIBUTION")
print("-------------------------")
print(score_distribution.round(2).to_string(index=False))

# Positive, neutral and negative reviews
reviews["sentiment_group"] = reviews["review_score"].map(
    {
        1: "Negative",
        2: "Negative",
        3: "Neutral",
        4: "Positive",
        5: "Positive"
    }
)

sentiment_summary = (
    reviews.groupby("sentiment_group")
    .size()
    .reset_index(name="review_count")
)

sentiment_summary["percentage"] = (
    sentiment_summary["review_count"] /
    sentiment_summary["review_count"].sum() * 100
)

print("\nCUSTOMER SENTIMENT SUMMARY")
print("--------------------------")
print(sentiment_summary.round(2).to_string(index=False))

# Save review reports
score_distribution.to_csv(
    "data/review_score_distribution.csv",
    index=False
)

sentiment_summary.to_csv(
    "data/review_sentiment_summary.csv",
    index=False
)

# Merge reviews with order delivery information
review_delivery = reviews.merge(
    orders[["order_id", "delivery_status", "delivery_days"]],
    on="order_id",
    how="left"
)

# Review scores by delivery status
delivery_review_summary = (
    review_delivery.groupby("delivery_status")
    .agg(
        total_reviews=("review_score", "count"),
        average_review_score=("review_score", "mean")
    )
    .reset_index()
)

print("\nREVIEW SCORES BY DELIVERY STATUS")
print("--------------------------------")
print(delivery_review_summary.round(2).to_string(index=False))

delivery_review_summary.to_csv(
    "data/review_delivery_analysis.csv",
    index=False
)

# Visualization 1: Review score distribution
plt.figure(figsize=(9, 6))

plt.bar(
    score_distribution["review_score"],
    score_distribution["review_count"]
)

plt.title("Customer Review Score Distribution")
plt.xlabel("Review Score")
plt.ylabel("Number of Reviews")
plt.xticks([1, 2, 3, 4, 5])

plt.tight_layout()
plt.savefig("data/review_score_distribution.png", dpi=300)
plt.show()

# Visualization 2: Sentiment distribution
plt.figure(figsize=(9, 6))

plt.bar(
    sentiment_summary["sentiment_group"],
    sentiment_summary["review_count"]
)

plt.title("Customer Sentiment Distribution")
plt.xlabel("Sentiment")
plt.ylabel("Number of Reviews")

plt.tight_layout()
plt.savefig("data/review_sentiment_distribution.png", dpi=300)
plt.show()

# Visualization 3: Average rating by delivery status
plt.figure(figsize=(10, 6))

plt.bar(
    delivery_review_summary["delivery_status"].astype(str),
    delivery_review_summary["average_review_score"]
)

plt.title("Average Customer Rating by Delivery Status")
plt.xlabel("Delivery Status")
plt.ylabel("Average Review Score")
plt.ylim(0, 5)

plt.tight_layout()
plt.savefig("data/review_by_delivery_status.png", dpi=300)
plt.show()

# Visualization 4: Review score by delivery days
valid_delivery = review_delivery.dropna(
    subset=["delivery_days", "review_score"]
)

plt.figure(figsize=(10, 6))

plt.scatter(
    valid_delivery["delivery_days"],
    valid_delivery["review_score"],
    alpha=0.15
)

plt.title("Delivery Time vs Customer Review Score")
plt.xlabel("Delivery Days")
plt.ylabel("Review Score")
plt.yticks([1, 2, 3, 4, 5])

plt.tight_layout()
plt.savefig("data/delivery_time_vs_review_score.png", dpi=300)
plt.show()

print("\nReview satisfaction analysis completed!")
print("Reports and four charts saved in data/")