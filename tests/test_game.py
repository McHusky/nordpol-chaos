"""Deterministic rules checks; run from project root: python -m unittest discover -s tests."""
import unittest
import server as s
class WS:
 closed=False
class Rules(unittest.TestCase):
 def setUp(self):
  self.p=s.Player('A','#d44e47',WS());self.q=s.Player('B','#3da66d',WS());self.r=s.Room('ABCDE',self.p,30);self.r.players[self.q.id]=self.q
 def at(self,key):
  self.p.x,self.p.z,_=s.STATIONS[key];self.p.last_action=0;self.r.action(self.p,'interact')
 def test_all_durations(self):
  for d in s.DURATIONS:
   self.r.start(d); t=self.r.started
   self.r.update_phase(t+.1);self.assertEqual(self.r.phase,'free');self.assertEqual(self.r.round,0)
   self.r.update_phase(t+31);self.assertEqual(self.r.phase,'contest');self.assertEqual(self.r.game,'tree')
   self.r.update_phase(t+281);self.assertEqual(self.r.phase,'results')
   self.r.update_phase(t+301);self.assertEqual(self.r.game,s.GAMES[1])
   self.r.update_phase(t+d*60-.1);self.assertNotEqual(self.r.phase,'final');self.assertEqual(self.r.round,d//5-1)
   self.r.update_phase(t+d*60);self.assertEqual(self.r.phase,'final')
 def test_tree(self):
  self.r.phase='contest';self.r.game='tree';self.r.ornaments=[[1,0,40,'red']];self.p.x,self.p.z=0,40;self.r.action(self.p,'interact');self.assertEqual(self.p.item,'ornament-red');self.p.x,self.p.z=0,5.8;self.p.last_action=-100;self.r.action(self.p,'interact');self.assertEqual(self.p.raw,10);self.assertEqual(self.p.item,'')
 def test_bakery(self):
  # rc.13 rule change: dough -> cutter -> oven (bake time) -> counter instead of "2 s at the oven".
  self.r.phase='contest';self.r.game='cookies';self.r.orders=[];self.at('cookies');self.assertEqual(self.p.raw,0);self.at('flour');self.assertEqual(self.p.item,'dough-butter')
  self.at('oven');self.assertEqual(self.p.item,'dough-butter');self.at('cut_star');self.r.advance_work(self.p,s.BAKERY['cut']);self.assertEqual(self.p.item,'dough-butter-star')
  self.at('oven');self.assertEqual(self.p.item,'');self.r.trays[0][5]-=s.BAKERY['golden']+.5;self.at('oven');self.assertEqual(self.p.item,'cookie-butter-star-golden');self.at('cookies');self.assertEqual(self.p.raw,15)
 def test_gifts(self):
  # rc.13: belt items carry a toy kind; the packing table decides the paper colour.
  self.r.phase='contest';self.r.game='gifts';self.r.orders=[];self.r.belt_items=[[1,0,34,-29,'teddy',0]];self.p.x,self.p.z=34,-27;self.r.action(self.p,'interact');self.assertEqual(self.p.item,'toy-teddy');self.at('wrap_red');self.r.advance_work(self.p,1.5);self.assertEqual(self.p.item,'gift-red-teddy');self.at('delivery_red');self.assertEqual(self.p.raw,25)
 def test_snowman(self):
  # rc.12 rule change: no more "carry snow to the snowman for 10 points". The pile gives a
  # bigger start ball, Herr Frost gives decoration, and points only come for a finished
  # three-ball snowman: 40*r^3 per own ball (rounded per ball) plus 15 for finishing.
  self.r.phase='contest';self.r.game='snowman';self.at('snowpile');self.assertEqual((self.p.item,self.p.ball),('ball',.45))
  self.p.item='';self.at('snowman');self.assertEqual(self.p.item,'deko')
  self.p.a=0
  for r in (.8,.6,.45):
   self.p.item='ball';self.p.ball=r;self.p.x,self.p.z=-30,40;self.p.last_action=0;self.r.action(self.p,'interact');self.assertEqual(self.p.item,'')
  self.assertEqual([b[0] for b in self.r.snowmen[0]['balls']],[.8,.6,.45]);self.assertEqual(self.p.raw,20+9+4+15)
 def test_ice(self):
  self.r.phase='contest';self.r.game='ice';self.r.stars=[[0,36,34]];self.p.x,self.p.z=36,34;self.r.action(self.p,'interact');self.assertEqual(self.p.raw,5)
 def test_snowball_hit(self):
  self.r.phase='contest';self.r.game='snowballs';self.p.x,self.p.z,self.p.a=0,10,0;self.q.x,self.q.z=0,13;self.r.action(self.p,'throw');self.r.tick(s.now(),.1);self.assertEqual(self.p.raw,10);self.assertGreater(self.q.kz,0)
 def test_rank_and_no_double_award(self):
  self.r.round=0;self.p.raw=30;self.q.raw=10;self.r.award();self.assertEqual((self.p.total,self.q.total),(1000,500));self.r.award();self.assertEqual(self.p.total,1000)
 def test_tie(self):
  self.r.round=0;self.p.raw=self.q.raw=10;self.r.award();self.assertEqual((self.p.total,self.q.total),(1000,1000))
 def test_no_remote_scoring(self):
  self.r.phase='contest';self.r.game='tree';self.p.x,self.p.z=40,30;self.r.action(self.p,'interact');self.assertEqual(self.p.item,'');self.assertEqual(self.p.raw,0)
if __name__=='__main__': unittest.main()
