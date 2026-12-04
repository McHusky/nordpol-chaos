"""rc.17: the Rodelhang over real WebSockets (take a sled, ride downhill, both see it, get off,
the contest ends every ride)."""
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
  # Lobby: E at the top rack takes a sled; both clients see who rides and hear it.
  (rx,rz)=s.SLED_RACKS[0];p.x,p.z=rx,rz-1;p.last_action=-100
  await host.send_json({'t':'action','kind':'interact'})
  d=await until(guest,'state',lambda d:d['sleds']==[p.id] and any(e[1]=='sled' and e[4]==p.id for e in d['sfx']))
  await until(host,'state',lambda d:d['sleds']==[p.id])
  # Downhill towards west: the slope pulls even without input, steering works on the way.
  tx,tz=s.HILL['top'];p.x,p.z=tx-.5,tz
  await host.send_json({'t':'input','x':-1,'z':0,'a':-math.pi/2,'run':True})
  d=await until(guest,'state',lambda d:row(d,p.id)[3]<tx-8,timeout=5)
  assert abs(row(d,p.id)[4]-tz)<.5 and p.stats.get('sledspeed',0)>30,(row(d,p.id),p.stats)
  fast=p.stats['sledspeed']
  # Getting off returns the sled; the guest takes one at the bottom rack in the meantime.
  await host.send_json({'t':'input','x':0,'z':0,'a':0,'run':False})
  p.last_action=-100;await host.send_json({'t':'action','kind':'interact'})
  await until(guest,'state',lambda d:d['sleds']==[])
  (bx,bz)=s.SLED_RACKS[1];q.x,q.z=bx,bz+1;q.last_action=-100
  await guest.send_json({'t':'action','kind':'interact'})
  await until(host,'state',lambda d:d['sleds']==[q.id])
  # The match starts: preparation keeps the sled, the contest ends the ride for everybody.
  room.mode='custom';room.playlist=['snowballs'];room.start(30);room.update_phase(s.now())
  assert room.phase=='free'
  q.x,q.z=bx,bz+1;q.last_action=-100
  if not q.sled: await guest.send_json({'t':'action','kind':'interact'})
  await until(guest,'state',lambda d:d['phase']=='free' and d['sleds']==[q.id])
  room._started_us=s.clock_us(s.now()-s.FREE_US/s.CLOCK_SCALE-.1);room.update_phase(s.now())
  assert room.phase=='contest'
  await until(host,'state',lambda d:d['phase']=='contest' and d['sleds']==[])
  assert not q.sled
  await host.close();await guest.close()
 print(f'Rodelhang network PASS: sled from the top rack seen by both, {fast} km/h downhill, off again, sled in preparation, contest ends the ride')
if __name__=='__main__':asyncio.run(main())
