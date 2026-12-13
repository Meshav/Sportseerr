from datetime import datetime, timezone
import re, math
from .artwork import event_poster
from .nfl import is_nfl, nfl_fields

def utcnow(): return datetime.now(timezone.utc)
def parse_date(value):
    if not isinstance(value,str): raise ValueError('Use a timezone-aware ISO date')
    dt=datetime.fromisoformat(value.replace('Z','+00:00'))
    if dt.tzinfo is None: raise ValueError('Timezone required')
    return dt.astimezone(timezone.utc)
def expiry_badge(value, now=None):
    if not value: return None
    seconds=(parse_date(value)-(now or utcnow())).total_seconds()
    if seconds<=0: return {'label':'Removal due','level':'urgent'}
    if seconds<=86400: return {'label':'≤ 24h left','level':'urgent'}
    if seconds<=7*86400: return {'label':f'{math.ceil(seconds/86400)}d left','level':'warning'}
    return None

def numbered(e): return bool(re.match(r'^UFC\s+\d+\b',str(e.get('title','')),re.I))
def supported(e): return numbered(e) or is_nfl(e)
def identity(e): return str(e.get('externalId') or f'local:{e["id"]}')
def public_event(e, deadline=None, request=None):
    files=[f for f in (e.get('files') or []) if f.get('exists') is not False]
    state='Available' if e.get('hasFile') is True and files else 'Partial' if files else 'Missing'
    return {**(nfl_fields(e) if is_nfl(e) else {}),'sportKey':'nfl' if is_nfl(e) else 'ufc','id':e['id'],'key':identity(e),'title':e['title'],'posterUrl':event_poster(e),'date':e.get('eventDate'),'league':e.get('leagueName') or 'UFC','availability':state,'monitored':bool(e.get('monitored')),'parts':[{'name':f.get('partName') or 'Full event','quality':f.get('quality')} for f in files],'expiresAt':deadline if files else None,'expiry':expiry_badge(deadline) if files else None,'request':request}
