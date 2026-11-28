# Interview prep: questions about this project

Short answers to the questions an interviewer is likely to ask. Read the README first, then practise saying these out loud.

## About the project

**Q: Walk me through the project in one minute.**
I took Olist's public data on about 100,000 orders from a Brazilian online marketplace and asked where the sales come from and what is holding growth back. I cleaned the raw files in pandas, loaded them into SQLite, answered ten business questions in SQL, and built dashboards in Excel and Power BI. The main findings: revenue nearly tripled through 2017 but has been flat since January 2018, late deliveries cut review scores from about 4.3 to 1.7, and only 3% of customers ever order a second time. So I recommended fixing delivery in the North-East and running a second-order offer.

**Q: Why this dataset?**
It's real data, not simulated, and it has several linked tables (orders, items, customers, sellers, payments, reviews). That's close to what a company database looks like, so it let me practise joins and data cleaning properly.

**Q: What period did you use and why?**
January 2017 to August 2018. The months before and after have only a handful of orders (the platform was starting up, and the export stops in October 2018), so including them would make the trend look wrong.

## Data cleaning

**Q: What problems did you find in the data?**
* Orders in incomplete months (349 orders, removed).
* 166 orders where the courier pickup date was before the purchase date. That is impossible, so I blanked those dates.
* 8 orders marked delivered with no delivery date. I kept them for sales but left them out of delivery-time measures.
* 549 orders with more than one review. I kept the latest one.
* 610 products with no category (set to "unknown"), and two categories missing from Olist's English translation file (I added them).
* Column names misspelt as "lenght" in the products file.
Every step and the number of rows affected is in `reports/cleaning_log.csv`.

**Q: Why not just delete rows with missing values?**
Because the missing value usually has a meaning. A missing delivery date means the order was never delivered, and those orders still matter for the cancellation rate. Deleting them would hide a problem.

**Q: What is the difference between customer_id and customer_unique_id?**
Olist creates a new customer_id for every order. customer_unique_id is the actual person. If you count customer_id you get one customer per order and the repeat rate looks like zero.

## SQL

**Q: Which SQL query are you most proud of?**
The monthly trend query (`sql/02_monthly_trend.sql`). It uses a CTE to total revenue per month, then LAG() to bring in last month's revenue for the growth %, and SUM() OVER (ORDER BY month) for a running total, all in one query.

**Q: What does a window function do that GROUP BY can't?**
GROUP BY collapses rows into one row per group. A window function calculates across a set of rows but keeps every row. For example, `SUM(revenue) OVER ()` puts the grand total next to each category, so I can work out each category's share in the same query.

**Q: What does NTILE do in your seller query?**
NTILE(10) sorts sellers by revenue and splits them into ten equal groups. Group 1 is the top 10% of sellers, and they bring in 67% of the revenue.

**Q: RANK vs ROW_NUMBER vs DENSE_RANK?**
ROW_NUMBER gives every row a unique number even when values tie. RANK gives ties the same number and then skips (1, 1, 3). DENSE_RANK gives ties the same number without skipping (1, 1, 2).

**Q: Why SQLite?**
It needs no server, the whole database is one file, and the SQL is standard. The same queries would run on PostgreSQL or MySQL with very small changes.

## Analysis and KPIs

**Q: How did you define revenue?**
The sum of item prices on delivered orders, without freight. Freight goes to the logistics partner, and cancelled orders never turned into money.

**Q: How did you define "late"?**
Delivered after the estimated delivery date that the customer saw when ordering.

**Q: Isn't 93% on-time good?**
It sounds good, but Olist's estimates are very generous: the average order arrives about 12 days before the estimate. So the 7% that are late are badly late, and those customers are the unhappy ones. 61% of late orders get a 1 or 2 star review.

**Q: Does late delivery cause bad reviews, or is it just a correlation?**
I can't prove cause from this data alone. But the pattern is very strong and consistent: the review score drops step by step as the delay grows (4.3, 4.2, 3.3, 2.1, 1.7), and it holds in every state. The sensible next step would be a test, for example improving delivery for one region and comparing reviews.

**Q: Why is the repeat rate so low?**
One likely reason is the business model: Olist sells through other big marketplaces, so a customer may not even know they bought through Olist. I can't confirm that from the data. But 3% is low for e-commerce, which is why I suggested a second-order offer.

## Dashboards

**Q: How does the Excel dashboard work?**
The data sheets hold small summary tables (for example one row per month and state). Every number on the dashboard is a SUMIFS or COUNTIFS formula over those tables, and the Year and State cells feed those formulas. When you change a filter, every KPI and chart updates.

**Q: Why build it in both Excel and Power BI?**
A lot of teams still work in Excel, and others use Power BI. In Power BI I used a star schema with a date table, DAX measures like Revenue and On-time Delivery %, and slicers.

**Q: Explain one DAX measure.**
`Revenue = CALCULATE(SUM(orders[sales]), orders[is_delivered] = 1)`. CALCULATE changes the filter context, so it only adds up sales from delivered orders, whatever other filters (year, state, category) are applied on the page.

## Recommendations and limits

**Q: What would you tell the business to do first?**
Fix delivery to the North-East. Those states have the most late orders (up to 21% in Alagoas), the highest freight costs and the worst reviews. Either use better carriers there or give honest delivery estimates, because a missed promise hurts more than a longer one.

**Q: What are the limits of your analysis?**
* It's one marketplace in one country over 20 months.
* Review scores only exist for customers who chose to leave one.
* I can show links, not prove causes.
* No cost data, so I can't measure profit.

**Q: What would you do with more time?**
Read the review comments (they're in Portuguese) to group complaints by theme, and look at whether customers who had a late first order are less likely to come back.
