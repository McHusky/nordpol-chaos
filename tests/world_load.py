"""Local 100-client load test of the active expanded games (tree, factory, bakery, snowball fight, ice rink, treasure
hunt, hurdle run), without 30 s setup waits."""
import asyncio, json, math, statistics, sys, time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from aiohttp import ClientSession, TCPConnector, WSMsgType
from aiohttp.test_utils import TestServer
from load_test import until
import server as s

async def main():
 s.ROOMS.clear()
 async with TestServer(s.create_app()) as app, ClientSession(connector=TCPConnector(limit=0)) as session:
  async def conn(data):
   ws=await session.ws_connect(app.make_url('/ws'));await ws.send_json(data);return ws,await until(ws,'welcome')
  host,h=await conn({'t':'create','name':'Host','duration':30});room=s.ROOMS[h['room']]
  clients=[(host,h)]+await asyncio.gather(*(conn({'t':'join','room':h['room'],'name':f'Bot {i}'}) for i in range(99)))
  room.mode='custom';room.playlist=['tree','gifts','cookies','snowballs','ice','hunt','race'];room.start(60)
  for game,elapsed in [('tree',31),('gifts',331),('cookies',631),('snowballs',931),('ice',1231),('hunt',1531),('race',1831)]:
   room._started_us=s.clock_us(s.now()-elapsed);room.update_phase(s.now());assert room.game==game and room.phase=='contest'
   if game=='tree':
    # rc.14: all light stages lit and the top star out on the field for everybody to grab.
    assert len(room.ornaments)==120;room.tree_stage=3;room.spawn_top_star(s.now())
   if game=='snowballs':assert len(room.targets)==s.SNOWFIGHT['maxTargets'],room.targets
   if game=='gifts':
    # Put bots in legal walking lanes near the factory. They still send only normal controls.
    for i,(_,w) in enumerate(clients):
     p=room.players[w['id']];p.x,p.z=27+(i%15),(-27.5 if i%2 else -19.3)
   if game=='cookies':
    # rc.13: a full bakery, two trays per baker in the three ovens and the longest order list.
    assert len(room.orders)==s.BAKERY['maxOrders'],room.orders
    for i,(_,w) in enumerate(clients):
     p=room.players[w['id']];p.x,p.z=-40+(i%15),(-29.5 if i%2 else -20.5)
     for k in range(2):room.tray_seq+=1;room.trays.append([room.tray_seq,p.id,s.OVENS[(i+k)%3],'butter','star',s.now()-(i%12)])
   if game=='ice':
    # rc.15: everybody on the rink between the bollards, all comets out.
    assert len(room.comets)==s.ICERINK['maxComets'],room.comets
    cx,cz=s.ICERINK['center']
    for i,(_,w) in enumerate(clients):
     p=room.players[w['id']];a=i*.7;p.x,p.z=cx+math.sin(a)*(3+i%8),cz+math.cos(a)*(3+i%8)
   if game=='hunt':
    # rc.15: the most chests at once, the bots spread over the search circles.
    assert len(room.chests)==s.TREASURE['maxChests'],room.chests
    for i,(_,w) in enumerate(clients):
     c=room.chests[i%len(room.chests)];p=room.players[w['id']];p.x,p.z=c[3]+(i%7)-3,c[4]+(i//7%7)-3
   if game=='race':
    # rc.15: crowds running at every hurdle of their leg; the bots never jump, so hurdles keep falling.
    for i,(_,w) in enumerate(clients):
     hx,hz,yaw,leg=s.HURDLES['list'][i%len(s.HURDLES['list'])];p=room.players[w['id']]
     p.checkpoint=leg+1+len(s.RACE);p.x,p.z=hx-math.sin(yaw)*(1+i%3),hz-math.cos(yaw)*(1+i%3)
   counts=[0]*100;gaps=[];payload=[0]*100;end=time.monotonic()+8
   async def bot(i,ws):
    async def tx():
     n=0
     while time.monotonic()<end:
      a=i*.97+n*.03;await ws.send_json({'t':'input','x':math.sin(a),'z':math.cos(a),'a':a,'run':n%4==0})
      if n%6==0:await ws.send_json({'t':'action','kind':'interact'})
      if n%10==0:await ws.send_json({'t':'action','kind':'throw'})
      n+=1;await asyncio.sleep(.075)
    async def rx():
     last=None
     while time.monotonic()<end:
      try:m=await asyncio.wait_for(ws.receive(),1)
      except asyncio.TimeoutError:continue
      assert m.type==WSMsgType.TEXT
      d=json.loads(m.data)
      if d.get('t')=='state' and d['phase']=='contest' and d['game']==game:
       if game=='tree':assert len(d['ornaments'])==120 and d['treeFest']['stage']==3
       if game=='snowballs':assert len(d['targets'])<=s.SNOWFIGHT['maxTargets']
       if game=='cookies':assert len(d['orders'])==s.BAKERY['maxOrders'] and len(d['progress'])<=100
       if game=='ice':assert len(d['comets'])<=s.ICERINK['maxComets'] and len(d['progress'])<=100
       if game=='hunt':assert len(d['chests'])<=s.TREASURE['maxChests']
       if game=='race':assert len(d['hurdles'])<=len(s.HURDLES['list']) and len(d['progress'])<=100
       counts[i]+=1;payload[i]+=len(m.data.encode());t=time.monotonic()
       if i==0 and last:gaps.append(t-last)
       last=t
    await asyncio.gather(tx(),rx())
   await asyncio.gather(*(bot(i,ws) for i,(ws,_) in enumerate(clients)))
   assert min(counts)>=24,(game,min(counts))
   print(f'{game}: 100 active clients, 8 s, min/median snapshots {min(counts)}/{statistics.median(counts):.0f}, median interval {statistics.median(gaps)*1000:.0f} ms, max {max(gaps)*1000:.0f} ms, {sum(payload)/1e6:.2f} MB',flush=True)
  await asyncio.gather(*(ws.close() for ws,_ in clients))
 print('Expanded world load PASS')
if __name__=='__main__':asyncio.run(main())
