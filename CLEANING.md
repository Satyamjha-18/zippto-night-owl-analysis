# Data cleaning log
| Issue | Rows affected | Fix |
|---|---|---|
| Duplicate orders (same order_id + status, logged by app and legacy_pos) | 3702 removed | kept one row |
| UTC timestamps (legacy_pos) | 102224 raw rows | +5h30m to IST |
| City spellings (Bombay, BLR, Gurgaon, Hyd, case, spaces) | 102359 raw rows | mapped to 4 cities |
| Test orders | 900 (after dedup) | removed |
| Refund rows (negative, ID ends in -R) | 10005 | linked to parent order, kept as `refund` column |
| Cancelled orders | 8661 | removed |

Rows: 340249 raw -> 336547 after dedup -> 316981 clean delivered orders.
