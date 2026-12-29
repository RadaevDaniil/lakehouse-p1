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
engine=next(k for k in ['trino','starburst','presto-jdbc'] if k in engines)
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

# Два сохранённых вопроса используют то же подключение Trino.
def gold_card(title, statement, display, settings):
    existing = next((c for c in mb('card') if c['name'] == title), None)
    if existing is None:
        existing = mb('card', {
            'name': title, 'display': display, 'visualization_settings': settings,
            'dataset_query': {**ds, 'native': {'query': statement}}
        })
    result = mb(f"card/{existing['id']}/query", {'parameters': []})
    if result['status'] != 'completed':
        raise ValueError(result.get('error'))
    return existing['id'], result['data']['rows']

chart, top = gold_card('Q18 — 10 самых дорогих заказов', sql('gold_chart'), 'bar',
                       {'graph.dimensions': ['order_id'], 'graph.metrics': ['totalprice']})
table, orders = gold_card('Q18 — все крупные заказы',
    'SELECT * FROM ice.gold.q18 ORDER BY totalprice DESC, orderdate', 'table', {})
assert top == [[str(row[2]), row[4]] for row in orders[:10]]
save('metabase_gold', 'order_id totalprice', top)
title = 'Gold · TPC-H Q18'
dash = next((d for d in mb('dashboard') if d['name'] == title), None)
if not dash:
    dash = mb('dashboard', {'name': title})
path = 'dashboard/' + str(dash['id'])
cards = mb(path)['dashcards']
if not cards:
    items = [{'id': -1-i, 'card_id': cid, 'row': 8*i, 'col': 0, 'size_x': 24,
              'size_y': 8, 'parameter_mappings': [], 'visualization_settings': {}}
             for i, cid in enumerate([chart, table])]
    api(base+path, {'dashcards': items}, {'X-Metabase-Session':session['id']}, method='PUT')
    cards = mb(path)['dashcards']
assert {chart, table}.issubset({c['card_id'] for c in cards})
print('http://localhost:13000/' + path, len(orders), 'строк')
