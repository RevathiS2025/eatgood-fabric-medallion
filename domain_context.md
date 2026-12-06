# Domain context

Source: voice note from the two founders, and one founder's reply to our questions. Only what they said is written here. Anything unclear is a question at the end.

## The business
- Finance cares about delivered orders only.
- Cancelled orders earn nothing, so they are not counted.
- Swiggy and Zomato take a commission. That is a different conversation and not part of this report.

## Orders
- The app sends an order when the customer places it.
- The app sends it again if anything changes, for example if it is cancelled later.
- So the same order shows up several times, and the latest one is the real one.
- The latest copy is the one with the newest `_loaded_at`.
- Two copies of the same order never have the same `_loaded_at`.
- Sometimes the network drops and the app sends the exact same thing twice. This is known.
- Orders sometimes arrive late, a day or two later.
- `_loaded_at` is when the order hit the database.
- The business date is when the customer actually ordered. It is different from `_loaded_at`.
- Always report on the business date, never on the date part of the order time.

## Money
- Everything in the system is in paise.
- Finance wants rupees: divide by 100.
- Revenue for this report is food sales.
- Food sales = the sum of the line amounts of delivered orders, before any discount.
- Food sales is not what the customer paid. What the customer paid also has the delivery fee, the platform fee and packing, and none of that is food.
- The platform fee is 7 rupees. Packing is 15 rupees. Together that is 22 rupees on every order.
- Some orders also have a small order fee of 35 rupees.
- Some orders have a tip.
- None of these fees or tips is food sales.
- Discounts are split between Eat Good and the channel. That is for the margin report, not this one.
- A line with no amount is junk.
- A line with quantity zero or negative is junk.
- Junk lines are not deleted. They are kept aside, with the reason they were thrown out.
- Finance audits the kept-aside lines.

## Kitchens
- The kitchens list is a spreadsheet, and people type the city by hand.
- So the city comes in many spellings, for example Bombay and BLR.
- The proper city names are the four in the cities table.
- Reports must show only those four cities.
- Kitchens close at 2 AM.
- An order placed at 1 AM belongs to the day before.

## Menu
- Items are taken off the menu now and then.
- Old orders still point to those items.
- That money still counts, so those order lines are not dropped.
- An item that is no longer on the menu is shown as "Unknown item", and its money is kept.

## Open questions
1. A late order lands in a day that was already reported. Is that day restated?
2. When a line is junk, does the rest of its order still count? The order total (`food_value_paise`) will no longer match its lines.
3. Are cancelled orders just left out, or also kept aside like junk lines? The note says only "don't count them".
4. Which spelling maps to which city? The note names Bombay and BLR. The data also has Bangalore, HYD and others. What happens to a spelling that fits none of the four?
5. "Divide by a hundred" is said about paise. Does it apply only to columns ending in `_paise`? The menu price is already in rupees (`price_rupees`).
6. In 59% of order lines the unit price is not the menu price (450,213 lines are exactly 1.18 times it, 60,791 are at other ratios). What explains this, and does food sales use the price charged on the line?
