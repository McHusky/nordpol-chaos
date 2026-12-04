"""rc.13: bakery (dough, cutter, oven, topping, order) and factory (broken toy, repair bench,
paper colour, wish list) over real WebSockets, including a pause while a tray is in the oven."""
import asyncio,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from aiohttp import ClientSession
from aiohttp.test_utils import TestServer
from load_test import until
import server as s

def row(d,pid): return next(a for a in d['p'] if a[0]==pid)

async def main():
 s.ROOMS.clear()
 async with TestServer(s.create_app()) as app, ClientSession() as session:
  async def connect(m):
   ws=await session.ws_connect(app.make_url('/ws'));await ws.send_json(m);return ws,await until(ws,'welcome')
  host,h=await connect({'t':'create','name':'A','duration':30});guest,g=await connect({'t':'join','room':h['room'],'name':'B'})
  room=s.ROOMS[h['room']];p=room.players[h['id']];q=room.players[g['id']]
  room.mode='custom';room.playlist=['cookies','gifts'];room.start(30);room._started_us=s.clock_us(s.now()-31);room.update_phase(s.now())
  assert (room.game,room.phase)==('cookies','contest') and len(room.orders)==3,room.orders

  async def press(ws,player,key,dx=0.,dz=0.):
   x,z,_=s.STATIONS[key];player.x,player.z=x+dx,z+dz;player.last_action=-100
   await ws.send_json({'t':'action','kind':'interact'})

  # Bakery: the guest sees the same open orders as the host.
  room.orders=[[901,'ginger','heart','icing'],[902,'butter','star',''],[903,'butter','tree','sprinkles']]
  await until(guest,'state',lambda d:d['orders']==room.orders)
  await press(host,p,'spice');await until(host,'state',lambda d:row(d,p.id)[7]=='dough-ginger')
  await press(host,p,'cut_heart');d=await until(host,'state',lambda d:row(d,p.id)[16]>0)
  assert row(d,p.id)[7]=='dough-ginger','still cutting'
  await until(host,'state',lambda d:row(d,p.id)[7]=='dough-ginger-heart',timeout=3)
  await press(host,p,'oven2');await until(guest,'state',lambda d:row(d,p.id)[7]=='' and [t[:3] for t in d['progress'].get(p.id,[])]==[[1,1,1]])
  # The guest bakes in the same oven; nobody can take the other one's tray.
  q.item='dough-butter-star';await press(guest,q,'oven2',dx=.5)
  await until(guest,'state',lambda d:len(d['progress'].get(q.id,[]))==1)
  # A pause freezes the ovens: the tray is not older afterwards.
  await host.send_json({'t':'pause'});await until(host,'state',lambda d:d['paused'])
  age=room.trays[0][5];await asyncio.sleep(.6)
  await host.send_json({'t':'unpause'});await until(host,'state',lambda d:not d['paused'])
  assert room.trays[0][5]>age+.5,'the bake time moved on with the pause'
  # Too early: a raw tray stays in. Golden after the bake time.
  await press(host,p,'oven2');await asyncio.sleep(.2);assert p.item=='' and len(room.trays)==2
  for t in room.trays:t[5]-=s.BAKERY['golden']+.3
  await until(host,'state',lambda d:d['progress'][p.id][0][3]>=s.BAKERY['golden'])
  await press(host,p,'oven2');await until(host,'state',lambda d:row(d,p.id)[7]=='cookie-ginger-heart-golden' and p.id not in d['progress'] and q.id in d['progress'])
  assert any(e[1]=='clank' for e in room.sfx)
  await press(host,p,'icing');await until(host,'state',lambda d:row(d,p.id)[7]=='cookie-ginger-heart-golden-icing',timeout=3)
  # The finished cookie fulfils order 901: golden 15 + decorated 5 + order 20.
  await press(host,p,'cookies')
  d=await until(guest,'state',lambda d:row(d,p.id)[8]==40 and row(d,p.id)[7]=='')
  assert 901 not in [o[0] for o in d['orders']] and len(d['orders'])==3 and len({tuple(o[1:]) for o in d['orders']})==3,d['orders']
  assert any(e.startswith('🧾 A liefert die Bestellung: Lebkuchen-Herz mit Zuckerguss') for e in d['events']),d['events']
  assert any(e[1]=='order' for e in d['sfx']),d['sfx']
  assert p.stats['orders']==1 and p.stats['cookies']==1

  # Factory: next round. Broken toys go to the bench first, the table picks the paper.
  room._started_us-=s.ROUND_US;room.update_phase(s.now())
  d=await until(host,'state',lambda d:d['game']=='gifts' and d['phase']=='contest' and len(d['orders'])==3)
  assert all(len(o)==3 and o[1] in s.FACTORY['kinds'] and o[2] in s.CARGO_COLORS for o in d['orders']) and d['progress']=={},d['orders']
  assert d['belt'] and all(len(b)==6 and b[4] in s.FACTORY['kinds'] and b[5] in (0,1) for b in d['belt']),d['belt']
  room.orders=[[950,'robot','blue'],[951,'teddy','red'],[952,'train','green']]
  raw=p.raw
  room.belt_items=[b for b in room.belt_items if b[1]!=0]+[[9999,0,36.,-29.,'robot',1]]
  p.x,p.z,p.last_action=36.,-27.,-100;await host.send_json({'t':'action','kind':'interact'})
  await until(host,'state',lambda d:row(d,p.id)[7]=='toy-robot-broken' and 9999 not in [b[0] for b in d['belt']])
  await press(host,p,'wrap_blue');await asyncio.sleep(.25)
  assert (p.item,p.work)==('toy-robot-broken',0),'a broken toy cannot be packed'
  await press(host,p,'repair');await until(host,'state',lambda d:row(d,p.id)[16]>0)
  d=await until(host,'state',lambda d:row(d,p.id)[7]=='toy-robot',timeout=4)
  assert row(d,p.id)[8]==raw+s.FACTORY['fixed'] and any(e[1]=='repair' for e in room.sfx)
  await press(host,p,'wrap_blue');await until(host,'state',lambda d:row(d,p.id)[7]=='gift-blue-robot',timeout=4)
  await press(host,p,'delivery_red');await asyncio.sleep(.25);assert p.item=='gift-blue-robot','wrong paper colour'
  await press(host,p,'delivery_blue')
  d=await until(guest,'state',lambda d:row(d,p.id)[7]=='' and row(d,p.id)[8]==raw+s.FACTORY['fixed']+s.FACTORY['points']+s.FACTORY['wish'])
  assert 950 not in [o[0] for o in d['orders']] and len(d['orders'])==3,d['orders']
  assert any(e.startswith('📜 A erfüllt einen Wunsch: Roboter in Blau') for e in d['events']),d['events']
  assert (p.stats['repairs'],p.stats['wishes'],p.stats['gifts'])==(1,1,1),p.stats
  for ws in (host,guest):await ws.close()
 print('Workshop network PASS: shared orders, cutting, two bakers per oven, paused ovens, golden tray, topping, order bonus, broken toy, repair bench, paper colour, wish bonus')
if __name__=='__main__':asyncio.run(main())
