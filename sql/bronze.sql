CREATE OR REPLACE TABLE ice.{schema}.{table}
WITH (format='{fmt}') AS SELECT * FROM tpch.sf1.{table}
