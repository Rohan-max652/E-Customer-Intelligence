import pandas as pd

# Load datasets
products = pd.read_csv("data/cleaned_products.csv")
categories = pd.read_csv("data/cleaned_category_translation.csv")

# Merge category translations
products = products.merge(
    categories,
    on="product_category_name",
    how="left"
)

# Handle categories missing from the translation dataset
supplemental_translations = {
    "portateis_cozinha_e_preparadores_de_alimentos":
        "portable_kitchen_food_processors",
    "pc_gamer": "gaming_pc",
    "unknown": "unknown"
}

products["product_category_name_english"] = (
    products["product_category_name_english"].fillna(
        products["product_category_name"].map(supplemental_translations)
    )
)

# Validate
print("Final shape:", products.shape)
print(
    "Missing English categories:",
    products["product_category_name_english"].isna().sum()
)

print("\nCategory distribution:")
print(products["product_category_name_english"].value_counts().head(10))

# Save
products.to_csv("data/cleaned_products_enriched.csv", index=False)

print("\nEnriched product dataset saved successfully!")