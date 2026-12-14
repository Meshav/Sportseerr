import os, json, secrets, sqlite3, time, threading, re, ipaddress
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from http.cookies import SimpleCookie
from datetime import timedelta
from urllib.parse import urlsplit
from .integrations import Jellyfin, Sportarr, DemoSportarr, UpstreamError
from .nfl import TEAMS
from .core import utcnow, parse_date, supported, identity, public_event

ROOT=Path(__file__).resolve().parent.parent
DEMO=os.getenv('MODE','demo')=='demo'
if os.getenv('MODE','demo') not in ('demo','live'): raise SystemExit('MODE must be demo or live')
WRITES=os.getenv('ENABLE_SPORTARR_WRITES','false').lower()=='true'
SECURE=os.getenv('COOKIE_SECURE','false').lower()=='true'
ORIGIN=os.getenv('PUBLIC_ORIGIN','http://localhost:8788').rstrip('/')
LAN_ORIGIN=os.getenv('LAN_ORIGIN','').rstrip('/')
ALLOWED_ORIGINS={ORIGIN, LAN_ORIGIN}-{''}
if LAN_ORIGIN:
    lan=urlsplit(LAN_ORIGIN)
    try: private=ipaddress.ip_address(lan.hostname).is_private
    except (ValueError,TypeError): private=False
    if lan.scheme!='http' or not private or lan.path or lan.query or lan.fragment: raise SystemExit('LAN_ORIGIN must be an HTTP origin on a private IP address')
if not DEMO:
    for k in ('JELLYFIN_URL','SPORTARR_URL','SPORTARR_API_KEY','PUBLIC_ORIGIN'):
        if not os.getenv(k): raise SystemExit(f'Missing {k}')
    if ORIGIN.startswith('https://') and not SECURE: raise SystemExit('HTTPS requires COOKIE_SECURE=true')
DB=Path(os.getenv('DATA_DIR',str(ROOT/'data-demo' if DEMO else ROOT/'data')))/'sportseerr.sqlite3'
DB.parent.mkdir(parents=True,exist_ok=True)
SPORT=DemoSportarr() if DEMO else Sportarr(os.environ['SPORTARR_URL'],os.environ['SPORTARR_API_KEY'])
JF=Jellyfin(os.getenv('JELLYFIN_URL',''))
SESSIONS={}; LOCK=threading.Lock(); ATTEMPTS={}

def db():
    c=sqlite3.connect(DB,timeout=10); c.row_factory=sqlite3.Row; return c
with db() as c:
    c.executescript('''PRAGMA journal_mode=WAL;
    CREATE TABLE IF NOT EXISTS requests(id INTEGER PRIMARY KEY,event_key TEXT NOT NULL,event_id INTEGER NOT NULL,title TEXT NOT NULL,user_id TEXT NOT NULL,username TEXT NOT NULL,status TEXT NOT NULL,created_at TEXT NOT NULL,updated_at TEXT NOT NULL);
    CREATE UNIQUE INDEX IF NOT EXISTS active_request ON requests(event_key) WHERE status NOT IN ('closed','rejected');
    CREATE TABLE IF NOT EXISTS expiry(event_key TEXT PRIMARY KEY,expires_at TEXT NOT NULL,updated_at TEXT NOT NULL);
    CREATE TABLE IF NOT EXISTS auto_approval(user_id TEXT PRIMARY KEY,granted_by TEXT NOT NULL,updated_at TEXT NOT NULL);
    ''')
    if DEMO:
        for i,days in [(1,5),(2,1),(5,12),(7,-1)]:
            c.execute('INSERT OR IGNORE INTO expiry VALUES(?,?,?)',(f'demo-{i}',(utcnow()+timedelta(days=days,hours=-2)).isoformat(),utcnow().isoformat()))

        for i,days in [(1001,5),(1003,1),(1006,12)]:
            c.execute('INSERT OR IGNORE INTO expiry VALUES(?,?,?)',(f'demo-nfl-{i}',(utcnow()+timedelta(days=days,hours=-2)).isoformat(),utcnow().isoformat()))

def user_info(u):
    if u.get('Policy',{}).get('IsDisabled'): raise PermissionError('Disabled Jellyfin account')
    name=str(u['Name']); admin=u.get('Policy',{}).get('IsAdministrator') is True
    user_id=str(u['Id'])
    with db() as c: granted=c.execute('SELECT 1 FROM auto_approval WHERE user_id=?',(user_id,)).fetchone() is not None
    return {'id':user_id,'name':name,'admin':admin,'autoApprove':admin or granted}

def demo_user(name):
    return {'Id':name,'Name':name,'Policy':{'IsAdministrator':name=='admin'}}

def admin_users(session):
    raw=[demo_user(name) for name in ('admin','demo')] if DEMO else JF.users(session['device'],session['token'])
    if not isinstance(raw,list): raise UpstreamError('Unexpected Jellyfin user list')
    users=[]
    for entry in raw:
        try: users.append(user_info(entry))
        except PermissionError: continue
    return sorted(users,key=lambda u:(not u['admin'],u['name'].casefold()))

class HTTPError(Exception):
    def __init__(self,code,message): self.code=code; self.message=message

def approve_request(id):
    if not (DEMO or WRITES): raise HTTPError(403,'Live Sportarr writes disabled')
    with db() as c:
        r=c.execute('SELECT * FROM requests WHERE id=?',(id,)).fetchone()
        if not r: raise HTTPError(404,'Request not found')
        if r['status'] not in ('pending','error'): raise HTTPError(409,'Not awaiting approval')
        updated=c.execute("UPDATE requests SET status='submitting',updated_at=? WHERE id=? AND status IN ('pending','error')",(utcnow().isoformat(),id)).rowcount
        if not updated: raise HTTPError(409,'Request already changed')
    try:
        e=SPORT.event(r['event_id'])
        if identity(e)!=r['event_key'] or not supported(e): raise UpstreamError('Event identity changed; reconcile manually')
        if public_event(e)['availability']!='Available': SPORT.submit(r['event_id'])
    except Exception:
        with db() as c: c.execute("UPDATE requests SET status='error',updated_at=? WHERE id=?",(utcnow().isoformat(),id))
        raise HTTPError(502,'Submission failed or uncertain; inspect Sportarr before retrying')
    with db() as c: c.execute("UPDATE requests SET status='submitted',updated_at=? WHERE id=?",(utcnow().isoformat(),id))

class Handler(BaseHTTPRequestHandler):
    def log_message(self,*args): pass  # no credentials or request paths in logs
    def send(self,code,data=None,cookie=None,ctype='application/json; charset=utf-8'):
        body=json.dumps(data).encode() if isinstance(data,(dict,list)) else (data or b'')
        self.send_response(code); self.send_header('Content-Type',ctype); self.send_header('Content-Length',str(len(body)))
        self.send_header('Cache-Control','no-store'); self.send_header('X-Content-Type-Options','nosniff'); self.send_header('X-Frame-Options','DENY'); self.send_header('Referrer-Policy','no-referrer'); self.send_header('Content-Security-Policy',"default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data: https:; frame-ancestors 'none'; base-uri 'none'; form-action 'self'")
        if cookie: self.send_header('Set-Cookie',cookie)
        self.end_headers(); self.wfile.write(body)
    def cookie(self,sid,maxage=28800): return f'ss_session={sid}; Path=/; HttpOnly; SameSite=Strict; Max-Age={maxage}'+('; Secure' if SECURE and self.headers.get('Origin')!=LAN_ORIGIN else '')
    def sid(self):
        try:
            c=SimpleCookie(self.headers.get('Cookie','')); return c['ss_session'].value if 'ss_session' in c else ''
        except Exception: return ''
    def session(self):
        with LOCK: s=SESSIONS.get(self.sid())
        if not s or s['until']<time.time(): raise HTTPError(401,'Sign in required')
        if DEMO:
            s['user']=user_info(demo_user(s['user']['id']))
        else:
            try: s['user']=user_info(JF.me(s['device'],s['token']))
            except (UpstreamError,PermissionError,KeyError): raise HTTPError(401,'Jellyfin session could not be verified; sign in again')
        return s
    def body(self):
        if self.headers.get_content_type()!='application/json': raise HTTPError(415,'JSON required')
        n=int(self.headers.get('Content-Length','0'))
        if not 0<n<=16384: raise HTTPError(400,'Invalid body length')
        data=json.loads(self.rfile.read(n))
        if not isinstance(data,dict): raise HTTPError(400,'JSON object required')
        return data
    def do_GET(self): self.handle_api('GET')
    def do_POST(self): self.handle_api('POST')
    def handle_api(self,method):
        try: self.route(method,urlsplit(self.path).path)
        except HTTPError as e: self.send(e.code,{'error':e.message})
        except UpstreamError as e: self.send(502,{'error':str(e)})
        except (ValueError,TypeError,KeyError): self.send(400,{'error':'Invalid input or unexpected upstream data'})
        except PermissionError: self.send(403,{'error':'Not permitted'})
        except Exception: self.send(500,{'error':'Internal error; check server configuration'})
    def route(self,m,p):
        if m=='GET' and p in ('/','/app.js','/style.css','/favicon.svg'):
            name={'/':'index.html','/app.js':'app.js','/style.css':'style.css','/favicon.svg':'favicon.svg'}[p]
            return self.send(200,(ROOT/'web'/name).read_bytes(),ctype={'index.html':'text/html','app.js':'text/javascript','style.css':'text/css','favicon.svg':'image/svg+xml'}[name]+'; charset=utf-8')
        if m=='GET' and p=='/api/config': return self.send(200,{'demo':DEMO})
        if m=='GET' and p=='/health': return self.send(200,{'ok':True})
        if m=='POST' and self.headers.get('Origin') not in ALLOWED_ORIGINS: raise HTTPError(403,'Origin mismatch: check PUBLIC_ORIGIN or LAN_ORIGIN')
        if m=='POST' and p=='/api/login':
            b=self.body(); username=str(b.get('username','')).strip(); password=str(b.get('password','')); device=secrets.token_hex(16)
            if not username or len(username)>200 or len(password)>1000: raise HTTPError(400,'Invalid credentials')
            with LOCK:
                now=time.time(); key=username.casefold(); ATTEMPTS[key]=[t for t in ATTEMPTS.get(key,[]) if t>now-60]
                if len(ATTEMPTS[key])>=6: raise HTTPError(429,'Too many login attempts; try again in a minute')
                ATTEMPTS[key].append(now)
            if DEMO:
                if (username,password) not in [('demo','demo'),('admin','demo')]: raise HTTPError(401,'Use demo / demo or admin / demo')
                user=user_info(demo_user(username)); token=None
            else:
                try: raw,token=JF.login(username,password,device); user=user_info(raw)
                except (UpstreamError,KeyError,PermissionError): raise HTTPError(401,'Jellyfin login failed')
            sid=secrets.token_urlsafe(32)
            with LOCK:
                SESSIONS.pop(self.sid(),None)
                for k in list(SESSIONS):
                    if SESSIONS[k]['until']<time.time(): SESSIONS.pop(k,None)
                SESSIONS[sid]={'user':user,'token':token,'device':device,'until':time.time()+28800}
            return self.send(200,user,self.cookie(sid))
        if m=='POST' and p=='/api/logout':
            with LOCK: s=SESSIONS.pop(self.sid(),None)
            if s and not DEMO:
                try: JF.logout(s['device'],s['token'])
                except UpstreamError: pass
            return self.send(200,{'ok':True},self.cookie('',0))
        s=self.session(); u=s['user']
        if m=='GET' and p=='/api/nfl/teams': return self.send(200,list(TEAMS.values()))
        if m=='GET' and p=='/api/me': return self.send(200,u)
        if m=='GET' and p=='/api/events':
            rows=SPORT.events()
            with db() as c:
                exp={r['event_key']:r['expires_at'] for r in c.execute('SELECT * FROM expiry')}
                active={r['event_key']:dict(r) for r in c.execute("SELECT * FROM requests WHERE status NOT IN ('closed','rejected')")}
            result=[]
            for e in rows:
                if not supported(e): continue
                r=active.get(identity(e)); summary=None if not r else {'id':r['id'],'status':r['status'],'mine':r['user_id']==u['id']}
                result.append(public_event(e,exp.get(identity(e)),summary))
            return self.send(200,result)
        if m=='GET' and p=='/api/requests':
            with db() as c: rows=c.execute('SELECT * FROM requests ORDER BY id DESC' if u['admin'] else 'SELECT * FROM requests WHERE user_id=? ORDER BY id DESC',() if u['admin'] else (u['id'],)).fetchall()
            return self.send(200,[dict(r) for r in rows])
        if m=='GET' and p=='/api/admin/users':
            if not u['admin']: raise HTTPError(403,'Administrator required')
            return self.send(200,admin_users(s))
        match=re.fullmatch(r'/api/admin/users/([A-Za-z0-9_-]{1,64})/auto-approve',p)
        if m=='POST' and match:
            if not u['admin']: raise HTTPError(403,'Administrator required')
            b=self.body()
            if type(b.get('enabled')) is not bool: raise HTTPError(400,'enabled must be a boolean')
            target=next((entry for entry in admin_users(s) if entry['id']==match[1]),None)
            if not target: raise HTTPError(404,'Jellyfin user not found')
            if target['admin'] and not b['enabled']: raise HTTPError(400,'Jellyfin administrators always have automatic approval')
            with db() as c:
                if b['enabled'] and not target['admin']:
                    c.execute('INSERT INTO auto_approval VALUES(?,?,?) ON CONFLICT(user_id) DO UPDATE SET granted_by=excluded.granted_by,updated_at=excluded.updated_at',(target['id'],u['id'],utcnow().isoformat()))
                elif not b['enabled']:
                    c.execute('DELETE FROM auto_approval WHERE user_id=?',(target['id'],))
            target['autoApprove']=target['admin'] or b['enabled']
            return self.send(200,target)
        if m=='POST' and p=='/api/requests':
            b=self.body(); id=int(b['eventId']); e=SPORT.event(id)
            if not supported(e): raise HTTPError(400,'Only numbered UFC or NFL events are supported')
            if public_event(e)['availability']=='Available': raise HTTPError(409,'Event is already available')
            with db() as c:
                try: rid=c.execute('INSERT INTO requests(event_key,event_id,title,user_id,username,status,created_at,updated_at) VALUES(?,?,?,?,?,?,?,?)',(identity(e),id,e['title'],u['id'],u['name'],'pending',utcnow().isoformat(),utcnow().isoformat())).lastrowid
                except sqlite3.IntegrityError: raise HTTPError(409,'An active request already exists')
            if u['autoApprove'] and (DEMO or WRITES):
                try: approve_request(rid)
                except HTTPError as err:
                    if err.code!=502: raise
                    return self.send(201,{'ok':True,'id':rid,'status':'error','error':err.message})
                return self.send(201,{'ok':True,'id':rid,'status':'submitted'})
            return self.send(201,{'ok':True,'id':rid,'status':'pending'})
        match=re.fullmatch(r'/api/admin/requests/(\d+)/(approve|reject|close)',p)
        if m=='POST' and match:
            if not u['admin']: raise HTTPError(403,'Administrator required')
            id=int(match[1]); action=match[2]
            if action=='approve':
                approve_request(id)
                return self.send(200,{'ok':True})
            with db() as c:
                r=c.execute('SELECT * FROM requests WHERE id=?',(id,)).fetchone()
                if not r: raise HTTPError(404,'Request not found')
                allowed=('pending','error') if action=='reject' else ('submitted','error')
                if r['status'] not in allowed: raise HTTPError(409,'Invalid state transition')
                updated=c.execute('UPDATE requests SET status=?,updated_at=? WHERE id=? AND status=?',('rejected' if action=='reject' else 'closed',utcnow().isoformat(),id,r['status'])).rowcount
                if not updated: raise HTTPError(409,'Request already changed')
                return self.send(200,{'ok':True})
        match=re.fullmatch(r'/api/admin/expiry/(\d+)',p)
        if m=='POST' and match:
            if not u['admin']: raise HTTPError(403,'Administrator required')
            b=self.body(); e=SPORT.event(int(match[1])); value=b.get('expiresAt'); key=identity(e)
            if not supported(e): raise HTTPError(400,'Not a supported event')
            with db() as c:
                if value is None: c.execute('DELETE FROM expiry WHERE event_key=?',(key,))
                else: c.execute('INSERT INTO expiry VALUES(?,?,?) ON CONFLICT(event_key) DO UPDATE SET expires_at=excluded.expires_at,updated_at=excluded.updated_at',(key,parse_date(value).isoformat(),utcnow().isoformat()))
            return self.send(200,{'ok':True})
        raise HTTPError(404,'Not found')

if __name__=='__main__':
    bind=os.getenv('BIND','127.0.0.1'); port=int(os.getenv('PORT','8788'))
    if DEMO and bind not in ('127.0.0.1','::1','localhost') and os.getenv('ALLOW_NETWORK_DEMO')!='true': raise SystemExit('Demo binds to loopback unless explicitly overridden')
    print(f'SportSeerr {"DEMO" if DEMO else "LIVE"} listening on {bind}:{port}',flush=True)
    ThreadingHTTPServer((bind,port),Handler).serve_forever()
