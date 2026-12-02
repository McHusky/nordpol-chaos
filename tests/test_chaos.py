"""Deterministic tests for slapstick, spatial sound and surprise objects."""
import math, unittest
from unittest.mock import patch
import server as s
class WS: closed=False
class Chaos(unittest.TestCase):
 def setUp(self):
  self.p=s.Player('A',None,WS()); self.q=s.Player('B',None,WS()); self.r=s.Room('ABCDE',self.p,30); self.r.players[self.q.id]=self.q; self.t=s.now()
  self.p.x,self.p.z,self.p.a=10,15,0.;self.q.x,self.q.z=10,16.9
 def test_punch_facing_range_and_cooldown(self):
  self.r.punch(self.p,self.t); self.assertGreater(self.p.punch_until,self.t);self.assertGreater(self.q.knock_until,self.t);self.assertGreater(self.q.kz,0);self.assertEqual(self.p.raw,0)
  self.assertEqual([x[1] for x in self.r.sfx],['punch','bonk']);self.assertEqual(self.r.sfx[-1][5],self.q.id)
  self.r.punch(self.p,self.t+.1);self.assertEqual(len(self.r.sfx),2)
  self.r.punch(self.p,self.t+.9);self.assertEqual([x[1] for x in self.r.sfx].count('bonk'),1)
  self.r.punch(self.p,self.t+2.01);self.assertEqual([x[1] for x in self.r.sfx].count('bonk'),2)
 def test_no_hits_behind_far_above_or_seated(self):
  for i,(x,z,y,seat) in enumerate([(10,13,0,''),(10,20,0,''),(10,16.9,1.3,''),(10,16.9,0,'seat')]):
   self.q.x,self.q.z,self.q.y,self.q.seat=x,z,y,seat;self.r.punch(self.p,self.t+3*i);self.assertEqual(self.q.knock_until,0)
 def test_blocked_line_and_nearest_only(self):
  with patch.object(s,'clear_line',return_value=False):self.r.punch(self.p,self.t)
  self.assertEqual(self.q.knock_until,0)
  b=s.Player('Closer',None,WS());b.x,b.z=10,16;self.r.players[b.id]=b;self.r.punch(self.p,self.t+3)
  self.assertGreater(b.knock_until,self.t+3);self.assertEqual(self.q.knock_until,0)
 def test_knock_freezes_input_and_actions_then_recovers(self):
  self.r.punch(self.p,self.t);self.q.mx=1;self.q.last_input=self.t;self.q.item='gift';x=self.q.x
  with patch.object(s,'now',return_value=self.t+.1):self.r.action(self.q,'surprise');self.assertEqual(self.q.item,'gift');self.r.action(self.q,'jump');self.assertEqual(self.q.vy,0)
  self.r.tick(self.t+.1,.1);self.assertAlmostEqual(self.q.x,x);self.assertGreater(self.q.z,16.9)
  self.assertGreater(self.q.data(self.t+.2)[22],0);self.assertFalse(self.q.set_emote('wave',self.t+.2))
  self.q.kx=self.q.kz=0;self.q.last_input=self.t+1.1;self.r.tick(self.t+1.1,.1);self.assertGreater(self.q.x,x);self.assertEqual(self.q.data(self.t+1.1)[22],0)
 def test_chaos_not_available_during_contest_or_pause(self):
  self.p.item='gift';self.r.phase='contest';self.r.game='snowballs';self.r.punch(self.p,self.t);self.r.horn(self.p,self.t);self.r.surprise(self.p,self.t);self.assertFalse(self.r.sfx);self.assertEqual(self.p.item,'gift');self.assertFalse(self.r.snapshot(self.t)['pads'])
  self.r.start(30);self.r.update_phase(self.r.started+.1);self.r.punch(self.p,self.t);self.assertTrue(self.r.pause(self.r.started+2));self.assertFalse(self.r.sfx);self.assertFalse(self.r.snapshot(self.r.started+2)['pads'])
 def test_surprises_consumed_once_and_no_points(self):
  for i,kind in enumerate(('confetti','spring','bonus')):
   self.p.item='gift';self.p.vy=0
   with patch.object(s.random,'choice',side_effect=lambda a:kind if kind in a else a[0]): self.r.surprise(self.p,self.t+i*3)
   self.assertEqual(self.p.item,'');self.assertEqual(self.p.raw,0);self.assertEqual(self.r.sfx[-1][1],'surpriseConfetti' if kind=='confetti' else kind)
   if kind=='spring':self.assertGreater(self.p.vy,5)
   if kind=='bonus':self.assertEqual(self.p.ammo,s.TOYS[self.p.toy][0])
   n=len(self.r.sfx);self.r.surprise(self.p,self.t+i*3+.1);self.assertEqual(len(self.r.sfx),n)
 def test_horn_rate_limited_and_confetti(self):
  self.r.horn(self.p,self.t);self.r.horn(self.p,self.t+1);self.assertEqual(len(self.r.sfx),1);self.assertEqual(len(self.r.effects),1);self.r.horn(self.p,self.t+3);self.assertEqual(len(self.r.sfx),2)
 def test_pads_accessible_and_single_launch_on_entry(self):
  for x,z in s.BOUNCE_PADS:self.assertFalse(s.blocked(x,z,1.35));self.assertFalse(s.indoors(x,z))
  self.p.x,self.p.z=s.BOUNCE_PADS[0];self.r.bounce_tick(self.p,self.t);self.assertGreater(self.p.vy,9);self.assertEqual(self.r.sfx[-1][1],'springpad');self.p.vy=0;self.r.bounce_tick(self.p,self.t+3);self.assertEqual(self.p.vy,0);self.p.x+=3;self.r.bounce_tick(self.p,self.t+4);self.p.x-=3;self.r.bounce_tick(self.p,self.t+5);self.assertGreater(self.p.vy,9)
 def test_weapon_sfx_one_per_accepted_salvo(self):
  for kind in s.TOYS:
   self.p.toy=kind;self.p.ammo=5;self.p.last_shot=-100;old=len(self.r.sfx);n=len(self.r.projectiles);self.r.action(self.p,'throw');self.assertEqual(len(self.r.projectiles)-n,s.TOYS[kind][2]);self.assertEqual(len(self.r.sfx),old+1);self.assertEqual(self.r.sfx[-1][1],kind);self.r.action(self.p,'throw');self.assertEqual(len(self.r.sfx),old+1)
  self.p.last_shot=-100;old=len(self.r.sfx)
  with patch.object(s,'clear_line',return_value=False): self.r.action(self.p,'throw')
  self.assertEqual(len(self.r.sfx),old)
 def test_sfx_expiry_and_bounded_history(self):
  for i in range(220):self.r.sound('horn',10,15,self.t,self.p.id)
  self.assertEqual(len(self.r.sfx),160);ss=self.r.snapshot(self.t);self.assertEqual(len(ss['sfx']),160);self.assertEqual(ss['sfx'][-1][0],220);self.assertEqual(len(ss['sfx'][-1]),6);self.assertFalse(self.r.snapshot(self.t+1.1)['sfx']);self.r.tick(self.t+1.1,.1);self.assertFalse(self.r.sfx)
