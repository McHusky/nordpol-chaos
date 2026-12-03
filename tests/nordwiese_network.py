"""rc.11: the Nordwiese over real WebSockets (sleigh race, tree toss, Santa's gift and flight)."""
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
  # Sleigh race: everybody on the start grid, frozen during the countdown.
  room.mode='custom';room.playlist=['sleigh','treetoss'];room.start(30);room._started_us=s.clock_us(s.now()-31);room.update_phase(s.now())
  assert room.game=='sleigh' and room.phase=='contest'
  d=await until(host,'state',lambda d:d['go']>0 and d['progress'].get(p.id)==[0,0,0])
  assert all(s.on_track(*row(d,x)[3:5]) for x in (p.id,q.id))
  x0=p.x;await host.send_json({'t':'input','x':1,'z':0,'a':math.pi/2,'run':True});await asyncio.sleep(.3);assert p.x==x0,'moved during the countdown'
  await until(host,'state',lambda d:d['go']==0,timeout=5)
  await host.send_json({'t':'input','x':1,'z':0,'a':math.pi/2,'run':True})
  await until(host,'state',lambda d:row(d,p.id)[3]>x0+1.5,timeout=5)
  # The next gate counts (5 points); a boost pad starts the turbo for the guest.
  await host.send_json({'t':'input','x':0,'z':0,'a':0,'run':False})
  p.x,p.z,*_=s.track_point(s.gate_s(1))
  await until(host,'state',lambda d:d['progress'][p.id][0]==1 and row(d,p.id)[8]==5)
  q.x,q.z=s.BOOST_PADS[0]
  await until(guest,'state',lambda d:d['progress'][q.id][2]>0 and any(e[1]=='boost' for e in d['sfx']))
  # Tree toss: lined up behind the line, a fir from the pile, a charged throw lands and scores.
  room._started_us=s.clock_us(s.now()-331);room.update_phase(s.now());assert room.game=='treetoss' and room.phase=='contest'
  assert p.x<s.TOSS['line'] and q.x<s.TOSS['line']
  p.x,p.z=s.STATIONS['firpile2'][:2];p.last_action=-100
  await host.send_json({'t':'action','kind':'interact'});await until(host,'state',lambda d:row(d,p.id)[7]=='fir')
  p.x,p.z=s.TOSS['line']-2,85.5
  await host.send_json({'t':'action','kind':'charge'});await until(host,'state',lambda d:d['progress'][p.id][2]==1)
  await asyncio.sleep(.75);await host.send_json({'t':'input','x':0,'z':0,'a':math.pi/2,'run':False});await host.send_json({'t':'action','kind':'toss'})
  d=await until(host,'state',lambda d:len(d['tosses'])==1)
  assert d['tosses'][0][1]==p.id and d['tosses'][0][9]==0,d['tosses']
  d=await until(host,'state',lambda d:d['progress'][p.id][0]>20 and row(d,p.id)[8]==d['progress'][p.id][0],timeout=6)
  best=d['progress'][p.id][0]
  # Santa: a present in the lobby, then his flight right before a gift rain.
  room.reset();assert room.phase=='lobby'
  p.x,p.z=s.SANTA[0],s.SANTA[1]-1;p.last_action=-100;p.last_santa=-100
  await host.send_json({'t':'action','kind':'interact'})
  await until(host,'state',lambda d:row(d,p.id)[7]=='gift' and any(e[1]=='jingle' for e in d['sfx']))
  room.next_gift_rain=s.now()+s.SANTA_LEAD-.5
  d=await until(guest,'state',lambda d:isinstance(d['santa'],(int,float)),timeout=3)
  assert 0<=d['santa']<s.SANTA_FLIGHT_SECONDS and any('Weihnachtsmann' in e for e in d['events'])
  await host.close();await guest.close()
 print(f'Nordwiese network PASS: start grid and countdown, gate points, boost, fir pickup and a {best} m throw, Santa present and flight')
if __name__=='__main__':asyncio.run(main())
