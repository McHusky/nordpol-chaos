"""Deterministic release regression tests, no browser or Docker needed."""
import unittest, math
import server as s
class WS:
 closed=False
class Release(unittest.TestCase):
 def setUp(self):
  self.p=s.Player('A','#d44e47',WS());self.q=s.Player('B','#3da66d',WS());self.r=s.Room('ABCDE',self.p,30);self.r.players[self.q.id]=self.q
 def interact(self,x,z):
  self.p.x,self.p.z=x,z;self.p.last_action=-100;self.r.action(self.p,'interact')
 def test_schedule(self):
  for mode in ('classic','shuffle'):
   for duration in s.DURATIONS:
    self.r.mode=mode;self.r.start(duration);g=self.r.schedule
    self.assertEqual(len(g),duration//5);self.assertEqual(len(set(g[:min(9,len(g))])),min(9,len(g)))
    self.assertTrue(all(a!=b for a,b in zip(g,g[1:])))
    if duration>=60:self.assertEqual(set(g),set(s.GAMES))
 def test_custom_playlist(self):
  self.r.mode='custom';self.r.playlist=['race','quiz'];self.r.start(30);self.assertEqual(self.r.schedule,['race','quiz']*3)
 def test_full_four_hour_timeline(self):
  # Traverse every transition on the virtual clock, including every quiz question.
  self.r.start(240);t=self.r.started;games=set()
  for i in range(48):
   base=t+i*s.ROUND;self.r.update_phase(base+.1);self.assertEqual((self.r.round,self.r.phase),(i,'free'))
   self.r.update_phase(base+31);self.assertEqual(self.r.phase,'contest');games.add(self.r.game)
   if self.r.game=='quiz':
    for q in range(5):
     self.r.update_phase(base+31+50*q);self.assertEqual(self.r.quiz_index,q)
     snapshot=self.r.snapshot(base+31+50*q);self.assertNotIn('correct',snapshot['quiz'])
   self.p.raw=10;self.q.raw=5;self.r.update_phase(base+281);self.assertEqual(self.r.phase,'results');self.r.update_phase(base+299)
   self.assertEqual(self.p.total,1000*(i+1));self.assertEqual(self.q.total,500*(i+1))
  self.r.update_phase(t+14400);self.assertEqual(self.r.phase,'final');self.assertEqual(len(self.r.history),48);self.assertEqual(games,set(s.GAMES));self.assertEqual(self.r.final_results[0]['points'],48000)
 def test_pause_no_motion_no_clock_no_points(self):
  self.r.start(30);t=self.r.started;self.r.update_phase(t+40);self.p.x,self.p.z=self.r.ornaments[0][1:3];self.p.mx=1
  self.assertTrue(self.r.pause(t+42));before=self.r.snapshot(t+42);pos=(self.p.x,self.p.z)
  self.r.tick(t+900,.1);self.r.action(self.p,'interact');self.assertEqual((self.p.x,self.p.z),pos);self.assertEqual(self.p.item,'');self.assertEqual(self.r.snapshot(t+900)['remaining'],before['remaining']);self.assertTrue(self.r.resume(t+900));self.assertEqual(self.r.snapshot(t+900)['phaseRemaining'],before['phaseRemaining'])
  self.r.update_phase(t+900+250);self.assertEqual(self.r.phase,'results')
 def test_race_order_and_lap(self):
  self.r.phase='contest';self.r.game='race';self.interact(*s.RACE[1]);self.assertEqual(self.p.raw,0)
  for i,(x,z) in enumerate(s.RACE):self.interact(x,z);self.assertEqual(self.p.checkpoint,i+1)
  self.assertEqual(self.p.raw,5*len(s.RACE)+20);self.interact(*s.RACE[-1]);self.assertEqual(self.p.raw,5*len(s.RACE)+20)
 def test_hunt_spawn_and_collect(self):
  self.r.phase='contest';self.r.game='hunt';self.r.stars=[[0,9,15]];self.interact(9,15);self.assertEqual(self.p.raw,10);self.assertEqual(len(self.r.stars),1)
  for i in range(200):
   _,x,z=self.r.new_hunt(i);self.assertFalse(any(abs(x-ox)<hx+1.9 and abs(z-oz)<hz+1.9 for ox,oz,hx,hz in s.OBSTACLES))
 def test_quiz_one_answer_only(self):
  self.r.phase='contest';self.r.game='quiz';self.r.quiz_order=[0,1,2,3,4];self.r.quiz_index=0
  self.interact(*s.STATIONS['answerA'][:2]);self.interact(*s.STATIONS['answerB'][:2]);self.assertEqual(self.p.raw,0);self.assertEqual(self.p.answer,0)
  self.r.quiz_index=1;self.interact(*s.STATIONS['answerA'][:2]);self.interact(*s.STATIONS['answerA'][:2]);self.assertEqual(self.p.raw,20);self.assertEqual(self.p.answered,1)
 def test_shared_props(self):
  self.r.props=[[1,10,10]];self.interact(10,10);self.assertEqual(self.p.item,'gift');self.assertFalse(self.r.props)
  self.p.last_action=-100;self.r.action(self.p,'drop');self.assertEqual(self.p.item,'');self.assertEqual(len(self.r.props),1)
  for _ in range(60):self.r.add_prop(10,10)
  self.assertEqual(len(self.r.props),40)
 def test_remove_and_final_immutable(self):
  self.r.phase='contest';self.r.round=0;self.p.raw=10;self.q.raw=5;self.r.stop(s.now());self.assertEqual(self.r.final_results[0]['name'],'A');self.r.remove(self.p);self.assertEqual(self.r.host,self.q.id);self.assertEqual(self.r.final_results[0]['name'],'A')
 def test_spatial_hit_cell_boundaries(self):
  self.r.phase='contest';self.r.game='snowballs';self.p.x,self.p.z,self.p.a=0,10,math.pi/2;self.q.x,self.q.z=3.1,10
  self.r.action(self.p,'throw');self.r.tick(s.now(),.1);self.assertEqual(self.p.raw,10)
 def test_turbo_speed(self):
  self.p.x,self.p.z=10,10;self.p.mx=1;self.p.last_input=s.now();self.r.modifier='turbo';self.r.tick(s.now(),.1);self.assertAlmostEqual(self.p.x,10.75)
 def test_low_gravity_jump(self):
  self.r.modifier='lowgravity';self.r.action(self.p,'jump');self.assertEqual(self.p.vy,6.8)
 def test_tree_progress_and_caps(self):
  self.r.phase='contest';self.r.game='tree';self.p.raw=10000;self.r.tree_count=100;self.assertEqual(self.r.snapshot(s.now())['treeProgress'],72)
if __name__=='__main__':unittest.main()
