"""100 live game clients plus 100 voice-relay connections, with 8 synthetic speakers."""
import asyncio, gzip, json, math, sys, time, statistics
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from aiohttp import ClientSession, TCPConnector, WSMsgType
from aiohttp.test_utils import TestServer
from load_test import until
import server as s,voice
async def main():
 s.ROOMS.clear()
 async with TestServer(s.create_app()) as app, ClientSession(connector=TCPConnector(limit=0)) as session:
  async def connect(m):
   ws=await session.ws_connect(app.make_url('/ws'),protocols=['nordpol-gzip-v1']);assert ws.protocol=='nordpol-gzip-v1';await ws.send_json(m);w=await until(ws,'welcome');return ws,w
  host,h=await connect({'t':'create','name':'Host'});games=[(host,h)]+await asyncio.gather(*(connect({'t':'join','room':h['room'],'name':f'Bot {i}'}) for i in range(99)))
  async def audio(w):
   ws=await session.ws_connect(app.make_url('/voice'));await ws.send_json({'room':w['room'],'token':w['token']});await until(ws,'ready');return ws
  voices=await asyncio.gather(*(audio(w) for _,w in games));r=s.ROOMS[h['room']];assert len(r.voice_peers)==100
  count=[0]*100;game_count=[0]*100;end=time.monotonic()+4;frames=bytes([128])*voice.FRAME;speakers=min(8,voice.MAX_TALKERS);gaps=[]
  async def voice_client(i,ws):
   async def tx():
    if i>=speakers:return
    while time.monotonic()<end:
     await ws.send_bytes(frames);await asyncio.sleep(.04)
   async def rx():
    while time.monotonic()<end:
     try:m=await asyncio.wait_for(ws.receive(),.5)
     except asyncio.TimeoutError:continue
     if m.type==WSMsgType.BINARY:assert len(m.data)==voice.FRAME+8;count[i]+=1
     else:assert m.type==WSMsgType.TEXT,m
   await asyncio.gather(tx(),rx())
  async def game_client(i,ws):
   async def tx():
    while time.monotonic()<end:
     await ws.send_json({'t':'input','x':math.sin(i),'z':math.cos(i),'a':i});await asyncio.sleep(.08)
   async def rx():
    last=None
    while time.monotonic()<end:
     try:m=await asyncio.wait_for(ws.receive(),.5)
     except asyncio.TimeoutError:continue
     assert m.type in (WSMsgType.TEXT,WSMsgType.BINARY),m
     if (json.loads(gzip.decompress(m.data)) if m.type==WSMsgType.BINARY else m.json()).get('t')=='state':
      game_count[i]+=1;t=time.monotonic()
      if i==0 and last:gaps.append(t-last)
      last=t
   await asyncio.gather(tx(),rx())
  await asyncio.gather(*(voice_client(i,ws) for i,ws in enumerate(voices)),*(game_client(i,ws) for i,(ws,_) in enumerate(games)))
  assert min(count)>30,(min(count),max(count));assert min(game_count)>=12,(min(game_count),max(game_count));print(f'Voice load PASS: 100 game + 100 voice connections, {speakers} synthetic speakers, 4 s; audio frames min/median {min(count)}/{statistics.median(count):.0f}, game snapshots min {min(game_count)}, median host gap {statistics.median(gaps)*1000:.0f} ms',flush=True)
  await asyncio.gather(*(ws.close() for ws in voices),*(ws.close() for ws,_ in games))
if __name__=='__main__':asyncio.run(main())
