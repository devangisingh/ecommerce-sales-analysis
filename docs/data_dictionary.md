# Data dictionary

## Source

Brazilian E-Commerce Public Dataset by Olist, Kaggle: https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce

About 100,000 real, anonymised orders placed on Brazilian marketplaces through Olist between 2016 and 2018. License: CC BY-NC-SA 4.0. The original files are in `data/raw/` (gzipped, otherwise unchanged). The geolocation file was not used.

## Clean tables (`data/clean/`)

### orders.csv (one row per order, 99,092 rows)

| Column | Meaning |
|---|---|
| order_id | Order ID |
| customer_unique_id | The real customer (same person across orders) |
| customer_city, customer_state | Where the customer lives (state = 2-letter code, e.g. SP = São Paulo) |
| order_status | delivered, shipped, canceled, unavailable, invoiced, processing, created, approved |
| is_delivered | 1 if status is delivered |
| order_purchase_timestamp | When the order was placed |
| order_date, order_month, order_weekday, order_hour | Parts of the purchase time, for grouping |
| order_delivered_customer_date | When the customer received it |
| order_estimated_delivery_date | Delivery date promised at checkout |
| delivery_days | Days from purchase to delivery |
| days_vs_estimate | Delivery date minus estimated date (negative = early) |
| is_late | 1 = late, 0 = on time, blank = not delivered |
| items | Number of items in the order |
| sales | Sum of item prices (R$) |
| freight | Sum of freight charges (R$) |
| payment_type | Payment method that covered most of the order |
| payment_installments | Number of instalments for that payment |
| review_score | Customer review, 1 to 5 |
| has_comment | 1 if the customer wrote a comment |
| customer_order_number | 1 for a customer's first order, 2 for the second, and so on |

### order_items.csv (one row per item, 112,279 rows)

order_id, order_item_id, product_id, category (English), seller_id, seller_state, price, freight_value

### products.csv

product_id, category (English, title case), product_weight_g, product_photos_qty

### sellers.csv

seller_id, seller_city, seller_state

### payments.csv

One row per payment (an order can be split across methods): order_id, payment_sequential, payment_type, payment_installments, payment_value
