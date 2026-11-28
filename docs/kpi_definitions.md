# KPI definitions

All KPIs cover orders placed from 1 January 2017 to 31 August 2018. Money is in Brazilian reais (R$).

| KPI | Formula | Value | Why it matters |
|---|---|---|---|
| Revenue | Sum of item prices on orders with status `delivered`. Freight is not included | R$ 13.18M | The money the marketplace's sellers actually earned from products |
| Delivered orders | Count of orders with status `delivered` | 96,211 | Volume of completed sales |
| Average order value (AOV) | Revenue / delivered orders | R$ 137.00 | How much a customer spends per order; a lever alongside order count |
| On-time delivery rate | Delivered orders that arrived on or before the estimated date / delivered orders with a delivery date | 93.2% | The promise made to the customer at checkout |
| Average review score | Mean of review scores (1 to 5) across orders with a review | 4.09 | Overall customer satisfaction |
| Bad review rate | Reviews of 1 or 2 stars / all reviews | 14.6% | The share of clearly unhappy customers |
| Repeat customer rate | Customers with 2 or more delivered orders / customers with at least 1 delivered order | 3.0% | Loyalty; repeat customers are cheaper to win than new ones |
| Cancelled / unavailable rate | Orders with status `canceled` or `unavailable` / all orders | 1.2% | Lost sales before delivery |

## Notes

* A customer is a real person (`customer_unique_id`). Olist gives every order a new `customer_id`, so counting `customer_id` would make every customer look new.
* An order is "late" when the delivery date is after the estimated delivery date shown to the customer at purchase. Days are compared at the date level, so an order delivered on the estimated day counts as on time.
* Orders that were never delivered have no delivery time and are left out of on-time and delivery-days measures.
