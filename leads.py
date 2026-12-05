import re, csv, io
from flask import request, redirect, Response, abort
from urllib.parse import urlparse
EMAIL=re.compile(r'^[A-Za-z0-9.!#$%&\'*+/=?^_`{|}~-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+$')
ROLES={'info','hello','contact','enquiries','inquiries','sales','office','reception','bookings','team','support','marketing','admin'}
CATEGORIES=['Fitness','Beauty','Tanning','Wellness','Salon','Recovery']
def install(app,db):
 with db() as c:
  c.execute('create table if not exists leads(email text primary key,business text,area text,category text,source text,score integer)')
 @app.post('/leads/import')
 def lead_import():
  raw=request.files['csv'].read(1000001)
  if len(raw)>1000000: abort(413)
  try: rows=list(csv.DictReader(io.StringIO(raw.decode('utf-8-sig'))))
  except (UnicodeError,csv.Error): abort(400)
  with db() as c:
   for r in rows:
    e=(r.get('email') or '').strip().lower(); b=(r.get('business') or '').strip(); a=(r.get('area') or '').strip(); k=(r.get('category') or '').strip(); s=(r.get('source') or '').strip()
    if not EMAIL.fullmatch(e) or e.split('@')[0] not in ROLES or not b or not a or k not in CATEGORIES or urlparse(s).scheme not in ('https','http') or not urlparse(s).hostname: continue
    score=50+30*int(any(x in a.lower() for x in ('yeovil','wincanton')))+20*int(k in ('Fitness','Beauty','Salon','Tanning'))
    c.execute('insert or ignore into leads values(?,?,?,?,?,?)',(e,b,a,k,s,score))
  return redirect('/#leads')
 @app.get('/leads/export')
 def lead_export():
  out=io.StringIO(); w=csv.writer(out); w.writerow(['email','business','area','category','source','score'])
  with db() as c:
   for row in c.execute('select * from leads order by score desc'):
    w.writerow(["'"+v if isinstance(v,str) and v.lstrip().startswith(('=','+','-','@')) else v for v in row])
  return Response(out.getvalue(),mimetype='text/csv',headers={'Content-Disposition':'attachment; filename=business-leads.csv'})
