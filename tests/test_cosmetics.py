import unittest
import server as s
class WS:
 closed=False
class Cosmetics(unittest.TestCase):
 def test_valid_and_default(self):
  p=s.Player('Wichtel',s.COLORS[2],WS(),'reindeer',s.SKINS[3]); self.assertEqual(p.data()[11:13],['reindeer',s.SKINS[3]])
  q=s.Player('Gast',None,WS(),{'bad':1},['invalid']); self.assertEqual(q.data()[11:13],['elf',s.SKINS[0]])
 def test_emotes_are_bounded_and_rate_limited(self):
  p=s.Player('A',None,WS());t=s.now();self.assertFalse(p.set_emote({},t));self.assertTrue(p.set_emote('wave',t));self.assertFalse(p.set_emote('dance',t+.1));self.assertEqual(p.data(t+1)[13:15],['wave',1.0]);self.assertEqual(p.data(t+3)[13:15],['',0]);self.assertTrue(p.set_emote('dance',t+3))
 def test_movement_and_jump_restrict_emotes(self):
  p=s.Player('A',None,WS());t=s.now();p.mx=1;self.assertFalse(p.set_emote('bow',t));p.mx=0;p.y=1;self.assertFalse(p.set_emote('bow',t));p.y=0;self.assertTrue(p.set_emote('bow',t));r=s.Room('ABCDE',p,30);r.action(p,'jump');self.assertEqual(p.emote,'');self.assertGreater(p.vy,0)
 def test_snapshot_and_round_reset(self):
  p=s.Player('A',None,WS(),'snowman',s.SKINS[2]);r=s.Room('ABCDE',p,30);t=s.now();p.set_emote('cheer',t);p.raw=22;p.total=10;ss=r.snapshot(t+.5);self.assertEqual(ss['p'][0][8:15],[22,10,1,'snowman',s.SKINS[2],'cheer',.5]);r.reset();self.assertEqual(p.emote,'');self.assertEqual(p.data()[11:13],['snowman',s.SKINS[2]])
