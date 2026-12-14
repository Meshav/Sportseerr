import unittest, subprocess, tempfile, os, sys, time, socket, urllib.request, urllib.error, json, http.cookiejar
from pathlib import Path

class Smoke(unittest.TestCase):
    def test_demo_workflow(self):
        with tempfile.TemporaryDirectory() as d:
            with socket.socket() as s: s.bind(('127.0.0.1',0)); port=s.getsockname()[1]
            origin=f'http://127.0.0.1:{port}'
            env={**os.environ,'MODE':'demo','BIND':'127.0.0.1','PORT':str(port),'PUBLIC_ORIGIN':'https://sports.example','LAN_ORIGIN':origin,'DATA_DIR':d,'COOKIE_SECURE':'true'}
            p=subprocess.Popen([sys.executable,'-m','sportseerr.server'],env=env,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
            def client(): return urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
            a,b=client(),client()
            def api(c,path,data=None,origin_header=origin):
                req=urllib.request.Request(origin+path,data=None if data is None else json.dumps(data).encode(),headers={'Content-Type':'application/json','Origin':origin_header})
                try:
                    with c.open(req,timeout=5) as r: return r.status,json.load(r)
                except urllib.error.HTTPError as e: return e.code,json.load(e)
            try:
                for _ in range(50):
                    try: api(a,'/health'); break
                    except OSError: time.sleep(.1)
                self.assertEqual(api(a,'/api/events')[0],401)
                self.assertEqual(api(a,'/api/login',{'username':'demo','password':'demo'},'https://evil.invalid')[0],403)
                self.assertEqual(api(a,'/api/login',{'username':'demo','password':'demo'})[0],200)
                public_login=urllib.request.Request(origin+'/api/login',data=json.dumps({'username':'demo','password':'demo'}).encode(),headers={'Content-Type':'application/json','Origin':'https://sports.example'})
                with client().open(public_login,timeout=5) as response: self.assertIn('Secure',response.headers['Set-Cookie'])
                events=api(a,'/api/events')[1]; self.assertEqual(len(events),24); self.assertTrue(any(e['expiry'] for e in events)); self.assertTrue(all(e['posterUrl'].startswith('https://') for e in events if e['sportKey']=='ufc')); self.assertEqual(len(api(a,'/api/nfl/teams')[1]),32)
                nfl=[e for e in events if e['sportKey']=='nfl']; self.assertEqual(len(nfl),16); self.assertTrue(all(len(e['teams'])==2 for e in nfl)); self.assertTrue(any(e['roundKey']=='SB' for e in nfl)); self.assertTrue(any(e['expiry'] for e in nfl))
                self.assertEqual(api(a,'/api/requests',{'eventId':1})[0],409)
                self.assertEqual(api(a,'/api/requests',{'eventId':3})[0],201)
                self.assertEqual(api(a,'/api/requests',{'eventId':3})[0],409)
                rid=api(a,'/api/requests')[1][0]['id']
                self.assertEqual(api(a,f'/api/admin/requests/{rid}/approve',{})[0],403)
                self.assertEqual(api(a,'/api/admin/expiry/1',{'expiresAt':None})[0],403)
                self.assertEqual(api(b,'/api/login',{'username':'admin','password':'demo'})[0],200)
                self.assertEqual(api(b,f'/api/admin/requests/{rid}/approve',{})[0],200)
                self.assertEqual(api(a,'/api/requests')[1][0]['status'],'submitted')
                self.assertTrue(next(e for e in api(a,'/api/events')[1] if e['id']==3)['monitored'])
                self.assertEqual(api(b,'/api/admin/expiry/1',{'expiresAt':None})[0],200)
                self.assertIsNone(next(e for e in api(a,'/api/events')[1] if e['id']==1)['expiry'])
                self.assertEqual(api(a,'/api/requests',{'eventId':1002})[0],201)
                self.assertEqual(api(a,'/api/requests',{'eventId':1002})[0],409)
                nr=next(r for r in api(a,'/api/requests')[1] if r['event_id']==1002)['id']
                self.assertEqual(api(b,f'/api/admin/requests/{nr}/approve',{})[0],200)
                self.assertTrue(next(e for e in api(a,'/api/events')[1] if e['id']==1002)['monitored'])
                self.assertEqual(api(a,'/api/logout',{})[0],200); self.assertEqual(api(a,'/api/events')[0],401)
            finally: p.terminate(); p.wait(timeout=5)
