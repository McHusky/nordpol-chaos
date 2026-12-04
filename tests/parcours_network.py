"""rc.15: comets, star chains and snow bollards on the ice, treasure chests with clues in the
hunt, hurdles and lap times in the run over real WebSockets, including a pause."""
import asyncio,math,sys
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
  room.mode='custom';room.playlist=['ice','hunt','race'];room.start(30);room._started_us=s.clock_us(s.now()-31);room.update_phase(s.now())
  assert (room.game,room.phase)==('ice','contest')
  for x in (p,q): x.x,x.z=-40.,-45.

  async def press(ws,player,x,z):
   player.x,player.z,player.last_action=x,z,-100
   await ws.send_json({'t':'action','kind':'interact'})

  # Ice: both see the comet; the host catches it, then a star within the chain window.
  d=await until(guest,'state',lambda d:len(d.get('comets') or [])==1)
  c=room.comets[0];await press(host,p,c[1],c[2])
  d=await until(guest,'state',lambda d:row(d,p.id)[8]==s.ICERINK['cometPoints'] and d['comets']==[])
  assert p.stats['comets']==1 and any(e[1]=='comet' for e in room.sfx)
  st=room.stars[0];await press(host,p,st[1],st[2])
  d=await until(guest,'state',lambda d:row(d,p.id)[8]==s.ICERINK['cometPoints']+s.chain_points(s.ICERINK['star'],2))
  assert d['progress'][p.id][0]==2 and 0<d['progress'][p.id][1]<=s.ICERINK['chain'],d['progress']
  # The guest slides into a snow bollard and bounces back.
  bx,bz,br=s.ICERINK['bumpers'][0];q.x,q.z,q.slide_x,q.slide_z=bx-br-.5,bz,8.,0.;q.last_input=s.now()+5;q.mx,q.mz=1.,0.
  await until(host,'state',lambda d:any(e[1]=='bump' for e in d['sfx']))
  assert math.hypot(q.x-bx,q.z-bz)>=br+.45-1e-6
  q.mx=q.mz=0.;q.last_input=s.now()

  # Treasure hunt: both read the same clue; the guest opens the chest, a new one hides elsewhere.
  room._started_us-=s.ROUND_US;room.update_phase(s.now())
  d=await until(host,'state',lambda d:d['game']=='hunt' and d['phase']=='contest' and len(d['chests'])==1)
  assert d['comets']==[] and d['progress']=={},d['progress']
  c=room.chests[0];spot=c[6];assert d['chests'][0][6]==spot and d['chests'][0][5]>=0
  for x in (p,q): x.x,x.z=-40.,-45.
  await press(guest,q,c[1],c[2])
  d=await until(host,'state',lambda d:row(d,q.id)[8]==s.TREASURE['points'])
  assert any(e.startswith('🗝️ B hat einen Schatz gefunden: '+s.TREASURE['spots'][spot][2]) for e in d['events']),d['events']
  assert room.chests[0][6]!=spot and q.stats['chests']==1
  d=await until(guest,'state',lambda d:len(d['chests'])==1 and d['chests'][0][0]!=c[0])
  # A pause keeps the search time of the chest.
  born=room.chests[0][5]
  await host.send_json({'t':'pause'});await until(host,'state',lambda d:d['paused'])
  await asyncio.sleep(.6)
  await host.send_json({'t':'unpause'});await until(host,'state',lambda d:not d['paused'])
  assert room.chests[0][5]>born+.5,'the chest aged during the pause'

  # Run: a clean jump scores, a low run knocks the hurdle over and both see it lying.
  room._started_us-=s.ROUND_US;room.update_phase(s.now())
  d=await until(guest,'state',lambda d:d['game']=='race' and d['phase']=='contest')
  assert d['chests']==[] and d['runRecord'] is None and d['progress'][q.id]==[0,-1,0.0],d['progress']
  def runner(player,h,y):
   hx,hz,yaw,leg=h;ux,uz=math.sin(yaw),math.cos(yaw)
   player.checkpoint=(leg+1)%len(s.RACE)+len(s.RACE)
   player.x,player.z,player.y,player.vy=hx-ux*.2,hz-uz*.2,y,0.;player.mx,player.mz,player.run,player.last_input=ux,uz,True,s.now()+5
  h0=s.HURDLES['list'][0];runner(p,h0,1.)
  await until(guest,'state',lambda d:row(d,p.id)[8]==s.HURDLES['points'])
  p.mx=p.mz=0.;p.x,p.z=-40.,-45.;p.y=0.
  h1=s.HURDLES['list'][1];runner(q,h1,0.)
  d=await until(host,'state',lambda d:[e[0] for e in d['hurdles']]==[1])
  assert row(d,q.id)[22]>0 and any(e[1]=='hurdle' for e in d['sfx']),row(d,q.id)
  q.mx=q.mz=0.;q.x,q.z=-40.,-45.
  # Two laps: the second has a time, which becomes the room record for both.
  def lap(player):
   player.checkpoint=(player.checkpoint//len(s.RACE))*len(s.RACE)+len(s.RACE)-1;player.x,player.z=s.RACE[-1];player.last_input=s.now()+5
  lap(p);await until(host,'state',lambda d:d['progress'][p.id][1]>=0)
  p.x,p.z=-40.,-45.;await asyncio.sleep(.3)
  lap(p)
  d=await until(guest,'state',lambda d:d['runRecord'] is not None and d['runRecord'][0]=='A')
  assert any(e.startswith('⏱️ Neuer Rundenrekord: A · ') for e in d['events']) and p.stats['runlap']>0,d['events']
  p.x,p.z=-40.,-45.
  # Results: nothing left lying around, the record stays on the board.
  room._started_us=s.clock_us(s.now())-2*s.ROUND_US-s.CONTEST_END_US-s.CLOCK_SCALE;room.update_phase(s.now())
  d=await until(host,'state',lambda d:d['phase']=='results')
  assert d['hurdles']==[] and d['runRecord'][0]=='A',(d['hurdles'],d['runRecord'])
  for ws in (host,guest):await ws.close()
 print('Parcours network PASS: comets for both players, comet catch, star chain, bollard bounce, shared treasure clue, chest opening, new chest elsewhere, paused search time, clean hurdle jump, knocked hurdle, lap time, room record, results cleanup')
if __name__=='__main__':asyncio.run(main())
