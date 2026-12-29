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

print('\nQ18 на полном Bronze')
with open('results/q18_bench.csv') as f:
    data = list(csv.DictReader(f))
assert len(data) == 16 and len({r['q18_id'] for r in data}) == 16
for r in data:
    assert int(r['rows']) == 57
    assert sum(int(r[t+'_bytes']) for t in ('customer','orders','lineitem')) == int(r['bronze_bytes'])
for fmt in ['PARQUET', 'ORC']:
    for codec in ['GZIP', 'ZSTD']:
        sub = [r for r in data if r['format'] == fmt and r['codec'] == codec]
        assert [r['round'] for r in sub] == list('0123')
        averages = [statistics.mean(float(r[k]) for r in sub[1:])
                    for k in ('q18_s', 'bronze_bytes', 'write_s')]
        seconds, size, write = averages
        print(f'| {fmt} | {codec} | {seconds:.4f} | {size/1e6:.3f} | {write:.4f} |')
