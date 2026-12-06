# Data dictionary: data/eatgood_drop1.db

Read with Python `sqlite3` (read-only). 6 tables, no views, no declared foreign keys.
Types are the SQLite declared types. Money in `*_paise` columns is in paise (1 rupee = 100 paise).
A `?` means the meaning is not visible in the data and is a guess to confirm.

| Table | Rows |
|---|---|
| channels | 3 |
| cities | 4 |
| kitchens | 75 |
| menu_items | 399 |
| orders | 343,986 |
| order_lines | 864,535 |

## channels (3 rows)
One row = one sales channel (app, swiggy, zomato).

| Column | Type | Note |
|---|---|---|
| channel_id | INTEGER (PK) | 1, 2, 3 |
| channel_name | TEXT | app, swiggy, zomato |
| commission_pct | REAL | 0.0, 0.21, 0.22. Looks like a fraction, not a percent; share of the order the channel keeps? |

## cities (4 rows)
One row = one city.

| Column | Type | Note |
|---|---|---|
| city_id | INTEGER (PK) | 1, 4, 5, 6 (gaps) |
| city_name | TEXT | Mumbai, Bengaluru, Chennai, Hyderabad |
| region | TEXT | West (Mumbai), South (the other three) |

## kitchens (75 rows)
One row = one cloud kitchen.

| Column | Type | Note |
|---|---|---|
| kitchen_id | INTEGER (PK) | 1000 to 1177, unique, not continuous |
| city | TEXT | Messy: 12 spellings of 4 cities (BLR, Bangalore, Bengaluru, `bangalore ` with a trailing space, Bombay, Mumbai, mumbai, HYD, Hyderabad, hyderabad, Chennai, `chennai `). No link to `cities.city_id`. |
| location_type | TEXT | business_district, dense_residential, emerging, it_corridor, student, suburban |
| capacity_tier | TEXT | small, standard, large |
| opened_date | TEXT | `YYYY-MM-DD`, 2023-04-01 to 2026-07-20 |
| serves_fresh | INTEGER | 0 or 1; 22 kitchens have 1. Probably means it serves the `fresh` menu line? |

## menu_items (399 rows)
One row = one dish on the menu.

| Column | Type | Note |
|---|---|---|
| item_id | INTEGER (PK) | 5000 to 5399, but 399 rows: item 5216 is missing |
| item_name | TEXT | Unique |
| menu_line | TEXT | core (247) or fresh (152) |
| category | TEXT | biryani, breads, desserts, indo_chinese, north_indian, protein_bowl, salad, smoothie, soup, wrap |
| price_rupees | REAL | 59.0 to 359.0, in rupees (not paise) |
| is_veg | INTEGER | 1 = veg (236), 0 = non-veg (163), by the item names? |

## orders (343,986 rows)
One row = one customer order, with its money totals. Some orders appear twice (see below).

| Column | Type | Note |
|---|---|---|
| order_id | INTEGER | 342,616 distinct. **1,370 order_ids appear twice**, identical except `_loaded_at`. No primary key declared. |
| business_date | TEXT | `YYYY-MM-DD 00:00:00`, 2026-08-01 to 2026-10-31 |
| order_ts | TEXT | `YYYY-MM-DD HH:MM:SS`. For 15,336 orders its date differs from `business_date` (e.g. order at 00:11 on 08-02 has business_date 08-01), so `business_date` seems to be a trading day that runs past midnight? |
| customer_id | INTEGER | 118,544 distinct, no customers table in this file |
| kitchen_id | INTEGER | Matches `kitchens.kitchen_id` for every row |
| channel_id | INTEGER | Matches `channels.channel_id` for every row |
| order_status | TEXT | delivered (331,298) or cancelled (12,688) |
| food_value_paise | INTEGER | Price of the food before discount. Equals the sum of the order's `line_amount_paise` for most orders, but differs for 1,035 order rows (cause not seen). |
| discount_paise | INTEGER | 0 to 726,255; non-zero on about a third of orders |
| delivery_fee_paise | INTEGER | 0 to 7,600 |
| customer_outlay_paise | INTEGER | What the customer paid. Always `food_value - discount + delivery_fee` plus an extra amount that is a multiple of 1,000 paise (most often 2,200 or 5,700). What that extra is (tax? packaging?) is not visible ? |
| _loaded_at | TEXT | `YYYY-MM-DD HH:MM:SS`, 0.05 to 151 hours after `order_ts`. When the row reached this file; load stamp, not business data. |

## order_lines (864,535 rows)
One row = one dish line inside an order.

| Column | Type | Note |
|---|---|---|
| order_id | INTEGER | Matches an order for every row; every order has at least one line |
| item_id | INTEGER | 400 distinct. **Item 5216 (3,290 lines) is not in `menu_items`.** |
| quantity | INTEGER | Mostly 1 (849,408) or 2. Has 284 **negative** values (-1, -2): returns or corrections? |
| unit_price_paise | INTEGER | Price charged per unit. Equals menu price x 100 on about 350k lines and 1.18x that on about 450k lines; the reason is not visible ? |
| line_amount_paise | INTEGER | `quantity x unit_price_paise` on every row where present. **871 rows are NULL.** |
| _loaded_at | TEXT | `YYYY-MM-DD HH:MM:SS`, load stamp, same idea as in `orders` |

## Joins seen in the data
- `order_lines.order_id` -> `orders.order_id` (use after removing the duplicate orders)
- `orders.kitchen_id` -> `kitchens.kitchen_id`
- `orders.channel_id` -> `channels.channel_id`
- `order_lines.item_id` -> `menu_items.item_id` (item 5216 is missing)
- `kitchens.city` -> `cities.city_name` only after cleaning the spellings
