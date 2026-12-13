"""NFL catalog normalization. No scores, no date-derived week guesses."""
import re

# code, display name, division, ESPN artwork code
TEAM_ROWS = '''BUF|Buffalo Bills|AFC East|buf
MIA|Miami Dolphins|AFC East|mia
NE|New England Patriots|AFC East|ne
NYJ|New York Jets|AFC East|nyj
BAL|Baltimore Ravens|AFC North|bal
CIN|Cincinnati Bengals|AFC North|cin
CLE|Cleveland Browns|AFC North|cle
PIT|Pittsburgh Steelers|AFC North|pit
HOU|Houston Texans|AFC South|hou
IND|Indianapolis Colts|AFC South|ind
JAX|Jacksonville Jaguars|AFC South|jax
TEN|Tennessee Titans|AFC South|ten
DEN|Denver Broncos|AFC West|den
KC|Kansas City Chiefs|AFC West|kc
LV|Las Vegas Raiders|AFC West|lv
LAC|Los Angeles Chargers|AFC West|lac
DAL|Dallas Cowboys|NFC East|dal
NYG|New York Giants|NFC East|nyg
PHI|Philadelphia Eagles|NFC East|phi
WAS|Washington Commanders|NFC East|wsh
CHI|Chicago Bears|NFC North|chi
DET|Detroit Lions|NFC North|det
GB|Green Bay Packers|NFC North|gb
MIN|Minnesota Vikings|NFC North|min
ATL|Atlanta Falcons|NFC South|atl
CAR|Carolina Panthers|NFC South|car
NO|New Orleans Saints|NFC South|no
TB|Tampa Bay Buccaneers|NFC South|tb
ARI|Arizona Cardinals|NFC West|ari
LAR|Los Angeles Rams|NFC West|lar
SF|San Francisco 49ers|NFC West|sf
SEA|Seattle Seahawks|NFC West|sea'''
TEAMS={}
for row in TEAM_ROWS.splitlines():
    code,name,division,logo=row.split('|')
    TEAMS[code]={'code':code,'name':name,'division':division,'logoUrl':f'https://a.espncdn.com/i/teamlogos/nfl/500/{logo}.png'}

def is_nfl(e):
    league=e.get('leagueName') or e.get('league') or ''
    if isinstance(league,dict): league=league.get('name','')
    return str(league).strip().casefold() in ('nfl','national football league')

def team(value):
    if isinstance(value,dict):
        for field in ('name','abbreviation','shortName','code'):
            result=team(value.get(field))
            if result:return result
        return None
    if not isinstance(value,str):return None
    s=value.strip().casefold()
    aliases={'jac':'JAX','la':'LAR','wsh':'WAS','oakland raiders':'LV','san diego chargers':'LAC','st. louis rams':'LAR'}
    if s in aliases:return TEAMS[aliases[s]]
    for t in TEAMS.values():
        if s in (t['code'].lower(),t['name'].lower(),t['name'].split()[-1].lower()):return t
    return None

PLAYOFFS={'WC':'Wild Card','DIV':'Divisional','CON':'Conference Championships','SB':'Super Bowl'}

def round_key(e):
    raw=str(e.get('round') or e.get('week') or '').strip().lower()
    stage=str(e.get('seasonType') or e.get('gameType') or e.get('stage') or '').strip().lower()
    title=str(e.get('title','')).lower()
    text=' '.join((raw,stage,title))
    if 'preseason' in text or stage in ('pre','1'):return 'PRE'
    for key, pattern in [('WC',r'\bwild[ -]?card\b'),('DIV',r'\bdivisional\b'),('CON',r'\bconference (?:championship|final)|\b(?:afc|nfc) championship'),('SB',r'\bsuper bowl\b')]:
        if re.search(pattern,text) or stage==key.lower():return key
    m=re.fullmatch(r'(?:week\s*)?(\d+)',raw) or re.search(r'\bweek\s*(\d+)\b',title)
    if m:
        n=int(m[1])
        if stage in ('post','postseason','playoffs','3'):
            return {19:'WC',20:'DIV',21:'CON',22:'SB'}.get(n,'OTHER')
        if 1<=n<=18:return str(n)
        # Do not silently assume a numeric round is a playoff stage.
    return 'OTHER'

def nfl_fields(e):
    home=team(e.get('homeTeam')) or team(e.get('homeTeamName'))
    away=team(e.get('awayTeam')) or team(e.get('awayTeamName'))
    # Title-only fallback: identify two teams, but don't invent home/away orientation.
    if not (home and away):
        title=str(e.get('title',''))
        parts=re.split(r'\s+(?:vs\.?|at|@|v\.? )\s+',title,flags=re.I)
        if len(parts)==2:
            first,second=team(parts[0]),team(parts[1])
            if first and second and first!=second:
                if re.search(r'\s(?:at|@)\s',title,re.I):away,home=first,second
                else:return {'season':season(e),'roundKey':round_key(e),'teams':[first,second],'homeTeam':None,'awayTeam':None}
    return {'season':season(e),'roundKey':round_key(e),'teams':[t for t in (away,home) if t], 'homeTeam':home,'awayTeam':away}

def season(e):
    raw=str(e.get('season') or e.get('seasonNumber') or '')
    m=re.match(r'^(20\d\d)(?:$|[-/])',raw)
    return m[1] if m else 'Unknown'

def demo_games():
    # Small, historical sample of 2024 season matchups; not a complete schedule.
    rows=[('1','GB','PHI','2024-09-06'),('1','TEN','CHI','2024-09-08'),('1','LAR','DET','2024-09-08'),('1','MIN','NYG','2024-09-08'),('1','BAL','KC','2024-09-05'),('2','IND','GB','2024-09-15'),('2','CHI','HOU','2024-09-15'),('2','SF','MIN','2024-09-15'),('2','TB','DET','2024-09-15'),('3','GB','TEN','2024-09-22'),('4','MIN','GB','2024-09-29'),('18','CHI','GB','2025-01-05'),('WC','GB','PHI','2025-01-12'),('DIV','HOU','KC','2025-01-18'),('CON','BUF','KC','2025-01-26'),('SB','KC','PHI','2025-02-09')]
    for i,(week,away,home,date) in enumerate(rows,1001):
        available=i in (1001,1003,1006,1013)
        yield {'id':i,'externalId':f'demo-nfl-{i}','title':f'{TEAMS[away]["name"]} at {TEAMS[home]["name"]}','leagueName':'NFL','sport':'American Football','season':'2024','round':PLAYOFFS.get(week,week),'eventDate':date+'T12:00:00Z','homeTeam':TEAMS[home],'awayTeam':TEAMS[away],'hasFile':available,'monitored':False,'files':[{'partName':'Full game','exists':True,'quality':'1080p'}] if available else []}
