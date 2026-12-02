"""Regression tests for the revised ice and race mechanics."""
import unittest
import server as s
class WS:
 closed=False
class Quality(unittest.TestCase):
 def setUp(self):
  self.p=s.Player('A','#d44e47',WS());self.r=s.Room('ABCDE',self.p,30)
 def start(self,game):
  self.r.mode='custom';self.r.playlist=[game];self.r.start(30);t=self.r.started+31;self.r.update_phase(t);return t
 def test_race_auto_checkpoint(self):
  t=self.start('race');self.p.x,self.p.z=s.RACE[1];self.r.tick(t,.1);self.assertEqual(self.p.checkpoint,0)
  for i,(x,z) in enumerate(s.RACE):
   self.p.x,self.p.z=x,z;self.r.tick(t+.1*i,.1);self.assertEqual(self.p.checkpoint,i+1);self.r.tick(t+.1*i,.1);self.assertEqual(self.p.checkpoint,i+1)
  self.assertEqual(self.p.raw,len(s.RACE)*5+20)
 def test_ice_acceleration_braking_and_pause(self):
  t=self.start('ice');p=self.p;p.x,p.z=36,34;p.mx=1;p.last_input=t
  self.r.tick(t,.1);self.assertGreater(p.slide_x,0);self.assertLess(p.slide_x,6);self.assertGreater(p.x,36)
  p.mx=0;pos=p.x;self.r.tick(t+.1,.1);self.assertGreater(p.x,pos);self.assertGreater(p.slide_x,0)
  self.assertTrue(self.r.pause(t+.2));self.assertEqual(p.slide_x,0);self.assertEqual(p.slide_z,0)
 def test_normal_ground_stops_without_inertia(self):
  t=self.start('ice');p=self.p;p.x,p.z=0,15;p.mx=1;p.last_input=t
  self.r.tick(t,.1);p.mx=0;pos=p.x;self.r.tick(t+.1,.1);self.assertEqual(p.x,pos)
