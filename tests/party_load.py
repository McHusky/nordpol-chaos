"""rc.18 long load test: 100 clients play a real party with short rounds (ROUND_SECONDS) while the
server changes on its own through all eleven disciplines: preparation, contest, results, next round.
The bots walk, sprint, jump, press E, throw and dance the whole time; three of them drop out and come
back on the way. Checks: every discipline really runs, snapshots keep coming at 10 Hz for everyone,
no long stalls, the rows stay compact (rc.18 roster) and the party ends in the final."""
import argparse, asyncio, json, math, os, statistics, sys, time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))

def parse():
 a=argparse.ArgumentParser();a.add_argument('--round',type=float,default=9.);return a.parse_args()

ARGS=parse()
os.environ['ROUND_SECONDS']=str(ARGS.round)  # read by server.py on import
from aiohttp import ClientSession, TCPConnector, WSMsgType
from aiohttp.test_utils import TestServer
from load_test import until
import server as s

async def main():
 s.ROOMS.clear();assert s.ROUND==ARGS.round
 async with TestServer(s.create_app()) as app, ClientSession(connector=TCPConnector(limit=0)) as session:
  async def conn(data):
   ws=await session.ws_connect(app.make_url('/ws'));await ws.send_json(data);return ws,await until(ws,'welcome')
  host,h=await conn({'t':'create','name':'Host','duration':60});room=s.ROOMS[h['room']]
  clients=[[host,h]]+[list(x) for x in await asyncio.gather(*(conn({'t':'join','room':h['room'],'name':f'Bot {i}'}) for i in range(99)))]
  # The classic plan plays the six classics, then the other five in a random order.
  assert room.mode=='classic'
  await host.send_json({'t':'start'});await until(host,'state',lambda d:d['phase']=='free',timeout=10)
  rounds=len(s.GAMES);end_at=time.monotonic()+rounds*s.ROUND+2;started=time.monotonic()
  counts=[0]*100;payload=[0]*100;gaps=[];seen={};compact=[0,0];stop=False;bonus=set()
  async def bot(i):
   async def tx():
    n=0
    while not stop:
     ws=clients[i][0]
     if ws.closed:await asyncio.sleep(.05);continue
     a=i*.97+n*.03;
     try:
      await ws.send_json({'t':'input','x':math.sin(a),'z':math.cos(a),'a':a,'run':n%4==0})
      if n%6==0:await ws.send_json({'t':'action','kind':'interact'})
      if n%10==0:await ws.send_json({'t':'action','kind':'throw'})
      if n%25==0:await ws.send_json({'t':'action','kind':'jump'})
      if n%80==i%80:await ws.send_json({'t':'emote','kind':'dance'})
     except ConnectionResetError:pass
     n+=1;await asyncio.sleep(.075)
   async def rx():
    last=None;dropped=False
    while not stop:
     ws=clients[i][0]
     # Bots 7, 42 and 77 drop out once, mid-party, and resume their seat with their token.
     if i in (7,42,77) and not dropped and time.monotonic()>started+s.ROUND*(2+i//30):
      dropped=True;await ws.close();await asyncio.sleep(.4)
      nw,w=await conn({'t':'resume','room':h['room'],'token':clients[i][1]['token']});assert w['id']==clients[i][1]['id'];clients[i]=[nw,w];continue
     try:m=await asyncio.wait_for(ws.receive(),1)
     except asyncio.TimeoutError:continue
     if m.type in (WSMsgType.CLOSE,WSMsgType.CLOSED,WSMsgType.CLOSING):continue
     assert m.type==WSMsgType.TEXT,m.type
     d=json.loads(m.data)
     if d.get('t')!='state':continue
     counts[i]+=1;payload[i]+=len(m.data.encode());t=time.monotonic()
     if i==0:
      if last:gaps.append(t-last)
      seen.setdefault((d['round'],d['game']),set()).add(d['phase'])
      if d.get('bonus'):bonus.add(d['bonus'][0])
      compact[0]+=sum(r[1]==0 for r in d['p']);compact[1]+=1
      assert len(d['p'])==100
     last=t
   await asyncio.gather(tx(),rx())
  async def clock():
   nonlocal stop
   while time.monotonic()<end_at:await asyncio.sleep(.25)
   stop=True
  await asyncio.gather(clock(),*(bot(i) for i in range(100)))
  elapsed=time.monotonic()-started
  games=[g for (r,g),phases in sorted(seen.items()) if 'contest' in phases]
  assert sorted(games[:rounds])==sorted(s.GAMES),(games,seen)
  assert all({'free','contest','results'}<=phases for (r,_),phases in seen.items() if r<rounds),seen
  rate=[c/elapsed for c in counts]
  assert min(rate)>=6,('snapshots per second',min(rate))
  assert statistics.median(gaps)<.13 and max(gaps)<1.5,(statistics.median(gaps),max(gaps))
  assert compact[0]>0,'rows without name and look'
  print(f'{len(games)} rounds, all {len(set(games))} disciplines, in {elapsed:.0f} s with 100 clients (rounds of {s.ROUND:.0f} s, 3 reconnects): '
        f'min/median {min(rate):.1f}/{statistics.median(rate):.1f} snapshots/s per client, median interval {statistics.median(gaps)*1000:.0f} ms, '
        f'max {max(gaps)*1000:.0f} ms, {sum(payload)/1e6:.1f} MB delivered, {sum(payload)/sum(counts)/1000:.1f} kB per snapshot, bonus events: {", ".join(sorted(bonus)) or "none"}',flush=True)
  await host.send_json({'t':'stop'});await until(host,'state',lambda d:d['phase']=='final',timeout=10)
  print('Party end and final: PASS',flush=True)
  await asyncio.gather(*(c[0].close() for c in clients if not c[0].closed))

if __name__=='__main__':
 asyncio.run(main())
