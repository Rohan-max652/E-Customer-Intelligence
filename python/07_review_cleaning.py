
import pandas as pd

# Load the original review dataset
reviews = pd.read_csv("olist_order_reviews_dataset.csv")

print("Dataset shape:", reviews.shape)

print("\nFirst 5 rows:")
print(reviews.head())

print("\nColumn names:")
print(reviews.columns.tolist())

print("\nMissing values:")
print(reviews.isnull().sum())

print("\nDuplicate rows:", reviews.duplicated().sum())

print("\nDuplicate review IDs:", reviews["review_id"].duplicated().sum())

print("\nReview scores:")
print(reviews["review_score"].value_counts(dropna=False).sort_index())

print("\nReview score summary:")
print(reviews["review_score"].describe())

print("\nReview comment title missing:", reviews["review_comment_title"].isnull().sum())

print("\nReview comment message missing:", reviews["review_comment_message"].isnull().sum())

print("\nReview creation date examples:")
print(reviews["review_creation_date"].head())

print("\nReview answer timestamp examples:")
print(reviews["review_answer_timestamp"].head())


import pandas as pd
from pathlib import Path

# Load original review data
reviews = pd.read_csv("olist_order_reviews_dataset.csv")

print("Original dataset shape:", reviews.shape)

# Standardize text fields
for column in ["review_comment_title", "review_comment_message"]:
    reviews[column] = reviews[column].astype("string").str.strip()
    reviews[column] = reviews[column].replace("", pd.NA)

# Parse dates
reviews["review_creation_date"] = pd.to_datetime(
    reviews["review_creation_date"], errors="coerce"
)

reviews["review_answer_timestamp"] = pd.to_datetime(
    reviews["review_answer_timestamp"], errors="coerce"
)

# Flag duplicate review IDs; do not delete them automatically
reviews["is_duplicate_review_id"] = reviews.duplicated(
    subset=["review_id"], keep=False
)

# Flag scores outside the expected 1–5 range
reviews["has_invalid_review_score"] = ~reviews["review_score"].between(1, 5)

# Flag missing or invalid dates
reviews["has_invalid_dates"] = (
    reviews["review_creation_date"].isna()
    | reviews["review_answer_timestamp"].isna()
)

# Calculate time between review creation and answer
reviews["response_hours"] = (
    reviews["review_answer_timestamp"]
    - reviews["review_creation_date"]
).dt.total_seconds() / 3600

# Flag negative response durations for investigation
reviews["has_negative_response_time"] = reviews["response_hours"] < 0

# Save cleaned dataset
output_dir = Path("data")
output_dir.mkdir(parents=True, exist_ok=True)

reviews.to_csv(output_dir / "cleaned_reviews.csv", index=False)

# Validation report
print("\nCleaning completed.")
print("Original rows:", len(reviews))
print("Duplicate review ID rows flagged:", reviews["is_duplicate_review_id"].sum())
print("Invalid review scores:", reviews["has_invalid_review_score"].sum())
print("Invalid date records:", reviews["has_invalid_dates"].sum())
print("Negative response durations:", reviews["has_negative_response_time"].sum())
print("Missing comment titles:", reviews["review_comment_title"].isna().sum())
print("Missing comment messages:", reviews["review_comment_message"].isna().sum())
print("Final shape:", reviews.shape)
print("Saved to: data/cleaned_reviews.csv")
