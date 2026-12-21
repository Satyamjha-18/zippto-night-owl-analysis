-- raw -> IST, one city spelling
CREATE OR REPLACE TABLE stg AS
SELECT * REPLACE (
  CASE lower(trim(city)) WHEN 'bombay' THEN 'Mumbai' WHEN 'mumbai' THEN 'Mumbai'
    WHEN 'bangalore' THEN 'Bengaluru' WHEN 'blr' THEN 'Bengaluru' WHEN 'bengaluru' THEN 'Bengaluru'
    WHEN 'gurgaon' THEN 'Gurugram' WHEN 'gurugram' THEN 'Gurugram'
    WHEN 'hyd' THEN 'Hyderabad' WHEN 'hyderabad' THEN 'Hyderabad' END AS city),
  CASE WHEN source_system='legacy_pos'
    THEN strptime(created_at,'%Y-%m-%dT%H:%M:%SZ') + INTERVAL '330 minutes'
    ELSE strptime(created_at,'%Y-%m-%d %H:%M:%S') END AS ts_ist
FROM read_csv('data/orders.csv', header=true, types={'created_at':'VARCHAR'});

-- same order_id + status = same order logged twice
CREATE OR REPLACE TABLE dedup AS
SELECT * FROM stg QUALIFY row_number() OVER (PARTITION BY order_id,status ORDER BY source_system,created_at)=1;

CREATE OR REPLACE TABLE refunds AS
SELECT regexp_replace(order_id,'-R$','') AS order_id, sum(-gmv) AS refund
FROM dedup WHERE status='REFUNDED' AND NOT is_test GROUP BY 1;

-- final table: delivered, non-test, one row per order
CREATE OR REPLACE TABLE orders AS
SELECT d.*, coalesce(r.refund,0) AS refund,
  hour(ts_ist)<4 AS is_night, ts_ist>=TIMESTAMP '2026-09-28' AS since_launch
FROM dedup d LEFT JOIN refunds r USING(order_id)
WHERE d.status='DELIVERED' AND NOT d.is_test;

-- night store cost: every night-enabled store x every night since launch
CREATE OR REPLACE TABLE store_nights AS
SELECT s.store_id, s.city, n.d::DATE AS night, 2300.0 AS cost
FROM read_csv('data/stores.csv') s,
 (SELECT unnest(generate_series(TIMESTAMP '2026-09-28', (SELECT date_trunc('day',max(ts_ist)) FROM orders), INTERVAL 1 DAY)) d) n
WHERE s.night_enabled;

-- order margin before store cost
CREATE OR REPLACE TABLE econ AS
SELECT o.*, 0.22*(gmv-discount)+delivery_fee - c.rider_cost_per_order - 7.0 AS margin_pre_store
FROM orders o JOIN read_csv('data/cost_rider_by_hour.csv') c ON c.hour=hour(o.ts_ist);
