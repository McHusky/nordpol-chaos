"""Real multiplayer: accepted chaos actions, event delivery and recovery."""
import asyncio,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from aiohttp import ClientSession, WSMsgType
from aiohttp.test_utils import TestServer
from load_test import until
import server as s

async def main():
 s.ROOMS.clear()
 async with TestServer(s.create_app()) as app, ClientSession() as session:
  async def join(m):
   w=await session.ws_connect(app.make_url('/ws'));await w.send_json(m);return w,await until(w,'welcome')
  a,aw=await join({'t':'create','name':'Boxer'});b,bw=await join({'t':'join','room':aw['room'],'name':'Guest'});c,cw=await join({'t':'create','name':'Different room'})
  room=s.ROOMS[aw['room']];p=room.players[aw['id']];q=room.players[bw['id']];p.x,p.z=10,15;q.x,q.z=10,16.9
  def event(d,kind):return next((e for e in d['sfx'] if e[1]==kind),None)
  await a.send_json({'t':'input','x':0,'z':0,'a':0});await a.send_json({'t':'action','kind':'punch'})
  hit=await until(b,'state',lambda d:event(d,'bonk') is not None);evt=event(hit,'bonk');assert evt[4:6]==[p.id,q.id];assert next(x for x in hit['p'] if x[0]==q.id)[22]>0
  assert event(await until(a,'state',lambda d:event(d,'bonk') is not None),'bonk')==evt
  # Events are deltas, never played on repeat. No room-to-room leakage.
  for _ in range(3):assert all(e[0]!=evt[0] for e in (await until(b,'state'))['sfx'])
  for _ in range(3):assert not (await until(c,'state'))['sfx']
  await until(b,'state',lambda d:next(x for x in d['p'] if x[0]==q.id)[22]==0)
  p.toy='snowstorm';p.ammo=2;p.last_shot=-100;await a.send_json({'t':'action','kind':'throw'});await until(b,'state',lambda d:event(d,'snowstorm') is not None);assert p.ammo==1
  await a.send_json({'t':'action','kind':'horn'});h=await until(b,'state',lambda d:event(d,'horn') is not None);assert h['confetti'];assert event(h,'horn')[4]==p.id
  p.item='gift';await a.send_json({'t':'action','kind':'surprise'});g=await until(b,'state',lambda d:any(e[1] in ('spring','bonus','surpriseConfetti') for e in d['sfx']));assert not next(x for x in g['p'] if x[0]==p.id)[7]
  p.x,p.z=s.BOUNCE_PADS[0];p.y=p.vy=0;ss=await until(b,'state',lambda d:event(d,'springpad') is not None);assert len(ss['pads'])==4;assert next(x for x in ss['p'] if x[0]==p.id)[5]>0
  await asyncio.gather(a.close(),b.close(),c.close())
 print('Chaos network PASS: punch/knockdown, recovery, room isolation, unique SFX deltas, accepted weapon fire, horn, surprise gift and springboard',flush=True)
if __name__=='__main__':asyncio.run(main())
