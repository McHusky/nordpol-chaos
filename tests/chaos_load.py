"""Short burst test for 100 real WebSocket clients with active chaos and audio events."""
import asyncio,math,statistics,sys,time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from aiohttp import ClientSession,TCPConnector,WSMsgType
from aiohttp.test_utils import TestServer
from load_test import until
import server as s
async def main():
 s.ROOMS.clear()
 async with TestServer(s.create_app()) as app,ClientSession(connector=TCPConnector(limit=0)) as session:
  async def connect(m):
   ws=await session.ws_connect(app.make_url('/ws'));await ws.send_json(m);return ws,await until(ws,'welcome')
  host,h=await connect({'t':'create','name':'Host'});clients=[(host,h)]+await asyncio.gather(*(connect({'t':'join','room':h['room'],'name':f'Bot {i}'}) for i in range(99)));r=s.ROOMS[h['room']]
  # Reproducible, walkable locations with pairs at short range. Only ordinary
  # action/input packets are sent by the clients after initial setup.
  positions=[(x,z) for x in range(-19,20,4) for z in range(8,40,4) if not s.blocked(x,z,1.3) and not s.blocked(x,z+1.6,1.0) and s.clear_line(x,z,x,z+1.6)]
  assert len(positions)>=20
  for i,(_,w) in enumerate(clients):
   p=r.players[w['id']];x,z=positions[(i//2)%len(positions)];p.x,p.z=x,z+(i%2)*1.6;p.a=0 if i%2==0 else math.pi
   if i%4==0:p.toy='snowstorm';p.ammo=s.TOYS[p.toy][0]
   if i%5==0:p.item='gift'
  counts=[0]*100;payload=[0]*100;gaps=[];kinds=set();end=time.monotonic()+6
  async def bot(i,ws):
   async def tx():
    n=0
    while time.monotonic()<end:
     a=0 if i%2==0 else math.pi
     await ws.send_json({'t':'input','x':0,'z':0,'a':a});
     if n%12==0:await ws.send_json({'t':'action','kind':'punch'})
     if n%36==0:await ws.send_json({'t':'action','kind':'horn'})
     if n%20==0:await ws.send_json({'t':'action','kind':'surprise'})
     if n%2==0:await ws.send_json({'t':'action','kind':'throw'})
     n+=1;await asyncio.sleep(.075)
   async def rx():
    last=None;seq=0
    while time.monotonic()<end:
     try:m=await asyncio.wait_for(ws.receive(),1)
     except asyncio.TimeoutError:continue
     assert m.type==WSMsgType.TEXT,m
     d=m.json()
     if d['t']!='state':continue
     counts[i]+=1;payload[i]+=len(m.data.encode());t=time.monotonic()
     if i==0 and last:gaps.append(t-last)
     last=t
     for e in d['sfx']:
      assert e[0]>seq;seq=e[0];kinds.add(e[1])
   await asyncio.gather(tx(),rx())
  await asyncio.gather(*(bot(i,w) for i,(w,_) in enumerate(clients)))
  assert min(counts)>=18,min(counts);assert {'punch','bonk','horn','snowstorm'}<=kinds,kinds
  print(f'Chaos load PASS: 100 clients, 6 s, min/median snapshots {min(counts)}/{statistics.median(counts):.0f}, median interval {statistics.median(gaps)*1000:.0f} ms, {sum(payload)/1e6:.2f} MB; SFX {sorted(kinds)}',flush=True)
  await asyncio.gather(*(ws.close() for ws,_ in clients))
if __name__=='__main__':asyncio.run(main())
