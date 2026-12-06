USE ecommerce_intelligence;

LOAD DATA LOCAL INFILE 'C:/Users/Admin/Downloads/E-Customer-Intelligence/olist_customers_dataset.csv'
INTO TABLE customers
FIELDS TERMINATED BY ','
ENCLOSED BY '"'
LINES TERMINATED BY '\n'
IGNORE 1 ROWS;