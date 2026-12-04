"""Exercise expanded games over real WebSockets at deterministic server-side test positions."""
import asyncio,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from aiohttp import ClientSession
from aiohttp.test_utils import TestServer
from load_test import until
import server as s

async def main():
 s.ROOMS.clear()
 async with TestServer(s.create_app()) as app, ClientSession() as session:
  async def connect(m):
   ws=await session.ws_connect(app.make_url('/ws'));await ws.send_json(m);return ws,await until(ws,'welcome')
  host,h=await connect({'t':'create','name':'A','duration':30});guest,g=await connect({'t':'join','room':h['room'],'name':'B'})
  room=s.ROOMS[h['room']];p=room.players[h['id']];q=room.players[g['id']]
  room.mode='custom';room.playlist=['tree','gifts'];room.start(30);room._started_us=s.clock_us(s.now()-31);room.update_phase(s.now())
  assert room.game=='tree' and room.phase=='contest'
  room.ornaments=[[1,0,40,'gold']];p.x,p.z=0,40;q.x,q.z=0,40
  await host.send_json({'t':'action','kind':'interact'});await until(host,'state',lambda d:any(a[0]==p.id and a[7]=='ornament-gold' for a in d['p']))
  await guest.send_json({'t':'action','kind':'interact'});await asyncio.sleep(.2);assert q.item==''
  p.x,p.z=0,5.8;p.last_action=-100;await host.send_json({'t':'action','kind':'interact'})
  await until(host,'state',lambda d:d['treeProgress']==1 and d['treeDecorations']==['gold']);assert p.raw==35
  room._started_us=s.clock_us(s.now()-331);room.update_phase(s.now());assert room.game=='gifts' and room.phase=='contest'
  # rc.13: belt rows carry the toy kind and a broken flag; the packing table decides the paper.
  room.orders=[[1,'teddy','red'],[2,'train','green'],[3,'rocket','red']]  # no wish for this gift: plain 25 points
  room.belt_items=[[100,0,34,-29,'robot',0]];p.x,p.z=34,-27;p.last_action=-100
  await host.send_json({'t':'action','kind':'interact'});await until(host,'state',lambda d:any(a[0]==p.id and a[7]=='toy-robot' for a in d['p']))
  p.x,p.z=s.STATIONS['wrap_blue'][:2];p.last_action=-100;await host.send_json({'t':'action','kind':'interact'})
  await until(host,'state',lambda d:any(a[0]==p.id and a[16]>0 for a in d['p']))
  await until(host,'state',lambda d:any(a[0]==p.id and a[7]=='gift-blue-robot' for a in d['p']),timeout=5)
  p.x,p.z=s.STATIONS['delivery_red'][:2];p.last_action=-100;await host.send_json({'t':'action','kind':'interact'});await asyncio.sleep(.2);assert p.raw==0
  p.x,p.z=s.STATIONS['delivery_blue'][:2];p.last_action=-100;await host.send_json({'t':'action','kind':'interact'});await until(host,'state',lambda d:any(a[0]==p.id and a[8]==25 for a in d['p']))
  await host.close();await guest.close()
 print('World network PASS: unique shared ornaments, gold value, moving belt pickup, timed packing, correct sorting')
if __name__=='__main__':asyncio.run(main())
