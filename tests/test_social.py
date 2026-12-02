import unittest
from unittest.mock import patch
import server as s
class WS: closed=False
class Social(unittest.TestCase):
 def setUp(self):
  self.p=s.Player('A',None,WS()); self.q=s.Player('B',None,WS()); self.r=s.Room('ABCDE',self.p,30); self.r.players[self.q.id]=self.q; self.t=s.now()
 def test_random_profiles_distinct_and_valid(self):
  with patch.object(s.random,'choice',side_effect=lambda a:a[-1]): self.r.random_player(self.p)
  self.assertEqual((self.p.color,self.p.hat,self.p.skin,self.p.outfit),(s.COLORS[-1],s.HATS[-1],s.SKINS[-1],s.OUTFITS[-1]))
  for i in range(98):
   p=s.Player(str(i),None,WS());self.r.random_player(p);self.r.players[p.id]=p
  self.assertEqual(len({(p.color,p.hat,p.skin,p.outfit) for p in self.r.players.values()}),100)
  self.assertEqual(len(s.COLORS)*len(s.HATS)*len(s.SKINS)*len(s.OUTFITS),4608)
 def test_seating_unique_and_movement(self):
  key,x,z,front=s.SEATS[0];self.p.x,self.p.z=x,front;self.q.x,self.q.z=x,front
  self.r.sit(self.p,self.t);self.r.sit(self.q,self.t);self.assertEqual(self.p.seat,key);self.assertTrue(self.q.seat);self.assertNotEqual(self.p.seat,self.q.seat)
  self.r.tick(self.t+.1,.1);self.assertEqual((self.p.x,self.p.z),(x,z));self.p.mx=1;self.r.tick(self.t+.2,.1);self.assertFalse(self.p.seat);self.assertFalse(s.blocked(self.p.x,self.p.z))
  self.r.stand(self.q);self.assertFalse(self.q.seat)
 def test_seating_requires_proximity_and_free_phase(self):
  self.p.x,self.p.z=0,15;self.r.sit(self.p,self.t);self.assertFalse(self.p.seat)
  key,x,z,front=s.SEATS[0];self.p.x,self.p.z=x,front;self.r.phase='contest';self.r.sit(self.p,self.t+1);self.assertFalse(self.p.seat)
 def test_toy_pickup_ammo_cooldown_and_unique(self):
  self.p.x=self.q.x=10;self.p.z=self.q.z=15;self.r.toys=[[99,10,15,'snowstorm']]
  self.r.pickup_toy(self.p,self.t);self.r.pickup_toy(self.q,self.t);self.assertEqual(self.p.ammo,48);self.assertFalse(self.q.toy)
  self.p.last_shot=-100;self.r.action(self.p,'throw');self.assertEqual(self.p.ammo,47);self.assertEqual(len(self.r.projectiles),1)
  self.r.action(self.p,'throw');self.assertEqual(len(self.r.projectiles),1);self.assertEqual(self.p.ammo,47)
  self.p.last_shot=-100;self.p.toy='triple';self.p.ammo=1;self.r.action(self.p,'throw');self.assertEqual(len(self.r.projectiles),4);self.assertFalse(self.p.toy)
  self.p.last_shot=-100;self.p.toy='giftlauncher';self.p.ammo=2;self.r.action(self.p,'throw');self.assertEqual(self.r.projectiles[-1][8],'gift');self.assertEqual(self.p.ammo,1)
 def test_toy_disabled_during_ordinary_contest(self):
  self.r.phase='contest';self.r.game='tree';self.p.toy='snowstorm';self.p.ammo=40;self.r.action(self.p,'throw');self.assertEqual(self.p.ammo,40);self.assertEqual(len(self.r.projectiles),1)
  self.assertFalse(self.r.toy_allowed());self.assertEqual(self.r.snapshot(self.t)['toyLoot'],[])
 def test_chat_sanitization_and_rate(self):
  self.assertFalse(self.r.chat_message(self.p,{},self.t));self.assertFalse(self.r.chat_message(self.p,'\n  ',self.t));self.assertTrue(self.r.chat_message(self.p,'hi\x00'+'x'*500,self.t));self.assertEqual(len(self.r.chat[-1][3]),240);self.assertNotIn('\x00',self.r.chat[-1][3]);self.assertFalse(self.r.chat_message(self.p,'spam',self.t+.1));
  for i in range(1,5): self.assertTrue(self.r.chat_message(self.p,'ok',self.t+i))
  self.assertFalse(self.r.chat_message(self.p,'spam',self.t+5));self.assertTrue(self.r.chat_message(self.p,'ok',self.t+11));self.assertEqual(self.r.chat[-1][0],6)
 def test_krampus_private_single_target_and_cooldown(self):
  self.r.next_scare=self.t-1;self.r.scare_tick(self.t);self.assertEqual(sum(p.scare_pending for p in self.r.players.values()),1)
  self.assertNotIn('scare',self.r.snapshot(self.t));victim=next(p for p in self.r.players.values() if p.scare_pending);victim.scare_pending=False
  self.r.next_scare=self.t+1;self.r.scare_tick(self.t+2);self.assertFalse(victim.scare_pending);self.assertTrue(next(p for p in self.r.players.values() if p is not victim).scare_pending)
 def test_extra_emotes(self):
  self.assertEqual(len(s.EMOTES),12)
  for i,k in enumerate(s.EMOTES):self.assertTrue(self.p.set_emote(k,self.t+i*4));self.assertEqual(self.p.data(self.t+i*4+1)[13],k)
