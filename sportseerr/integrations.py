import json, urllib.request, urllib.error
from .nfl import demo_games
from datetime import datetime, timezone, timedelta

class UpstreamError(Exception): pass

def call(base, path, headers=None, method='GET', payload=None):
    if not base: raise UpstreamError('Upstream URL is not configured')
    req = urllib.request.Request(base.rstrip('/')+path, data=None if payload is None else json.dumps(payload).encode(), headers={'Accept':'application/json','Content-Type':'application/json', **(headers or {})}, method=method)
    # Never follow redirects with API keys or credentials.
    class NoRedirect(urllib.request.HTTPRedirectHandler):
        def redirect_request(self,*args,**kwargs): return None
    try:
        with urllib.request.build_opener(NoRedirect()).open(req, timeout=12) as r:
            raw=r.read(32*1024*1024+1)
            if len(raw)>32*1024*1024: raise UpstreamError('Response too large')
            return json.loads(raw) if raw else None
    except (OSError, ValueError) as e:
        code=getattr(e,'code',None)
        raise UpstreamError(f'Upstream {code or "unreachable / invalid response"}') from None

class Jellyfin:
    def __init__(self, url): self.url=url
    def headers(self, device, token=None):
        auth=f'MediaBrowser Client="SportSeerr", Device="SportSeerr Web", DeviceId="{device}", Version="0.3.0"'
        if token: auth+=f', Token="{token}"'
        return {'Authorization':auth}
    def login(self, username, password, device):
        result=call(self.url,'/Users/AuthenticateByName',self.headers(device),'POST',{'Username':username,'Pw':password})
        return result['User'],result['AccessToken']
    def me(self, device, token): return call(self.url,'/Users/Me',self.headers(device,token))
    def users(self, device, token): return call(self.url,'/Users',self.headers(device,token))
    def logout(self, device, token): return call(self.url,'/Sessions/Logout',self.headers(device,token),'POST')

class Sportarr:
    def __init__(self,url,key): self.url=url; self.key=key
    def api(self,path,method='GET',payload=None): return call(self.url,path,{'X-Api-Key':self.key},method,payload)
    def events(self):
        leagues=self.api('/api/leagues')
        if not isinstance(leagues,list): raise UpstreamError('Unexpected league list')
        output=[]
        for league in leagues:
            # Only configured UFC and NFL leagues.
            if str(league.get('name','')).strip().casefold() not in ('ufc','ultimate fighting championship','nfl','national football league'): continue
            page=1
            while True:
                r=self.api(f'/api/leagues/{int(league["id"])}/events?showAll=true&page={page}&pageSize=200')
                if isinstance(r,list): output.extend({**e,'leagueName':e.get('leagueName') or league['name']} for e in r); break
                output.extend({**e,'leagueName':e.get('leagueName') or league['name']} for e in r['records'])
                if page>=r['totalPages']: break
                page+=1
                if page>100: raise UpstreamError('Catalog pagination limit reached')
        return output
    def event(self,id): return self.api(f'/api/events/{id}')
    def submit(self,id):
        self.api(f'/api/events/{id}','PUT',{'monitored':True})
        self.api(f'/api/event/{id}/search','POST')
    def status(self): return self.api('/api/system/status')

class DemoSportarr:
    def __init__(self):
        self.data=[]
        for i,(n,title,date,files,full) in enumerate([(300,'Pereira vs Hill','2024-04-13', ['Main Card','Prelims'],True),(308,'Topuria vs Holloway','2024-10-26',['Prelims'],False),(309,'Jones vs Miocic','2024-11-16',[],False),(310,'Pantoja vs Asakura','2024-12-07',[],False),(311,'Makhachev vs Moicano','2025-01-18',['Main Card'],True),(312,'Du Plessis vs Strickland 2','2025-02-09',[],False),(313,'Pereira vs Ankalaev','2025-03-08',['Main Card'],True),(314,'Volkanovski vs Lopes','2025-04-12',[],False)],1):
            self.data.append(dict(id=i,externalId=f'demo-{i}',title=f'UFC {n}: {title}',sport='MMA',leagueName='UFC',eventDate=date+'T12:00:00Z',hasFile=full,monitored=False,files=[dict(id=i*10+j,partName=p,exists=True,quality='1080p') for j,p in enumerate(files)]))
        self.data.extend(demo_games())
    def events(self): return self.data
    def event(self,id):
        for e in self.data:
            if e['id']==id: return e
        raise UpstreamError('Demo event not found')
    def submit(self,id): self.event(id)['monitored']=True
    def status(self): return {'appName':'Demo Sportarr','version':'fixture'}
