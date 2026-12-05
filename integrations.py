import os,json,urllib.request,re
from flask import request,redirect,abort,flash
from leads import EMAIL,ROLES,CATEGORIES

def api(url, key, payload=None):
 req=urllib.request.Request(url,data=json.dumps(payload).encode() if payload is not None else None,headers={'Authorization':'Bearer '+key,'Content-Type':'application/json'})
 with urllib.request.urlopen(req,timeout=30) as r: return json.load(r)

def install(app,db):
 @app.post('/discover')
 def discover():
  key=os.getenv('BRAVE_API_KEY'); area=request.form.get('area'); category=request.form.get('category')
  if area not in ('Yeovil','Wincanton') or category not in CATEGORIES: abort(400)
  if not key: flash('Configure BRAVE_API_KEY first.'); return redirect('/#leads')
  from urllib.parse import urlencode,urlparse
  q=category+' '+area+' business contact email'
  req=urllib.request.Request('https://api.search.brave.com/res/v1/web/search?'+urlencode({'q':q,'count':20}),headers={'X-Subscription-Token':key,'Accept':'application/json'})
  try:
   with urllib.request.urlopen(req,timeout=25) as r: data=json.load(r)
   count=0
   with db() as c:
    for item in data.get('web',{}).get('results',[]):
     source=item.get('url',''); host=urlparse(source).hostname or ''
     if not host or urlparse(source).scheme!='https': continue
     for e in re.findall(r'[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}',item.get('description','')):
      e=e.lower(); local,domain=e.split('@',1)
      if EMAIL.fullmatch(e) and local in ROLES and (host==domain or host.endswith('.'+domain)):
       count+=c.execute('insert or ignore into leads values(?,?,?,?,?,?)',(e,item.get('title',''),area,category,source,80)).rowcount
   flash(f'{count} new role-address leads found in search snippets; verify sources before use.')
  except Exception: flash('Search failed; check provider configuration.')
  return redirect('/#leads')
 @app.post('/agent')
 def agent():
  role=request.form.get('role'); brief=request.form.get('brief','')[:6000]
  roles={'Strategy':'Build a local marketing strategy','Social':'Draft a social content calendar','SEO':'Suggest local SEO improvements','Analytics':'Analyse supplied aggregate metrics','Creative':'Draft creative concepts','Retention':'Plan consent-based customer retention'}
  if role not in roles: abort(400)
  key=os.getenv('OPENAI_API_KEY')
  if not key: flash('Configure OPENAI_API_KEY first.'); return redirect('/')
  try:
   result=api('https://api.openai.com/v1/responses',key,{'model':os.getenv('OPENAI_MODEL','gpt-4.1-mini'),'input':roles[role]+' for Bronzed salons in Yeovil and Wincanton. Adults only; avoid unsafe UV exposure and unsupported health claims. Do not invent metrics. Draft only. Brief: '+brief})
   draft='\n'.join(p['text'] for o in result.get('output',[]) for p in o.get('content',[]) if p.get('type')=='output_text')
   if not draft: raise ValueError('empty')
   with db() as c: c.execute('insert into campaigns(salon,channel,brief,draft,status) values(?,?,?,?,?)',('Both salons',role,brief,draft,'Draft'))
  except Exception: flash('AI request failed.')
  return redirect('/')
