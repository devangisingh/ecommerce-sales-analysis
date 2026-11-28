# E-commerce Sales Analysis (Olist, Brazil)

An end-to-end data analyst project on about 100,000 real orders from Olist, a Brazilian online marketplace: cleaning in Python, business questions in SQL, and dashboards in Excel and Power BI.

![Monthly revenue](reports/figures/01_monthly_revenue.png)

## The business question

**Where do Olist's sales come from, what is holding growth back, and what should the business fix first?**

## Key findings

| # | Finding | Evidence |
|---|---|---|
| 1 | **Growth has stalled.** Average monthly revenue almost tripled from H1 2017 to H1 2018, but has stayed flat at R$ 0.8 to 1.0 million a month since January 2018 | `sql/02_monthly_trend.sql` |
| 2 | **Late delivery is the main cause of bad reviews.** Orders that arrived early average 4.3 stars; orders more than a week late average 1.7, and 79% of them get a 1 or 2 star review | `sql/06_late_delivery_vs_reviews.sql` |
| 3 | **Delivery problems are regional.** 21% of orders to Alagoas and 18% to Maranhão arrive late, against 4.5% for São Paulo. North-East customers also pay more freight (22% of order value vs 14% in SP) | `sql/05_delivery_by_state.sql` |
| 4 | **Almost nobody comes back.** 97% of customers ordered only once; repeat customers bring in just 5.5% of revenue | `sql/08_repeat_customers.sql` |
| 5 | **Sales are concentrated.** São Paulo, Rio de Janeiro and Minas Gerais make up 63% of revenue, and the top 10% of sellers bring in 67% of it | `sql/04_revenue_by_state.sql`, `sql/09_seller_concentration.sql` |
| 6 | **Customers pay by credit card, in instalments.** 76% of orders, with an average of 3.5 instalments and the highest order value (R$ 143) | `sql/07_payment_methods.sql` |

![Reviews by delivery timing](reports/figures/04_reviews_by_delivery.png)

## Recommendations

1. **Fix delivery to the North-East first.** It's where late orders, high freight and bad reviews meet. Options: a regional carrier, or a stock point closer to those states. Until then, show honest delivery estimates there, because a missed promise hurts reviews more than a longer wait.
2. **Run a second-order offer.** With a 3% repeat rate, even a small lift matters. A discount code sent after a good first delivery (4 or 5 stars) is a cheap test.
3. **Look after the top sellers.** 295 sellers bring in two-thirds of revenue. Give them an account manager and watch their delivery times and reviews closely.

## KPIs (Jan 2017 to Aug 2018)

| Revenue | Delivered orders | Avg order value | On-time delivery | Avg review | Repeat customers |
|---|---|---|---|---|---|
| R$ 13.18M | 96,211 | R$ 137 | 93.2% | 4.09 / 5 | 3.0% |

How each one is calculated: [docs/kpi_definitions.md](docs/kpi_definitions.md)

## How I did it

### 1. Data
[Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) on Kaggle: real, anonymised orders from 2016 to 2018 in 8 linked tables (orders, order items, payments, reviews, customers, products, sellers, category names). I used January 2017 to August 2018, the 20 full months.

### 2. Cleaning (Python, pandas)
`scripts/01_clean_data.py` turns the raw files into five clean tables. What it fixed:

* Removed 349 orders in incomplete months at the start and end of the data
* Blanked 166 courier pickup dates that were earlier than the purchase date
* Kept only the latest review for 549 orders that had more than one
* Set 610 products with no category to "unknown" and added English names for 2 untranslated categories
* Corrected misspelt column names ("lenght")
* Added fields for analysis: delivery days, days early or late, a late flag, order month, weekday and hour

Every step, with the number of rows affected, is in [reports/cleaning_log.csv](reports/cleaning_log.csv).

### 3. SQL (SQLite)
`scripts/02_build_database.py` loads the clean tables into a SQLite database, and `scripts/03_run_sql.py` runs the 10 queries in `sql/` and saves each result to `outputs/sql_results/`.

| Query | Business question | SQL used |
|---|---|---|
| 01 | Headline numbers | CASE WHEN, COUNT DISTINCT |
| 02 | Monthly revenue and growth | CTE, LAG, running SUM OVER |
| 03 | Top 10 categories | JOIN, CTE, share with SUM OVER () |
| 04 | Revenue by state | RANK, share of total |
| 05 | Delivery speed and late % by state | AVG, HAVING |
| 06 | Late delivery vs review score | CASE buckets |
| 07 | Payment methods | share of total |
| 08 | One-time vs repeat customers | CTE, CASE |
| 09 | Seller concentration | CTE, NTILE |
| 10 | Orders by weekday and time of day | CASE, custom sort |

### 4. Analysis (Python)
[notebooks/ecommerce_sales_analysis.ipynb](notebooks/ecommerce_sales_analysis.ipynb) works through the same questions in pandas and makes the charts in `reports/figures/`.

### 5. Dashboards
* **Excel:** [dashboard/Olist_Sales_Dashboard.xlsx](dashboard/Olist_Sales_Dashboard.xlsx). KPI cards and five charts, filtered by Year and State dropdowns. Everything is SUMIFS and COUNTIFS formulas over summary tables, so it updates when a filter changes.
* **Power BI:** star schema (orders and order items as facts, plus calendar, products and sellers) with DAX measures and slicers. Measures: [powerbi/DAX_measures.md](powerbi/DAX_measures.md). Layout: [powerbi/POWERBI_GUIDE.md](powerbi/POWERBI_GUIDE.md).

## How to run it

```bash
git clone https://github.com/devangisingh/ecommerce-sales-analysis.git
cd ecommerce-sales-analysis
pip install -r requirements.txt

python scripts/01_clean_data.py            # raw files -> data/clean/
python scripts/02_build_database.py        # data/clean/ -> olist.db
python scripts/03_run_sql.py               # sql/ -> outputs/sql_results/
python scripts/04_build_excel_dashboard.py # -> dashboard/Olist_Sales_Dashboard.xlsx
```

The SQL files can also be run directly in any SQLite tool (for example DB Browser for SQLite) after step 2.

## Repository layout

```
ecommerce-sales-analysis/
├── data/
│   ├── raw/              # original Kaggle files (gzipped)
│   └── clean/            # cleaned tables, also used by Power BI
├── scripts/              # 01 clean, 02 database, 03 run SQL, 04 Excel dashboard
├── sql/                  # 10 business questions
├── outputs/sql_results/  # result of each query
├── notebooks/            # analysis and charts in pandas
├── dashboard/            # Excel dashboard
├── powerbi/              # DAX measures and build guide
├── reports/              # cleaning log and figures
└── docs/                 # KPI definitions, data dictionary, interview prep
```

## Limitations

* One marketplace, one country, 20 months.
* Reviews only come from customers who chose to leave one.
* The analysis shows strong links (for example between late delivery and low reviews) but can't prove cause on its own.
* There is no cost data, so profit can't be measured.

## Tools

Python (pandas, Matplotlib), SQL (SQLite), Excel, Power BI

## Data source and credit

Brazilian E-Commerce Public Dataset by Olist, published on Kaggle under the CC BY-NC-SA 4.0 license. Thanks to Olist for releasing it. The data files in this repository are shared under the same license; the code is under MIT.

## About me

I'm Devangi Singh, a performance and data analyst at L&T Technology Services moving into business data analytics. I hold a Post Graduate Certification in Business Analytics from IIM Tiruchirappalli.

[LinkedIn](https://www.linkedin.com/in/devangi-singh-b53743181) · [GitHub](https://github.com/devangisingh)
