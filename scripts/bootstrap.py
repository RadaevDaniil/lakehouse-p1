import json,time,urllib.request as u,urllib.error
env=dict(x.strip().split('=',1) for x in open('.env'))
def api(url,data=None,headers=None,method=None):
    req=u.Request(url,json.dumps(data).encode() if data is not None else None,
                  {'Content-Type':'application/json',**(headers or {})},method=method)
    try:
        with u.urlopen(req,timeout=60) as f:
            return json.loads(f.read() or 'null')
    except urllib.error.HTTPError as e:
        raise RuntimeError(e.code,e.read().decode()) from e

def wait(fn):
    for i in range(90):
        try:return fn()
        except Exception:
            if i==89:raise
            time.sleep(2)

if __name__=='__main__':
    base='http://127.0.0.1:18181/management/v1/'
    info=wait(lambda:api(base+'info'))
    if not info['bootstrapped']:
        api(base+'bootstrap',{'accept-terms-of-use':True})
    if not any(w['name']=='lab' for w in api(base+'warehouse')['warehouses']):
        wait(lambda:api(base+'warehouse',{'warehouse-name':'lab',
            'project-id':'00000000-0000-0000-0000-000000000000',
            'storage-profile':{'type':'s3','bucket':'lakehouse','endpoint':'http://minio:9000',
             'region':'us-east-1','path-style-access':True,'flavor':'minio','sts-enabled':False},
            'storage-credential':{'type':'s3','credential-type':'access-key',
             'aws-access-key-id':'lakeadmin','aws-secret-access-key':env['S3']}}))
