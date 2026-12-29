import csv,statistics
with open('results/bench.csv') as f:
    data=list(csv.DictReader(f))
assert len(data)==16 and all(int(r['rows'])==6001215 for r in data)
for fmt in ['PARQUET','ORC']:
    for codec in ['GZIP','ZSTD']:
        sub=[r for r in data if r['format']==fmt and r['codec']==codec]
        assert [r['round'] for r in sub]==list('0123')
        def mean(key):
            return statistics.mean(float(r[key]) for r in sub[1:])
        print(f"| {fmt} | {codec} | {mean('bytes')/1e6:.3f} | {mean('write_s'):.4f} | {mean('read_s'):.4f} |")
