import pandas as pd
customers = pd.read_csv("olist_customers_dataset.csv")
print(customers.head())
print(customers.shape)
print(customers.info())
print(customers.duplicated().sum())
print(customers["customer_id"].duplicated().sum())
print(customers["customer_unique_id"].duplicated().sum())
print(customers["customer_unique_id"].nunique())
orders = pd.read_csv("olist_orders_dataset.csv")

print(orders.head())
print(orders.shape)
print(orders.info())
print(orders.isnull().sum())
print(orders["order_status"].value_counts())
print(orders["order_id"].duplicated().sum())
print(orders["customer_id"].duplicated().sum())
print(orders["customer_id"].isin(customers["customer_id"]).all())
order_items = pd.read_csv("olist_order_items_dataset.csv")

print(order_items.head())
print(order_items.shape)
print(order_items.info())
print(order_items.isnull().sum())
print(order_items.shape)
print(order_items["order_id"].duplicated().sum())
print(order_items[["order_id", "order_item_id"]].duplicated().sum())
products = pd.read_csv("olist_products_dataset.csv")

print(products.head())
print(products.shape)
print(products.info())
print(products.isnull().sum())
print(products["product_id"].duplicated().sum())

sellers = pd.read_csv("olist_sellers_dataset.csv")

print(sellers.head())
print(sellers.shape)
print(sellers.info())
print(sellers.isnull().sum())
print(sellers["seller_id"].duplicated().sum())

payments = pd.read_csv("olist_order_payments_dataset.csv")

print(payments.head())
print(payments.shape)
print(payments.info())
print(payments.isnull().sum())

print(payments[["order_id", "payment_sequential"]].duplicated().sum())

reviews = pd.read_csv("olist_order_reviews_dataset.csv")

print(reviews.head())
print(reviews.shape)
print(reviews.info())
print(reviews.isnull().sum())

print(reviews["review_id"].duplicated().sum())
print(reviews["order_id"].duplicated().sum())

print(reviews[["review_id", "order_id"]].duplicated().sum())

geolocation = pd.read_csv("olist_geolocation_dataset.csv")

print(geolocation.head())
print(geolocation.shape)
print(geolocation.info())
print(geolocation.isnull().sum())

translation = pd.read_csv("product_category_name_translation.csv")

print(translation.head())
print(translation.shape)
print(translation.info())
print(translation.isnull().sum())
