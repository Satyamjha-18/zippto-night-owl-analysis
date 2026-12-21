-- Q1
SELECT count(*) AS delivered_orders FROM orders;
-- Q2
SELECT city, round(sum(gmv-refund),2) AS net_gmv FROM orders WHERE since_launch GROUP BY 1 ORDER BY 2 DESC;
-- Q3
SELECT round(100.0*avg(is_night::INT),2) AS night_share_pct FROM orders WHERE since_launch;
-- Q4
SELECT is_night, round(avg(gmv),2) AS aov FROM orders WHERE since_launch GROUP BY 1 ORDER BY 1;
-- Q5
SELECT is_night, round(100.0*avg((delivered_minutes<=promised_minutes)::INT),2) AS on_time_pct FROM orders WHERE since_launch GROUP BY 1 ORDER BY 1;
-- Q6
SELECT is_night, round((sum(margin_pre_store) - CASE WHEN is_night THEN (SELECT sum(cost) FROM store_nights) ELSE 0 END)/count(*),2) AS cm_per_order,
 round(sum(margin_pre_store)/count(*),2) AS cm_before_store_cost
FROM econ WHERE since_launch GROUP BY 1 ORDER BY 1;
-- Q7
SELECT e.city, round((sum(margin_pre_store)-any_value(s.c))/count(*),2) AS night_cm_per_order
FROM econ e JOIN (SELECT city,sum(cost) c FROM store_nights GROUP BY 1) s ON s.city=e.city
WHERE since_launch AND is_night GROUP BY 1 ORDER BY 2;
-- Q8
SELECT round(100.0*avg((n>=2)::INT),2) AS night_repeat_pct, count(*) AS night_customers
FROM (SELECT customer_id,count(*) n FROM orders WHERE since_launch AND is_night GROUP BY 1);
-- Q9
SELECT is_night, round(100*sum(refund)/sum(gmv),3) AS refund_rate_pct FROM orders WHERE since_launch GROUP BY 1 ORDER BY 1;
-- Q10
SELECT (SELECT count(*) FROM stg)-(SELECT count(*) FROM dedup) AS duplicate_rows_removed;
-- Q11
SELECT count(*) AS utc_raw_rows FROM stg WHERE source_system='legacy_pos';
-- Q12
WITH u AS (SELECT e.experiment_group g, e.customer_id, count(o.order_id) n
 FROM read_csv('data/experiment_assignment.csv') e
 LEFT JOIN orders o ON o.customer_id=e.customer_id AND o.is_night AND o.since_launch GROUP BY 1,2),
a AS (SELECT g, avg(n) v, count(*) users FROM u GROUP BY 1)
SELECT f.v AS free_delivery, c.v AS control, round(100*(f.v/c.v-1),2) AS lift_pct, f.users AS free_users, c.users AS control_users
FROM a f, a c WHERE f.g='free_delivery' AND c.g='control';
