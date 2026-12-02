"""Actual negotiated gzip and legacy WebSockets in the same room, 100 clients."""
import asyncio, gzip, json, math, sys, time, statistics, argparse
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from aiohttp import ClientSession, TCPConnector, WSMsgType
from aiohttp.test_utils import TestServer
from load_test import until
import server as s

async def main(seconds):
 s.ROOMS.clear()
 async with TestServer(s.create_app()) as app,ClientSession(connector=TCPConnector(limit=0)) as session:
  async def connect(m,compressed=True):
   ws=await session.ws_connect(app.make_url('/ws'),protocols=['nordpol-gzip-v1'] if compressed else [])
   assert ws.protocol==('nordpol-gzip-v1' if compressed else None)
   await ws.send_json(m);return ws,await until(ws,'welcome')
  host,h=await connect({'t':'create','name':'Host'});clients=[(host,h)]+await asyncio.gather(*(connect({'t':'join','room':h['room'],'name':f'Bot {i}'},i!=98) for i in range(99)))
  r=s.ROOMS[h['room']];assert len(r.players)==100
  positions=[(x,z) for x in range(-19,20,4) for z in range(8,40,4) if not s.blocked(x,z,1.3) and not s.blocked(x,z+1.6,1.0) and s.clear_line(x,z,x,z+1.6)]
  for i,(_,w) in enumerate(clients):
   p=r.players[w['id']];x,z=positions[(i//2)%len(positions)];p.x,p.z=x,z+(i%2)*1.6;p.a=0 if i%2==0 else math.pi
   if i%4==0:p.toy='snowstorm';p.ammo=s.TOYS[p.toy][0]
   if i%5==0:p.item='gift'
  # The host must receive a private uncompressed control on the same connection.
  r.players[h['id']].scare_pending=True
  counts=[0]*100;raw=[0]*100;wire=[0]*100;gaps=[];scares=[];kinds=set();end=time.monotonic()+seconds
  async def bot(i,ws):
   async def tx():
    n=0
    while time.monotonic()<end:
     a=0 if i%2==0 else math.pi
     await ws.send_json({'t':'input','x':math.sin(n*.013)*.3,'z':0,'a':a});
     if n%12==0:await ws.send_json({'t':'action','kind':'punch'})
     if n%36==0:await ws.send_json({'t':'action','kind':'horn'})
     if n%2==0:await ws.send_json({'t':'action','kind':'throw'})
     n+=1;await asyncio.sleep(.075)
   async def rx():
    last=None;seq=0
    while time.monotonic()<end:
     try:m=await asyncio.wait_for(ws.receive(),1)
     except asyncio.TimeoutError:continue
     if m.type==WSMsgType.BINARY:
      assert i!=99;decoded=gzip.decompress(m.data);d=json.loads(decoded);size=len(m.data);length=len(decoded)
      assert d['t']=='state'
     elif m.type==WSMsgType.TEXT:
      d=json.loads(m.data);size=length=len(m.data.encode())
      if d['t']=='scare':scares.append(i);continue
      if d['t']=='state':assert i==99
     else:raise AssertionError(m.type)
     if d['t']!='state':continue
     counts[i]+=1;wire[i]+=size;raw[i]+=length;t=time.monotonic()
     if i==0 and last:gaps.append(t-last)
     last=t
     for e in d['sfx']:
      assert e[0]>seq;seq=e[0];kinds.add(e[1])
   await asyncio.gather(tx(),rx())
  await asyncio.gather(*(bot(i,w) for i,(w,_) in enumerate(clients)))
  assert min(counts)>=seconds*3,(min(counts),seconds);assert {'punch','horn','snowstorm'}<=kinds,kinds;assert scares==[0],scares
  ratio=sum(wire)/sum(raw);assert ratio<.60,ratio
  print(f'Gzip load PASS: {seconds} s, 99 gzip + 1 legacy clients; snapshots min/median {min(counts)}/{statistics.median(counts):.0f}, median interval {statistics.median(gaps)*1000:.0f} ms; p95 {sorted(gaps)[int(.95*(len(gaps)-1))]*1000:.0f} ms; decoded {sum(raw)/1e6:.2f} MB, wire {sum(wire)/1e6:.2f} MB, reduction {(1-ratio)*100:.1f}%; private scare control PASS',flush=True)
  await asyncio.gather(*(ws.close() for ws,_ in clients))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--seconds',type=int,default=10);asyncio.run(main(p.parse_args().seconds))
