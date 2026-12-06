# Finance reconciliation

Finance sent month-wise numbers from their own books (delivered orders, food sales before discount). We compared them with `sm_eatgood_sales`.

| Month | Finance revenue (₹) | Model revenue (₹) | Finance orders | Model orders | Gap |
|---|---|---|---|---|---|
| Aug 2026 | 54,791,210.58 | 54,791,210.58 | 111,765 | 111,719 | 46 |
| Sep 2026 | 54,544,442.74 | 54,544,442.74 | 108,789 | 108,735 | 54 |
| Oct 2026 | 55,191,499.08 | 55,191,499.08 | 110,460 | 110,406 | 54 |
| Nov 2026 (1–7) | 13,629,985.98 | 13,629,985.98 | 27,306 | 27,291 | 15 |
| **Total** | **178,157,138.38** | **178,157,138.38** | **358,320** | **358,151** | **169** |

**Revenue matches to the paisa. Orders differ by 169.**
Finance counts every delivered order (latest copy of each order, by business date). The model counts only delivered orders that keep at least one good line. 169 delivered orders have only junk lines (no amount, or quantity zero or negative), so their lines are kept aside in `silver_rejects` and the orders leave `fact_sales`. They carry no food sales, so revenue is unaffected.

Open decision (question 2 in `domain_context.md`): should an order whose lines are all junk still count as a delivered order?
