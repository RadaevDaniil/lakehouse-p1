"""Полные копии Bronze из SF1. Круг 0 служит прогревом."""
from run import build, q, query, save, size, sql

reference, seconds, query_id = query(sql('q18'))
save('q18_source', 'query_id seconds rows', [[query_id, seconds, len(reference)]])
assert reference == q('SELECT * FROM ice.gold.q18 ORDER BY totalprice DESC,orderdate')
cases = [('PARQUET','GZIP'), ('ORC','ZSTD'), ('PARQUET','ZSTD'), ('ORC','GZIP')]
tables = ['customer', 'orders', 'lineitem']
header = 'round format codec customer_bytes orders_bytes lineitem_bytes bronze_bytes write_s q18_s rows q18_id customer_id orders_id lineitem_id'
rows = []
for i in range(4):
    for fmt, codec in cases[i:] + cases[:i]:
        schema = f'bronze_{fmt}_{codec}'.lower()
        q('CREATE SCHEMA IF NOT EXISTS ice.' + schema)
        writes = [build(schema, t, fmt, codec) for t in tables]
        sizes = [size(schema + '.' + t)[1] for t in tables]
        result, elapsed, ident = query(sql('q18').replace('tpch.sf1.', f'ice.{schema}.'))
        assert result == reference, ident
        rows.append([i, fmt, codec, *sizes, sum(sizes), round(sum(w[1] for w in writes), 4),
                     elapsed, len(result), ident, *(w[2] for w in writes)])
        save('q18_bench', header, rows)
        print(*rows[-1][:10], flush=True)
