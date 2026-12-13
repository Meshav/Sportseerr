import unittest
from datetime import datetime,timezone,timedelta
from sportseerr.core import expiry_badge, public_event, numbered, parse_date

class CoreTests(unittest.TestCase):
    def test_expiry_boundaries(self):
        n=datetime(2026,12,12,tzinfo=timezone.utc)
        def b(days): return expiry_badge((n+timedelta(days=days)).isoformat(),n)
        self.assertIsNone(b(7.001)); self.assertEqual(b(7)['label'],'7d left'); self.assertEqual(b(1)['level'],'urgent'); self.assertEqual(b(0)['label'],'Removal due'); self.assertIsNone(expiry_badge(None,n))
    def test_partial(self):
        e={'id':1,'title':'UFC 300','hasFile':False,'files':[{'partName':'Prelims'}]}
        self.assertEqual(public_event(e)['availability'],'Partial'); self.assertTrue(numbered(e)); self.assertFalse(numbered({'title':'UFC Fight Night 1'}))
        e['files'][0]['exists']=False
        self.assertEqual(public_event(e,'2026-12-18T00:00:00Z')['availability'],'Missing'); self.assertIsNone(public_event(e,'2026-12-18T00:00:00Z')['expiry'])
    def test_date(self):
        with self.assertRaises(ValueError): parse_date('2026-12-12T12:00:00')

    def test_artwork(self):
        from sportseerr.artwork import event_poster, DEMO_POSTERS
        self.assertEqual(len(DEMO_POSTERS),8)
        self.assertEqual(event_poster({'title':'UFC 300'}), DEMO_POSTERS[300])
        self.assertEqual(event_poster({'title':'UFC 399','posterUrl':'https://example.org/poster.jpg'}),'https://example.org/poster.jpg')
        self.assertIsNone(event_poster({'title':'UFC 399','posterUrl':'javascript:alert(1)','thumb_url':'http://example.org/a.jpg'}))
        self.assertIsNone(event_poster({'title':'UFC 399','posterUrl':'https://user:pass@example.org/a.jpg'}))
        self.assertEqual(public_event({'id':1,'title':'UFC 309'})['posterUrl'], DEMO_POSTERS[309])
