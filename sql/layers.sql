CREATE OR REPLACE TABLE ice.silver.large_orders
WITH (format='PARQUET') AS
WITH qty AS (
 SELECT orderkey,sum(quantity) total_quantity FROM ice.bronze.lineitem
 GROUP BY orderkey HAVING sum(quantity)>300
)
SELECT c.name,c.custkey,o.orderkey,o.orderdate,o.totalprice,q.total_quantity
FROM qty q JOIN ice.bronze.orders o ON q.orderkey=o.orderkey
JOIN ice.bronze.customer c ON c.custkey=o.custkey;

CREATE OR REPLACE TABLE ice.gold.q18
WITH (format='PARQUET') AS
SELECT * FROM ice.silver.large_orders ORDER BY totalprice DESC,orderdate LIMIT 100;
