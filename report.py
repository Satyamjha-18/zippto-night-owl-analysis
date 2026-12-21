import duckdb,re
exec(open('run.py').read().split('for block')[0])
f=lambda s:con.execute(s).fetchone()[0]
raw=f("select count(*) from stg"); dd=f("select count(*) from dedup")
test=f("select count(*) from dedup where is_test")
ref=f("select count(*) from dedup where status='REFUNDED' and not is_test")
can=f("select count(*) from dedup where status='CANCELLED' and not is_test")
fin=f("select count(*) from orders"); city=f("select count(*) from stg join read_csv('data/orders.csv') o using(order_id,source_system,status) where stg.city<>o.city") if False else f("select count(*) from read_csv('data/orders.csv') where city not in ('Bengaluru','Mumbai','Gurugram','Hyderabad')")
assert dd-test-ref-can==fin
log=f"""# Data cleaning log
| Issue | Rows affected | Fix |
|---|---|---|
| Duplicate orders (same order_id + status, logged by app and legacy_pos) | {raw-dd} removed | kept one row |
| UTC timestamps (legacy_pos) | {f("select count(*) from stg where source_system='legacy_pos'")} raw rows | +5h30m to IST |
| City spellings (Bombay, BLR, Gurgaon, Hyd, case, spaces) | {city} raw rows | mapped to 4 cities |
| Test orders | {test} (after dedup) | removed |
| Refund rows (negative, ID ends in -R) | {ref} | linked to parent order, kept as `refund` column |
| Cancelled orders | {can} | removed |

Rows: {raw} raw -> {dd} after dedup -> {fin} clean delivered orders.
"""
open('CLEANING.md','w').write(log); print(log)
out="# The 12 answers\n"
for b in re.split(r'(?=^-- Q)',open('sql/02_questions.sql').read(),flags=re.M):
    if b.strip():
        out+=f"\n## {b.split()[1]}\n\n```\n{con.execute(b).df().to_string(index=False)}\n```\n\n```sql\n{b.strip()}\n```\n"
open('ANSWERS.md','w').write(out)
