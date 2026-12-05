import os, sqlite3, csv, io, json, urllib.request, hmac
from flask import Flask, request, render_template_string, redirect, session, abort
app=Flask(__name__); app.secret_key=os.environ.get('SECRET_KEY') or os.urandom(32)
def db():
 c=sqlite3.connect(os.getenv('DATABASE_PATH','bronzed.db')); c.row_factory=sqlite3.Row; return c
with db() as c:
 c.execute('create table if not exists customers(email text primary key,name text, salon text, consent integer)'); c.execute('create table if not exists campaigns(id integer primary key, salon text, channel text, brief text, draft text, status text)')
from leads import install
install(app,db)
from integrations import install as install_integrations
install_integrations(app,db)
app.config.update(SESSION_COOKIE_HTTPONLY=True,SESSION_COOKIE_SAMESITE="Lax",SESSION_COOKIE_SECURE=os.getenv("HTTPS_ONLY")=="1")
app.config['MAX_CONTENT_LENGTH']=3*1024*1024
@app.before_request
def guard():
 if request.endpoint!='login' and not session.get('auth'): return redirect('/login')
 if request.method=='POST' and request.endpoint!='login' and not hmac.compare_digest(request.form.get('csrf',''),session.get('csrf','missing')): abort(403)
@app.route('/login',methods=['GET','POST'])
def login():
 if request.method=='POST' and os.environ.get('ADMIN_PASSWORD') and hmac.compare_digest(request.form.get('password',''),os.environ['ADMIN_PASSWORD']):
  session.clear();session['auth']=True;session['csrf']=os.urandom(24).hex();return redirect('/')
 return '<form method=post><h1>Bronzed AI</h1><input type=password name=password required><button>Sign in</button></form>'
@app.route('/')
def home():
 with db() as c: customers=c.execute('select * from customers order by name').fetchall(); campaigns=c.execute('select * from campaigns order by id desc').fetchall()
 with db() as c: leads=c.execute('select * from leads order by score desc').fetchall()
 return render_template_string(open('dashboard.html').read(),leads=leads,customers=customers,campaigns=campaigns,csrf=session['csrf'],ai=bool(os.environ.get('OPENAI_API_KEY')))
@app.post('/import')
def upload():
 f=request.files['csv']; rows=csv.DictReader(io.StringIO(f.read(2000001).decode('utf-8-sig')))
 with db() as c:
  for r in rows:
   email=r.get('email','').strip().lower()
   if '@' in email: c.execute('insert or ignore into customers values(?,?,?,0)',(email,r.get('name',''),r.get('salon','')))
 return redirect('/')
@app.post('/campaign')
def campaign():
 salon=request.form['salon']; channel=request.form['channel']; brief=request.form['brief']; draft='Campaign brief: '+brief+'\nAudience: '+salon+'\nChannel: '+channel+'\nReview required before publishing.'
 if os.environ.get('OPENAI_API_KEY'):
  payload={'model':os.environ.get('OPENAI_MODEL','gpt-4.1-mini'),'input':'Draft a UK tanning and recovery salon marketing campaign. Avoid unsupported health claims, targeting minors or encouraging unsafe UV exposure. No sending. Channel: '+channel+' Salon: '+salon+' Brief: '+brief}
  req=urllib.request.Request('https://api.openai.com/v1/responses',data=json.dumps(payload).encode(),headers={'Authorization':'Bearer '+os.environ['OPENAI_API_KEY'],'Content-Type':'application/json'})
  try:
   with urllib.request.urlopen(req,timeout=45) as r: result=json.load(r)
   draft='\n'.join(p['text'] for o in result.get('output',[]) for p in o.get('content',[]) if p.get('type')=='output_text') or draft
  except Exception: draft+='\nAI request failed; manual brief retained.'
 with db() as c: c.execute('insert into campaigns(salon,channel,brief,draft,status) values(?,?,?,?,?)',(salon,channel,brief,draft,'Draft'))
 return redirect('/')
@app.post('/approve/<int:id>')
def approve(id):
 with db() as c: c.execute("update campaigns set status='Approved internally — not sent' where id=?",(id,))
 return redirect('/')
if __name__=='__main__': app.run(host='127.0.0.1',port=8000)
