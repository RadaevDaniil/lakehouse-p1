import csv,json,time,urllib.request as u,sys
from pathlib import Path
from bootstrap import wait
out=Path('results')
def sql(name):
    return Path('sql',name+'.sql').read_text().strip()

def query(statement,codec='ZSTD'):
    req=u.Request('http://127.0.0.1:18080/v1/statement',statement.encode(),
                  {'X-Trino-User':'radaev','X-Trino-Source':'p1','X-Trino-Session':'ice.compression_codec='+codec})
    rows=[]
    start=time.perf_counter()
    while True:
        with u.urlopen(req,timeout=300) as f:
            res=json.load(f)
        if 'error' in res:
            raise RuntimeError(statement,res['error']['message'])
        rows.extend(res.get('data',[]))
        if 'nextUri' not in res:
            return rows,round(time.perf_counter()-start,4),res['id']
        req=res['nextUri']

def q(s):return query(s)[0]
def save(name,header,rows):
    with (out/(name+'.csv')).open('w',newline='') as f:
        csv.writer(f).writerows([header.split(),*rows])

def size(table):
    return q(f"""SELECT count(*),sum(file_size_in_bytes) FROM ice.{table.split('.')[0]}."{table.split('.')[1]}$files" WHERE content=0""")[0]

def build(schema,table,fmt='PARQUET',codec='ZSTD'):
    return query(sql('bronze').format(**locals()),codec)

def layers():
    for s in ['bronze','silver','gold']:
        q('CREATE SCHEMA IF NOT EXISTS ice.'+s)
    tables=['customer','orders','lineitem']
    for t in tables:
        print(t,build('bronze',t),flush=True)
    for s in sql('layers').split(';'):
        if s.strip():q(s)
    rows=[]
    for t in ['bronze.'+x for x in tables]+['silver.large_orders','gold.q18']:
        full='ice.'+t
        ddl=q('SHOW CREATE TABLE '+full)[0][0]
        print(ddl,flush=True)
        rows.append([t,q('SELECT count(*) FROM '+full)[0][0],*size(t),
                     ', '.join(a+' '+b for a,b,*_ in q('DESCRIBE '+full))])
    save('tables','table rows files bytes columns',rows)
    diff=q(f"""WITH ref AS ({sql('q18')}), g AS (SELECT * FROM ice.gold.q18)
    SELECT (SELECT count(*) FROM (TABLE ref EXCEPT ALL TABLE g)),
           (SELECT count(*) FROM (TABLE g EXCEPT ALL TABLE ref))""")
    save('check','missing extra',diff)
    assert diff==[[0,0]],diff
    save('gold','name custkey orderkey orderdate totalprice total_quantity',
         q('SELECT * FROM ice.gold.q18 ORDER BY totalprice DESC,orderdate'))

def bench():
    cases=[('PARQUET','GZIP'),('ORC','ZSTD'),('PARQUET','ZSTD'),('ORC','GZIP')]
    rows=[]
    for i in range(4):
        for fmt,codec in cases[i:]+cases[:i]:
            schema='bench_'+fmt.lower()+'_'+codec.lower()
            q('CREATE SCHEMA IF NOT EXISTS ice.'+schema)
            data,w,wid=build(schema,'lineitem',fmt,codec)
            files,b=size(schema+'.lineitem')
            agg,r,rid=query(sql('read').format(schema=schema))
            print(i,fmt,codec,b,w,r,flush=True)
            rows.append([i,fmt,codec,files,b,w,r,wid,rid,sum(a[-1] for a in agg)])
            save('bench','round format codec files bytes write_s read_s write_id read_id rows',rows)

def history():
    t='ice.silver.large_orders'
    q(f'ALTER TABLE {t} ADD COLUMN IF NOT EXISTS verified boolean')
    snap=q('SELECT snapshot_id FROM ice.silver."large_orders$refs" WHERE name=\'main\' ')[0][0]
    script=sql('history').format(snap=snap)
    (out/'history.sql').write_text(script)
    rows=[]
    for s in script.split(';'):
        if s.strip():
            result=q(s)
            if s.strip().startswith('SELECT'):rows.extend(result)
    save('history','stage rows quantity',rows)
    assert rows[0][2]>0 and rows[1][1:]==rows[2][1:] and rows[0][2]-rows[2][2]==rows[0][1]
    assert q('SELECT snapshot_id FROM ice.silver."large_orders$refs" WHERE name=\'main\' ')[0][0]==snap

if __name__=='__main__':
    wait(lambda:q('SELECT 1'))
    for mode in sys.argv[1:] or ['layers','history','bench']:
        {'layers':layers,'history':history,'bench':bench}[mode]()
