USE blinkit_ops;

-- Part A: Self-check
SELECT COUNT(*) AS clusters FROM clusters;
SELECT COUNT(*) AS dark_stores FROM dark_stores;
SELECT COUNT(*) AS categories FROM categories;
SELECT COUNT(*) AS orders FROM orders;
SELECT SUM(delivery_minutes) AS sum_delivery_minutes, SUM(order_value_inr) AS sum_order_value_inr FROM orders;

-- A4a
SELECT COUNT(*) AS missing_store_orders FROM orders o LEFT JOIN dark_stores ds ON o.store_id=ds.store_id WHERE ds.store_id IS NULL;

-- A4b
SELECT ds.store_id, ds.store_name, COUNT(o.order_id) AS order_count FROM dark_stores ds LEFT JOIN orders o ON ds.store_id=o.store_id GROUP BY ds.store_id, ds.store_name ORDER BY order_count ASC, ds.store_id;

-- A4c
SELECT ds.store_id, ds.store_name, COUNT(*) AS joined_rows, COUNT(o.order_id) AS actual_orders FROM dark_stores ds LEFT JOIN orders o ON ds.store_id=o.store_id GROUP BY ds.store_id, ds.store_name ORDER BY actual_orders ASC, ds.store_id;

-- A5 (run as a transaction; final count must return to 4947)
START TRANSACTION;
SELECT COUNT(*) AS store16_week8_orders FROM orders WHERE store_id=16 AND order_week=8;
DELETE FROM orders WHERE store_id=16 AND order_week=8;
SELECT COUNT(*) AS orders_after_delete FROM orders;
ROLLBACK;
SELECT COUNT(*) AS orders_after_rollback FROM orders;

-- C1
SELECT c.city, COUNT(*) AS orders, ROUND(100.0*SUM(o.within_10_min)/COUNT(*),1) AS compliance_pct, ROUND(AVG(o.delivery_minutes),2) AS avg_delivery_minutes FROM orders o JOIN dark_stores ds ON o.store_id=ds.store_id JOIN clusters c ON ds.cluster_id=c.cluster_id GROUP BY c.city ORDER BY c.city;

-- C2
SELECT o.order_hour, COUNT(*) AS orders, ROUND(100.0*SUM(o.within_10_min)/COUNT(*),1) AS compliance_pct, ROUND(AVG(o.delivery_minutes),2) AS avg_delivery_minutes FROM orders o GROUP BY o.order_hour ORDER BY o.order_hour;

-- C3
SELECT c.cluster_name, c.city, COUNT(*) AS orders, ROUND(100.0*SUM(o.within_10_min)/COUNT(*),1) AS compliance_pct, ROUND(AVG(o.delivery_minutes),2) AS avg_delivery_minutes FROM orders o JOIN dark_stores ds ON o.store_id=ds.store_id JOIN clusters c ON ds.cluster_id=c.cluster_id GROUP BY c.cluster_id,c.cluster_name,c.city ORDER BY compliance_pct ASC;

-- C4
SELECT cat.category_name, COUNT(*) AS orders, ROUND(100.0*SUM(o.within_10_min)/COUNT(*),1) AS compliance_pct, ROUND(AVG(o.delivery_minutes),2) AS avg_delivery_minutes FROM orders o JOIN categories cat ON o.category_id=cat.category_id GROUP BY cat.category_id,cat.category_name ORDER BY compliance_pct ASC;

-- C5
WITH cell_stats AS (SELECT c.cluster_name,o.day_part,COUNT(*) AS orders,ROUND(100.0*SUM(o.within_10_min)/COUNT(*),1) AS compliance_pct FROM orders o JOIN dark_stores ds ON o.store_id=ds.store_id JOIN clusters c ON ds.cluster_id=c.cluster_id GROUP BY c.cluster_name,o.day_part HAVING COUNT(*)>=100), ranked AS (SELECT cell_stats.*,RANK() OVER (ORDER BY compliance_pct ASC) AS rnk FROM cell_stats) SELECT cluster_name,day_part,orders,compliance_pct,rnk FROM ranked WHERE rnk<=3 ORDER BY rnk;

-- C6
WITH cluster_stats AS (SELECT c.city,c.cluster_name,COUNT(*) AS orders,ROUND(100.0*SUM(o.within_10_min)/COUNT(*),1) AS compliance_pct FROM orders o JOIN dark_stores ds ON o.store_id=ds.store_id JOIN clusters c ON ds.cluster_id=c.cluster_id GROUP BY c.city,c.cluster_id,c.cluster_name), ranked AS (SELECT cluster_stats.*,RANK() OVER(PARTITION BY city ORDER BY compliance_pct ASC) AS rnk FROM cluster_stats) SELECT city,cluster_name,orders,compliance_pct FROM ranked WHERE rnk=1 ORDER BY city;

-- C7
WITH store_stats AS (SELECT ds.store_id,ds.store_name,COUNT(o.order_id) AS orders,ROUND(100.0*SUM(o.within_10_min)/COUNT(o.order_id),1) AS compliance_pct FROM dark_stores ds JOIN orders o ON ds.store_id=o.store_id GROUP BY ds.store_id,ds.store_name) SELECT * FROM store_stats WHERE compliance_pct < (SELECT 100.0*SUM(within_10_min)/COUNT(*)-20 FROM orders) ORDER BY compliance_pct;

-- C8
SELECT c.city,o.order_week,COUNT(*) AS orders,ROUND(100.0*SUM(o.within_10_min)/COUNT(*),1) AS compliance_pct FROM orders o JOIN dark_stores ds ON o.store_id=ds.store_id JOIN clusters c ON ds.cluster_id=c.cluster_id GROUP BY c.city,o.order_week ORDER BY c.city,o.order_week;

-- C9
SELECT c.cluster_name,o.day_part,COUNT(*) AS late_orders,SUM(o.order_value_inr) AS late_order_value_inr FROM orders o JOIN dark_stores ds ON o.store_id=ds.store_id JOIN clusters c ON ds.cluster_id=c.cluster_id WHERE o.delivery_minutes>10 GROUP BY c.cluster_name,o.day_part ORDER BY late_orders DESC LIMIT 3;

-- C9b
SELECT COUNT(*) AS total_late_orders FROM orders WHERE delivery_minutes>10;

-- C10a
SELECT COUNT(*) AS total_rows,COUNT(DISTINCT order_id) AS distinct_order_id,COUNT(DISTINCT store_id) AS distinct_store_id,COUNT(DISTINCT category_id) AS distinct_category_id,COUNT(DISTINCT order_hour) AS distinct_order_hour,COUNT(DISTINCT day_part) AS distinct_day_part FROM orders;

-- C10b
CREATE INDEX idx_orders_store_hour ON orders(store_id,order_hour);
SHOW INDEX FROM orders WHERE Key_name='idx_orders_store_hour';

-- D1-H2
SELECT CASE WHEN cat.category_name='Fresh Produce' THEN 'Fresh Produce' ELSE 'All other categories' END AS product_group,COUNT(*) AS orders,ROUND(100.0*SUM(o.within_10_min)/COUNT(*),1) AS compliance_pct FROM orders o JOIN dark_stores ds ON o.store_id=ds.store_id JOIN clusters c ON ds.cluster_id=c.cluster_id JOIN categories cat ON o.category_id=cat.category_id WHERE NOT(c.cluster_name='Koramangala-HSR' AND o.day_part='Afternoon') GROUP BY product_group ORDER BY product_group;
