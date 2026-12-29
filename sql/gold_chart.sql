SELECT CAST(orderkey AS varchar) AS order_id, totalprice
FROM ice.gold.q18
ORDER BY totalprice DESC, orderdate
LIMIT 10
