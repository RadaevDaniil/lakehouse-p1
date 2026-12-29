SELECT returnflag,linestatus,sum(quantity),sum(extendedprice*(1-discount)),count(*)
FROM ice.{schema}.lineitem GROUP BY returnflag,linestatus ORDER BY 1,2
