"""
Step 1: clean the raw Olist files and save analysis-ready tables.

Input : data/raw/*.csv.gz   (the original Kaggle files, unchanged)
Output: data/clean/*.csv    (tables used by SQL, the notebook and the dashboards)
        reports/cleaning_log.csv (every change, with the number of rows affected)

Run: python scripts/01_clean_data.py
"""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
CLEAN = ROOT / "data" / "clean"
CLEAN.mkdir(parents=True, exist_ok=True)

# The analysis covers full months only. Sep-Dec 2016 and Sep-Oct 2018
# have almost no orders (the platform was starting up / the export was cut off).
START, END = "2017-01-01", "2018-09-01"

log = []


def note(table, step, rows):
    log.append({"table": table, "step": step, "rows_affected": int(rows)})


def read(name, **kw):
    return pd.read_csv(RAW / f"{name}.csv.gz", **kw)


# ---------------------------------------------------------------- orders
date_cols = [
    "order_purchase_timestamp", "order_approved_at", "order_delivered_carrier_date",
    "order_delivered_customer_date", "order_estimated_delivery_date",
]
orders = read("olist_orders_dataset", parse_dates=date_cols)
note("orders", "Rows loaded", len(orders))

outside = ~orders["order_purchase_timestamp"].between(START, END, inclusive="left")
note("orders", "Removed orders outside Jan 2017 - Aug 2018 (incomplete months)", outside.sum())
orders = orders[~outside]

bad = orders["order_delivered_carrier_date"] < orders["order_purchase_timestamp"]
note("orders", "Courier pickup date earlier than purchase date: pickup date set to blank", bad.sum())
orders.loc[bad, "order_delivered_carrier_date"] = pd.NaT

no_date = (orders["order_status"] == "delivered") & orders["order_delivered_customer_date"].isna()
note("orders", "Marked 'delivered' but no delivery date: kept, excluded from delivery-time measures", no_date.sum())

wrong = (orders["order_status"] != "delivered") & orders["order_delivered_customer_date"].notna()
note("orders", "Not 'delivered' but has a delivery date: status left as is", wrong.sum())

# Delivery measures, only for orders that actually reached the customer
orders["delivery_days"] = (
    orders["order_delivered_customer_date"] - orders["order_purchase_timestamp"]
).dt.days
orders["days_vs_estimate"] = (
    orders["order_delivered_customer_date"].dt.normalize()
    - orders["order_estimated_delivery_date"].dt.normalize()
).dt.days
orders["delivery_days"] = orders["delivery_days"].astype("Int64")
orders["days_vs_estimate"] = orders["days_vs_estimate"].astype("Int64")
# 1 = arrived after the estimated date, 0 = on time, blank = not delivered
orders["is_late"] = (orders["days_vs_estimate"] > 0).astype("Int64")
orders.loc[orders["days_vs_estimate"].isna(), "is_late"] = pd.NA

orders["order_date"] = orders["order_purchase_timestamp"].dt.date
orders["order_month"] = orders["order_purchase_timestamp"].dt.to_period("M").astype(str)
orders["order_weekday"] = orders["order_purchase_timestamp"].dt.day_name()
orders["order_hour"] = orders["order_purchase_timestamp"].dt.hour
orders["is_delivered"] = (orders["order_status"] == "delivered").astype(int)

# ---------------------------------------------------------------- products
products = read("olist_products_dataset")
translate = read("product_category_name_translation")
# Two Portuguese categories are missing from Olist's translation file
translate = pd.concat([translate, pd.DataFrame({
    "product_category_name": ["pc_gamer", "portateis_cozinha_e_preparadores_de_alimentos"],
    "product_category_name_english": ["pc_gamer", "portable_kitchen_food_processors"],
})])
note("products", "Added English names for 2 categories missing from the translation file", 2)

products = products.merge(translate, on="product_category_name", how="left")
missing_cat = products["product_category_name_english"].isna()
note("products", "Products with no category: set to 'unknown'", missing_cat.sum())
products["category"] = (
    products["product_category_name_english"].fillna("unknown").str.replace("_", " ").str.title()
)
# Olist's file spells 'length' as 'lenght'
products = products.rename(columns={
    "product_name_lenght": "product_name_length",
    "product_description_lenght": "product_description_length",
})
note("products", "Renamed misspelt columns 'lenght' to 'length'", 2)
products = products[["product_id", "category", "product_weight_g", "product_photos_qty"]]

# ---------------------------------------------------------------- customers and sellers
customers = read("olist_customers_dataset")
customers["customer_city"] = customers["customer_city"].str.title()
sellers = read("olist_sellers_dataset")
sellers["seller_city"] = sellers["seller_city"].str.title()
note("customers", "City names changed to title case", len(customers))

# customer_id is new for every order; customer_unique_id is the real person.
repeat_ids = customers["customer_unique_id"].duplicated(keep=False)
note("customers", "customer_id rows that belong to a person with more than one order (kept; used for repeat rate)",
     repeat_ids.sum())

# ---------------------------------------------------------------- order items
items = read("olist_order_items_dataset", parse_dates=["shipping_limit_date"])
items = items[items["order_id"].isin(orders["order_id"])]
items = items.merge(products[["product_id", "category"]], on="product_id", how="left")
items = items.merge(sellers[["seller_id", "seller_state"]], on="seller_id", how="left")

no_items = ~orders["order_id"].isin(items["order_id"])
note("orders", "Orders with no items (mostly 'unavailable' or 'canceled'): kept for status counts, no sales value",
     no_items.sum())

# ---------------------------------------------------------------- payments
payments = read("olist_order_payments_dataset")
payments = payments[payments["order_id"].isin(orders["order_id"])]
nd = payments["payment_type"] == "not_defined"
note("payments", "Payment type 'not_defined' removed", nd.sum())
payments = payments[~nd]
payments["payment_type"] = payments["payment_type"].replace({
    "credit_card": "Credit card", "boleto": "Boleto (bank slip)",
    "voucher": "Voucher", "debit_card": "Debit card",
})

# ---------------------------------------------------------------- reviews
reviews = read("olist_order_reviews_dataset", parse_dates=["review_creation_date", "review_answer_timestamp"])
reviews = reviews[reviews["order_id"].isin(orders["order_id"])]
dup = reviews.duplicated("order_id", keep="last")
note("reviews", "Orders with more than one review: kept the latest review only", dup.sum())
reviews = reviews.sort_values("review_answer_timestamp").drop_duplicates("order_id", keep="last")
reviews["has_comment"] = reviews["review_comment_message"].notna().astype(int)

# ---------------------------------------------------------------- one row per order
order_value = items.groupby("order_id").agg(
    items=("order_item_id", "count"),
    sales=("price", "sum"),
    freight=("freight_value", "sum"),
).reset_index()
main_payment = (
    payments.sort_values("payment_value", ascending=False)
    .drop_duplicates("order_id")[["order_id", "payment_type", "payment_installments"]]
)
fact_orders = (
    orders.merge(customers, on="customer_id", how="left")
    .merge(order_value, on="order_id", how="left")
    .merge(main_payment, on="order_id", how="left")
    .merge(reviews[["order_id", "review_score", "has_comment"]], on="order_id", how="left")
)
fact_orders[["items", "sales", "freight"]] = fact_orders[["items", "sales", "freight"]].fillna(0)
fact_orders["items"] = fact_orders["items"].astype(int)
fact_orders["review_score"] = fact_orders["review_score"].astype("Int64")
fact_orders["has_comment"] = fact_orders["has_comment"].astype("Int64")
fact_orders["payment_installments"] = fact_orders["payment_installments"].astype("Int64")
fact_orders["sales"] = fact_orders["sales"].round(2)
fact_orders["freight"] = fact_orders["freight"].round(2)

# Order number per person (1 = first order), used for repeat customers
fact_orders = fact_orders.sort_values("order_purchase_timestamp")
fact_orders["customer_order_number"] = fact_orders.groupby("customer_unique_id").cumcount() + 1

keep = [
    "order_id", "customer_unique_id", "customer_city", "customer_state", "order_status", "is_delivered",
    "order_purchase_timestamp", "order_date", "order_month", "order_weekday", "order_hour",
    "order_delivered_customer_date", "order_estimated_delivery_date", "delivery_days", "days_vs_estimate",
    "is_late", "items", "sales", "freight", "payment_type", "payment_installments", "review_score",
    "has_comment", "customer_order_number",
]
fact_orders = fact_orders[keep]

fact_items = items[["order_id", "order_item_id", "product_id", "category", "seller_id", "seller_state",
                    "price", "freight_value"]]
dim_sellers = sellers[["seller_id", "seller_city", "seller_state"]]

# ---------------------------------------------------------------- save
fact_orders.to_csv(CLEAN / "orders.csv", index=False)
fact_items.to_csv(CLEAN / "order_items.csv", index=False)
products.to_csv(CLEAN / "products.csv", index=False)
dim_sellers.to_csv(CLEAN / "sellers.csv", index=False)
payments.to_csv(CLEAN / "payments.csv", index=False)

note("orders", "Rows saved to data/clean/orders.csv", len(fact_orders))
note("order_items", "Rows saved to data/clean/order_items.csv", len(fact_items))
pd.DataFrame(log).to_csv(ROOT / "reports" / "cleaning_log.csv", index=False)

print(pd.DataFrame(log).to_string(index=False))
