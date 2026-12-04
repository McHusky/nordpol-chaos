"""rc.12: award ceremony, star ratings and the snowman discipline over real WebSockets."""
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
  host,h=await connect({'t':'create','name':'A','duration':30});guest,g=await connect({'t':'join','room':h['room'],'name':'B'});third,c=await connect({'t':'join','room':h['room'],'name':'C'})
  room=s.ROOMS[h['room']];p=room.players[h['id']];q=room.players[g['id']]
  # Snowman: a small ball from deep snow, it grows while rolling, progress shows its size.
  room.mode='custom';room.playlist=['snowman','tree'];room.start(30);room._started_us=s.clock_us(s.now()-31);room.update_phase(s.now())
  assert room.game=='snowman' and room.phase=='contest'
  p.x,p.z,p.a=-30.,36.,0.;p.last_action=-100
  await host.send_json({'t':'action','kind':'interact'})
  await until(host,'state',lambda d:row(d,p.id)[7]=='ball' and d['progress'][p.id][0]==s.SNOW['start'])
  await host.send_json({'t':'input','x':0,'z':1,'a':0,'run':False})
  d=await until(host,'state',lambda d:d['progress'][p.id][0]>s.SNOW['start']+.02,timeout=5)
  await host.send_json({'t':'input','x':0,'z':0,'a':0,'run':False})
  # A finished stack shows up in the snapshot for everybody.
  room.snow_seq+=1;room.snowmen.append({'id':room.snow_seq,'x':-40.,'z':30.,'a':0.,'balls':[[.8,q.id],[.6,q.id],[.45,q.id]],'deco':[q.id]})
  d=await until(guest,'state',lambda d:[-40.,30.] in [m[1:3] for m in d['snowmen']])
  assert next(m for m in d['snowmen'] if m[1]==-40.)[4:]==[[.8,.6,.45],1]
  await host.send_json({'t':'action','kind':'drop'});await until(host,'state',lambda d:row(d,p.id)[7]=='' and d['progress'][p.id][0]==0)
  # Final: the host stops the party, the winner stands on the top step and keeps facing south.
  p.total,q.total=900,400
  await host.send_json({'t':'stop'})
  d=await until(host,'state',lambda d:d['phase']=='final' and d['ceremony'] is not None)
  cer=d['ceremony'];assert cer['honours'][:2]==[[1,['A'],900],[2,['B'],400]] and cer['podium'][:2]==[[p.id,1],[q.id,2]],cer
  assert cer['played']==['snowman'] and d['snowmen']==[],cer
  x,z,top=s.PODIUM_STEPS[1];assert (round(row(d,p.id)[3],2),round(row(d,p.id)[4],2))==(round(x,2),round(z,2))
  await host.send_json({'t':'input','x':0,'z':-1,'a':0,'run':True});await asyncio.sleep(.3)
  assert (p.x,p.z,p.a)==(x,z,s.PODIUM_FACING),'the winner left the podium'
  await host.send_json({'t':'input','x':0,'z':0,'a':0,'run':False})
  # Ratings: invalid votes are ignored, valid ones are counted and land in the report.
  await guest.send_json({'t':'rate','game':'tree','stars':5});await guest.send_json({'t':'rate','game':'snowman','stars':9})
  await host.send_json({'t':'rate','game':'snowman','stars':5});await asyncio.sleep(.25);await guest.send_json({'t':'rate','game':'snowman','stars':3})
  d=await until(third,'state',lambda d:(d['ceremony'] or {}).get('ratings')=={'snowman':[0,0,1,0,1]})
  room.ceremony_at=s.now()-s.CEREMONY_BEATS[2][1]
  await until(host,'state',lambda d:row(d,p.id)[7]=='trophy1' and any(e.startswith('🥇 Sieg: A') for e in d['events']))
  await host.send_json({'t':'report'});r=await until(host,'report')
  assert r['podium'][0]==[1,['A'],900] and r['ratings']=={'snowman':{'average':4.0,'votes':2,'stars':[0,0,1,0,1]}} and isinstance(r['awards'],list),r
  for ws in (host,guest,third):await ws.close()
 print('Festive network PASS: rolling snowball, shared snowmen, podium freeze, honours, trophy, ratings and report')
if __name__=='__main__':asyncio.run(main())
