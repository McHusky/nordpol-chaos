"""Local 100-client load test of the active expanded games (tree, factory, bakery, snowball fight with snow forts,
ice rink, treasure hunt, hurdle run, the estimate of the quiz show) and of 100 sleds on the Rodelhang in the
lobby, without 30 s setup waits."""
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
  room.mode='custom';room.playlist=['tree','gifts','cookies','snowballs','ice','hunt','race','quiz'];room.start(60)
  # rc.16: the quiz phase starts one second into its sixth question, the estimate on the number line.
  estimate=(s.FREE_US-(-s.ESTIMATE_INDEX*(s.CONTEST_END_US-s.FREE_US)//s.QUIZ_SLOTS))/s.CLOCK_SCALE+1
  for game,elapsed in [('tree',31),('gifts',331),('cookies',631),('snowballs',931),('ice',1231),('hunt',1531),('race',1831),('quiz',2100+estimate)]:
   room._started_us=s.clock_us(s.now()-elapsed);room.update_phase(s.now());assert room.game==game and room.phase=='contest'
   if game=='tree':
    # rc.14: all light stages lit and the top star out on the field for everybody to grab.
    assert len(room.ornaments)==120;room.tree_stage=3;room.spawn_top_star(s.now())
   if game=='snowballs':
    assert len(room.targets)==s.SNOWFIGHT['maxTargets'],room.targets
    # rc.16: half the forts damaged or down; the bots crowd around the walls and keep bumping into them.
    for i in range(0,len(s.FORT_BLOCKS),2):room.fort_hp[i]=i%4;room.fort_down.update({i:s.now()} if i%4==0 else {})
    for i,(_,w) in enumerate(clients):
     bx,bz,_,_=s.FORT_BLOCKS[i%len(s.FORT_BLOCKS)];r=math.hypot(bx,bz);p=room.players[w['id']];p.x,p.z=bx*(1-(1.3+i%3*.4)/r),bz*(1-(1.3+i%3*.4)/r)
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
   if game=='quiz':
    # rc.16: everybody spread along the number line, pressing E like the others. Without the results
    # and free phases of a real match the E cooldown from the race would still run, so it is reset.
    assert room.quiz_index==s.ESTIMATE_INDEX and room.quiz_estimate is not None
    (x0,z0),(x1,_)=s.QUIZSHOW['line']['from'],s.QUIZSHOW['line']['to']
    for i,(_,w) in enumerate(clients):
     p=room.players[w['id']];p.x,p.z=x0+(x1-x0)*i/99,z0+(i%3-1)*.6;p.last_action=-100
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
       if game=='snowballs':assert len(d['forts'])<=len(s.FORT_BLOCKS)
       if game=='quiz':assert d['quiz']['estimate'] and len(d['progress'])<=100
       counts[i]+=1;payload[i]+=len(m.data.encode());t=time.monotonic()
       if i==0 and last:gaps.append(t-last)
       last=t
    await asyncio.gather(tx(),rx())
   await asyncio.gather(*(bot(i,ws) for i,(ws,_) in enumerate(clients)))
   assert min(counts)>=24,(game,min(counts))
   print(f'{game}: 100 active clients, 8 s, min/median snapshots {min(counts)}/{statistics.median(counts):.0f}, median interval {statistics.median(gaps)*1000:.0f} ms, max {max(gaps)*1000:.0f} ms, {sum(payload)/1e6:.2f} MB',flush=True)
  # rc.16: the bots pressed E all over the line; their guesses are fixed and scored after the whistle.
  assert sum(p.answered==s.ESTIMATE_INDEX for p in room.players.values())>=90
  # rc.17: back in the lobby, all 100 on sleds packed onto the Rodelhang, steering and sprinting.
  room.reset();assert room.phase=='lobby'
  tx,tz=s.HILL['top']
  for i,(_,w) in enumerate(clients):
   p=room.players[w['id']];p.x,p.z=tx-(i%10)*1.4,tz-3.6+(i//10)*.8;p.sled=True
  counts=[0]*100;gaps=[];payload=[0]*100;end=time.monotonic()+8
  async def rider(i,ws):
   async def tx_():
    n=0
    while time.monotonic()<end:
     a=-math.pi/2+math.sin(i+n*.1)*.8;await ws.send_json({'t':'input','x':math.sin(a),'z':math.cos(a),'a':a,'run':n%3==0})
     n+=1;await asyncio.sleep(.075)
   async def rx():
    last=None
    while time.monotonic()<end:
     try:m=await asyncio.wait_for(ws.receive(),1)
     except asyncio.TimeoutError:continue
     assert m.type==WSMsgType.TEXT
     d=json.loads(m.data)
     if d.get('t')=='state' and d['phase']=='lobby':
      assert len(d['sleds'])==100,len(d['sleds'])
      counts[i]+=1;payload[i]+=len(m.data.encode());t=time.monotonic()
      if i==0 and last:gaps.append(t-last)
      last=t
   await asyncio.gather(tx_(),rx())
  await asyncio.gather(*(rider(i,ws) for i,(ws,_) in enumerate(clients)))
  assert min(counts)>=24,('sleds',min(counts))
  assert max(p.stats.get('sledspeed',0) for p in room.players.values())>30
  print(f'sleds: 100 riders on the Rodelhang, 8 s, min/median snapshots {min(counts)}/{statistics.median(counts):.0f}, median interval {statistics.median(gaps)*1000:.0f} ms, max {max(gaps)*1000:.0f} ms, {sum(payload)/1e6:.2f} MB',flush=True)
  await asyncio.gather(*(ws.close() for ws,_ in clients))
 print('Expanded world load PASS')
if __name__=='__main__':asyncio.run(main())
