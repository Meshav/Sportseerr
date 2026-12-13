import unittest
from sportseerr.nfl import TEAMS, team, round_key, nfl_fields, demo_games
from sportseerr.core import supported,public_event

class NFLTests(unittest.TestCase):
    def test_teams(self):
        self.assertEqual(len(TEAMS),32)
        self.assertEqual(len(set(t['division'] for t in TEAMS.values())),8)
        self.assertEqual(team('Packers')['code'],'GB')
        self.assertEqual(team({'name':'Washington Commanders'})['code'],'WAS')
        self.assertEqual(team('LA')['code'],'LAR')
    def test_rounds(self):
        for n in range(1,19):self.assertEqual(round_key({'round':n}),str(n))
        self.assertEqual(round_key({'round':'Wild Card'}),'WC')
        self.assertEqual(round_key({'round':'Divisional'}),'DIV')
        self.assertEqual(round_key({'round':'Conference Championships'}),'CON')
        self.assertEqual(round_key({'round':'Super Bowl'}),'SB')
        self.assertEqual(round_key({'round':1,'stage':'preseason'}),'PRE')
        self.assertEqual(round_key({'round':19}),'OTHER')
        self.assertEqual(round_key({'round':19,'stage':'postseason'}),'WC')
    def test_normalize(self):
        e={'id':20,'title':'Green Bay Packers vs Chicago Bears','leagueName':'NFL','season':'2024','round':1}
        self.assertTrue(supported(e));p=public_event(e)
        self.assertEqual(p['sportKey'],'nfl');self.assertEqual([t['code'] for t in p['teams']],['GB','CHI']);self.assertIsNone(p['homeTeam'])
        self.assertFalse(supported({'title':'NFL game','leagueName':'College Football'}))
        self.assertEqual(nfl_fields({'title':'Unknown','season':'2024-2025'})['season'],'2024')
    def test_demo(self):
        games=list(demo_games());self.assertEqual(len({g['id'] for g in games}),len(games))
        self.assertEqual(len([g for g in games if round_key(g)=='1']),5)
        self.assertTrue(all(len(nfl_fields(g)['teams'])==2 for g in games))
