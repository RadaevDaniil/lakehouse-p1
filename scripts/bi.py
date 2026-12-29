from bootstrap import api,env,wait
from run import save,sql
base='http://127.0.0.1:13000/api/'
props=wait(lambda:api(base+'session/properties'))
token=props.get('setup-token') if not props.get('has-user-setup') else None
email='student@example.org'
if token:
    api(base+'setup',{'token':token,'user':{'first_name':'Даниил','last_name':'Радаев',
        'email':email,'password':env['MB']},'prefs':{'site_name':'Lakehouse Q18','allow_tracking':False}})
session=api(base+'session',{'username':email,'password':env['MB']})
def mb(path,body=None):
    return api(base+path,body,{'X-Metabase-Session':session['id']})
engines=mb('session/properties')['engines']
print(list(engines),flush=True)
engine=next(k for k in ['trino','starburst','presto-jdbc'] if k in engines)
print([d['name'] for d in engines[engine]['details-fields']],flush=True)
db=next((x for x in mb('database')['data'] if x['name']=='Bronze'),None)
if not db:
    db=mb('database',{'name':'Bronze','engine':engine,'details':{
        'host':'trino','port':8080,'catalog':'ice','user':'metabase','ssl':False}})
ds={'database':db['id'],'type':'native','native':{'query':sql('read').format(schema='bronze')}}
res=mb('dataset',ds)
if res.get('status')!='completed':raise ValueError(res.get('error'))
save('metabase','returnflag linestatus quantity revenue lines',res['data']['rows'])
name='Bronze — позиции по статусу'
card=next((x for x in mb('card') if x['name']==name),None)
if not card:
    card=mb('card',{'name':name,'display':'table','dataset_query':ds,'visualization_settings':{}})
print('http://localhost:13000/question/'+str(card['id']))
