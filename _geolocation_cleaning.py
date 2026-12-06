
import pandas as pd

# Load geolocation dataset
geo = pd.read_csv("olist_geolocation_dataset.csv")

print("Dataset shape:", geo.shape)

print("\nFirst 5 rows:")
print(geo.head())

print("\nColumn names:")
print(geo.columns.tolist())

print("\nMissing values:")
print(geo.isnull().sum())

print("\nDuplicate rows:", geo.duplicated().sum())

print("\nPostal-code prefix summary:")
print(geo["geolocation_zip_code_prefix"].describe())

print("\nUnique postal-code prefixes:",
      geo["geolocation_zip_code_prefix"].nunique())

print("\nUnique latitude values:",
      geo["geolocation_lat"].nunique())

print("\nUnique longitude values:",
      geo["geolocation_lng"].nunique())

print("\nLatitude range:")
print(geo["geolocation_lat"].min(),
      geo["geolocation_lat"].max())

print("\nLongitude range:")
print(geo["geolocation_lng"].min(),
      geo["geolocation_lng"].max())

print("\nMissing or invalid coordinates:")
invalid_coords = (
    geo["geolocation_lat"].isnull()
    | geo["geolocation_lng"].isnull()
    | ~geo["geolocation_lat"].between(-90, 90)
    | ~geo["geolocation_lng"].between(-180, 180)
)
print(invalid_coords.sum())


# Inspect coordinates outside Brazil's approximate bounding box
outside_brazil = geo[
    ~geo["geolocation_lat"].between(-34, 6)
    | ~geo["geolocation_lng"].between(-75, -32)
]

print("\nRows outside approximate Brazil bounds:", len(outside_brazil))

print("\nExamples of suspicious coordinates:")
print(outside_brazil.head(20))

print("\nCoordinate ranges for suspicious rows:")
print(outside_brazil[[
    "geolocation_zip_code_prefix",
    "geolocation_lat",
    "geolocation_lng",
    "geolocation_city",
    "geolocation_state"
]].head(20))

# Check whether exact duplicate rows have already been counted
print("\nExact duplicate rows:", geo.duplicated().sum())

# Count postal-code prefixes with multiple coordinate records
print(
    "\nPostal-code prefixes with multiple records:",
    geo["geolocation_zip_code_prefix"].value_counts().gt(1).sum()
)

# Clean geolocation data

# Remove only rows that match across all five columns.
geo_cleaned = geo.drop_duplicates().copy()

# Flag coordinates outside approximate Brazil bounds.
# These bounds are a screening rule, not proof that a row is wrong.
geo_cleaned["outside_brazil_bounds"] = (
    ~geo_cleaned["geolocation_lat"].between(-34, 6)
    | ~geo_cleaned["geolocation_lng"].between(-75, -32)
)

# Standardize city and state text.
geo_cleaned["geolocation_city"] = (
    geo_cleaned["geolocation_city"].str.strip()
)
geo_cleaned["geolocation_state"] = (
    geo_cleaned["geolocation_state"].str.strip().str.upper()
)

# Treat postal-code prefixes as identifiers, not quantities.
geo_cleaned["geolocation_zip_code_prefix"] = (
    geo_cleaned["geolocation_zip_code_prefix"]
    .astype(str)
    .str.zfill(5)
)

# Save cleaned dataset
geo_cleaned.to_csv("data/cleaned_geolocation.csv", index=False)

print("\nCleaned geolocation dataset saved successfully.")
print("Original rows:", len(geo))
print("Rows after exact deduplication:", len(geo_cleaned))
print("Exact duplicate rows removed:", len(geo) - len(geo_cleaned))
print(
    "Rows flagged outside approximate Brazil bounds:",
    geo_cleaned["outside_brazil_bounds"].sum()
)
print("Final shape:", geo_cleaned.shape)
