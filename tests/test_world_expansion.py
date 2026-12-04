"""World and game-mechanic regressions for rc.3."""
import collections, json, math, random, unittest
from pathlib import Path
from unittest.mock import patch
import server as s

class WS:
 closed=False

class WorldExpansion(unittest.TestCase):
 def setUp(self):
  self.p=s.Player('A','#d44e47',WS());self.q=s.Player('B','#3da66d',WS());self.r=s.Room('ABCDE',self.p,30);self.r.players[self.q.id]=self.q
  self.r.phase='contest'
 def interact(self,p,x,z):
  p.x,p.z=x,z;p.last_action=-100;self.r.action(p,'interact')
 def station(self,p,name): self.interact(p,*s.STATIONS[name][:2])
 def test_layout_matches_browser(self):
  text=(s.ROOT/'world-layout.js').read_text(encoding='utf-8');data=json.loads(text.split('export const WORLD=',1)[1].split(';\n',1)[0]);self.assertEqual(data,s.WORLD)
 def test_walls_stop_sprint_push_and_long_displacement(self):
  for x in (-34,34):
   self.p.x,self.p.z=x+6,-10
   self.assertFalse(self.r.move_axis(self.p,x+6,-18));self.assertEqual(self.p.z,-10)
   self.p.x=x;self.assertTrue(self.r.move_axis(self.p,x,-18));self.assertEqual(self.p.z,-18)
   self.p.x,self.p.z=x-14,-25;self.assertFalse(self.r.move_axis(self.p,x-10,-25))
  self.p.x,self.p.z=34,-27;self.assertFalse(self.r.move_axis(self.p,34,-31))
  self.assertFalse(s.clear_line(34,-27,34,-31))
 def test_all_objectives_reachable_from_plaza(self):
  # Flood-fill at one unit intervals, respecting swept movement. A door or
  # furniture regression that seals a room or checkpoint will fail this test.
  start=(0,8);seen={start};queue=collections.deque([start]);b=s.BOUNDS
  while queue:
   x,z=queue.popleft()
   for dx,dz in ((1,0),(-1,0),(0,1),(0,-1)):
    q=(x+dx,z+dz)
    if q in seen or not(b[0]<=q[0]<=b[1] and b[2]<=q[1]<=b[3]) or s.blocked(*q) or not s.clear_line(x,z,*q,.45):continue
    seen.add(q);queue.append(q)
  for k,(x,z,r) in s.STATIONS.items():
   with self.subTest(station=k):
    p=next((p for p in seen if (p[0]-x)**2+(p[1]-z)**2<r*r and s.clear_line(*p,x,z,ignore_end=k in ('tree','snowman','chaos'))),None)
    self.assertIsNotNone(p)
  for x,z in s.RACE:self.assertTrue(any((px-x)**2+(pz-z)**2<3.2**2 for px,pz in seen))
  for _,x,z,_,_ in s.BELTS:self.assertTrue(any((px-x)**2+(pz-z)**2<2.35**2 and abs(px-34)<11.6 and abs(pz+25)<11.6 for px,pz in seen))
  for x,z in s.BOUNCE_PADS:self.assertIn((x,z),seen)
  self.assertGreater(len(seen),10000)
 def test_seed_ornaments_distributed_and_clear(self):
  for seed in range(10):
   random.seed(seed);self.r.seed_ornaments();items=self.r.ornaments
   self.assertEqual(len(items),40);self.assertEqual(len({q[0] for q in items}),40)
   for i,x,z,c in items:
    self.assertGreaterEqual(math.hypot(x,z),16.99);self.assertFalse(s.blocked(x,z,1.4));self.assertFalse(s.indoors(x,z));self.assertIn(c,s.ORNAMENT_VALUES)
   sectors={int((math.atan2(z,x)%math.tau)/(math.tau/8)) for _,x,z,_ in items};self.assertEqual(len(sectors),8)
  for _ in range(100): self.assertFalse(s.blocked(*s.spawn()))
 def test_unique_pickup_rare_values_and_no_supply_stand(self):
  self.r.game='tree';self.r.ornaments=[[1,0,40,'gold']]
  self.interact(self.p,0,40);self.interact(self.q,0,40)
  self.assertEqual(self.p.item,'ornament-gold');self.assertEqual(self.q.item,'');self.assertEqual(len(self.r.ornaments),1);self.assertGreaterEqual(math.hypot(self.r.ornaments[0][1],self.r.ornaments[0][2]-40),7.99)
  self.interact(self.p,0,5.8);self.assertEqual(self.p.raw,35);self.assertEqual(self.r.tree_count,1)
  self.interact(self.p,0,5.8);self.assertEqual(self.p.raw,35)
  self.interact(self.q,-9,6);self.assertEqual(self.q.item,'')
 def test_ornament_pickup_cannot_cross_wall(self):
  self.r.game='tree';self.r.ornaments=[[1,45,-25,'blue']]
  self.interact(self.p,47,-25);self.assertEqual(self.p.item,'')
 def test_factory_interior_conveyor_and_color_sort(self):
  self.r.game='gifts';self.r.seed_belts();self.assertEqual(len(self.r.belt_items),12)
  initial=self.r.belt_items[0][2];self.r.tick_belts(.5);self.assertGreater(self.r.belt_items[0][2],initial)
  self.r.orders=[];self.r.belt_items=[[1,0,34,-29,'robot',0]]
  self.interact(self.p,34,-10);self.assertEqual(self.p.item,'')
  self.interact(self.p,34,-27);self.interact(self.q,34,-27)
  self.assertEqual(self.p.item,'toy-robot');self.assertFalse(self.r.belt_items);self.assertEqual(self.q.item,'')
  self.station(self.p,'delivery_blue');self.assertEqual(self.p.raw,0)
  self.station(self.p,'wrap_red');self.r.advance_work(self.p,.5);self.assertEqual(self.p.item,'toy-robot');self.assertAlmostEqual(self.p.work,1)
  self.p.x,self.p.z=34,-25;self.r.advance_work(self.p,2);self.assertEqual(self.p.item,'toy-robot');self.assertEqual(self.p.work,0)
  self.station(self.p,'wrap_blue');self.r.advance_work(self.p,1.5);self.assertEqual(self.p.item,'gift-blue-robot')
  self.station(self.p,'delivery_red');self.assertEqual(self.p.raw,0);self.assertEqual(self.p.item,'gift-blue-robot')
  self.station(self.p,'delivery_blue');self.assertEqual(self.p.raw,25);self.assertEqual(self.p.item,'')
  for i in range(3000):self.r.tick_belts(.05)
  self.assertLessEqual(len(self.r.belt_items),16)
 def test_work_and_conveyor_pause(self):
  self.r.game='gifts';self.r.seed_belts();self.p.item='toy-train';self.station(self.p,'wrap_green');self.assertEqual(self.p.work,1.5)
  self.r.paused_at=s.now();before=[q[:] for q in self.r.belt_items];self.r.tick(s.now()+1,.1)
  self.assertEqual(self.p.work,1.5);self.assertEqual(before,self.r.belt_items)
 def test_bakery_requires_inside_and_wait(self):
  self.r.game='cookies';self.interact(self.p,-34,-10);self.assertEqual(self.p.item,'')
  # rc.13: cutting is timed work, baking runs in the oven; a raw tray stays in.
  self.r.orders=[];self.station(self.p,'flour');self.station(self.p,'cut_star');self.r.advance_work(self.p,.59);self.assertEqual(self.p.item,'dough-butter')
  self.r.advance_work(self.p,.01);self.assertEqual(self.p.item,'dough-butter-star');self.station(self.p,'oven');self.assertEqual(self.p.item,'')
  self.r.trays[0][5]=s.now()-3.5;self.station(self.p,'oven');self.assertEqual((self.p.item,len(self.r.trays)),('',1))
  self.r.trays[0][5]=s.now()-7;self.station(self.p,'oven');self.assertEqual(self.p.item,'cookie-butter-star-golden');self.station(self.p,'cookies');self.assertEqual(self.p.raw,15)
 def test_projectiles_and_shoves_blocked_by_walls(self):
  self.r.game='snowballs';self.p.x,self.p.z,self.p.a=44,-25,math.pi/2;self.q.x,self.q.z=47,-25
  self.r.action(self.p,'push');self.assertEqual(self.q.kx,0)
  self.r.action(self.p,'throw');self.r.tick(s.now(),.1);self.assertEqual(self.p.raw,0);self.assertEqual(self.q.kx,0)
  self.p.x=45.2;self.p.last_shot=-100;self.r.action(self.p,'throw');self.assertFalse(self.r.projectiles)
 def test_tree_progress_counts_placed_items_not_points(self):
  self.r.game='tree';self.p.item='ornament-gold';self.interact(self.p,0,5.8)
  self.assertEqual(self.r.snapshot(s.now())['treeProgress'],1)

if __name__=='__main__':unittest.main()
