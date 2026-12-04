"""rc.16: the quiz show (speed bonus, the estimate on the number line with its reveal) and the snow
forts in the snowball fight over real WebSockets, including a pause."""
import asyncio,math,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from aiohttp import ClientSession
from aiohttp.test_utils import TestServer
from load_test import until
import server as s

def row(d,pid): return next(a for a in d['p'] if a[0]==pid)
SPAN=s.CONTEST_END_US-s.FREE_US
SLOT5=s.FREE_US-(-s.ESTIMATE_INDEX*SPAN//s.QUIZ_SLOTS)
(X0,Z0),_=s.QUIZSHOW['line']['from'],s.QUIZSHOW['line']['to']
SF=s.SNOWFORTS

async def main():
 s.ROOMS.clear()
 async with TestServer(s.create_app()) as app, ClientSession() as session:
  async def connect(m):
   ws=await session.ws_connect(app.make_url('/ws'));await ws.send_json(m);return ws,await until(ws,'welcome')
  host,h=await connect({'t':'create','name':'A','duration':30});guest,g=await connect({'t':'join','room':h['room'],'name':'B'})
  room=s.ROOMS[h['room']];p=room.players[h['id']];q=room.players[g['id']]
  room.mode='custom';room.playlist=['quiz','snowballs'];room.start(30);room._started_us=s.clock_us(s.now()-31);room.update_phase(s.now())
  assert (room.game,room.phase,room.quiz_index)==('quiz','contest',0)
  for x in (p,q): x.x,x.z=-40.,-45.

  async def press(ws,player,x,z):
   player.x,player.z,player.last_action=x,z,-100
   await ws.send_json({'t':'action','kind':'interact'})

  # Quiz: both see question 1 of 6 with its age; a quick right answer earns the speed bonus.
  d=await until(guest,'state',lambda d:(d.get('quiz') or {}).get('index')==0)
  assert d['quiz']['window']==round(SPAN/s.QUIZ_SLOTS/s.CLOCK_SCALE,2) and 0<=d['quiz']['age']<5,d['quiz']
  c=room.quiz_correct(room.quiz_order[0]);await press(host,p,*s.STATIONS[s.QUIZ_STATIONS[c]][:2])
  d=await until(guest,'state',lambda d:row(d,p.id)[8]>0)
  bonus=p.stats.get('speedy',0)
  assert 0<bonus<=s.QUIZSHOW['speed'] and row(d,p.id)[8]==s.QUIZSHOW['points']+bonus,(bonus,row(d,p.id))
  p.x,p.z=-40.,-45.

  # The sixth question is the estimate: both get the same question and scale; E on the line fixes a guess.
  room._started_us=s.clock_us(s.now())-SLOT5-1_000_000
  d=await until(host,'state',lambda d:(d.get('quiz') or {}).get('index')==s.ESTIMATE_INDEX)
  text,answer,lo,hi,step,unit=s.ESTIMATES[room.quiz_estimate]
  assert d['quiz']=={'index':5,'text':text,'answers':[],'estimate':[lo,hi,step,unit]},d['quiz']
  d=await until(guest,'state',lambda d:(d.get('quiz') or {}).get('index')==s.ESTIMATE_INDEX)
  assert d['quiz']['estimate']==[lo,hi,step,unit]
  await press(guest,q,s.estimate_x(answer,lo,hi),Z0)
  d=await until(host,'state',lambda d:d['progress'][q.id][1]==s.ESTIMATE_INDEX)
  assert d['progress'][q.id][2]==answer and any(e[1]=='lockin' for e in d['sfx']),d['progress']
  await press(host,p,*s.STATIONS['answerB'][:2]);await asyncio.sleep(.25)
  assert p.answered==0,'the answer fields do nothing during the estimate'
  await press(host,p,X0,Z0)
  d=await until(guest,'state',lambda d:d['progress'][p.id][1]==s.ESTIMATE_INDEX)
  assert d['progress'][p.id][2]==lo and row(d,q.id)[8]==0,'scored only after the whistle'
  for x in (p,q): x.x,x.z=-40.,-45.

  # Results: the guess counts double, both see the answer and the closest guess, a bell rings.
  room._started_us=s.clock_us(s.now())-s.CONTEST_END_US-100_000
  d=await until(guest,'state',lambda d:d['phase']=='results')
  best=s.estimate_points(answer,answer,lo,hi)[0]
  assert d['quizReveal']=={'index':5,'estimate':[lo,hi,step,unit],'answer':answer,'best':[['B',answer],['A',lo]]},d['quizReveal']
  assert row(d,q.id)[8]==2*best and q.stats['bullseyes']==1,(row(d,q.id),q.stats)
  u=' '+unit if unit else ''
  assert f'📏 Schätzfrage: {s.german_number(answer)}{u} · am nächsten: B ({s.german_number(answer)}{u})' in d['events'],d['events']
  assert any(e[1]=='bell' for e in d['sfx']),'the bell survives the end of the contest'

  # Snowball fight: fresh forts, a thrown ball hits a block, both see the damage.
  room._started_us=s.clock_us(s.now())-s.ROUND_US-s.FREE_US-1_000_000
  d=await until(host,'state',lambda d:d['game']=='snowballs' and d['phase']=='contest')
  assert d['forts']==[] and d['quiz'] is None and d['quizReveal'] is None,(d['forts'],d['quiz'])
  # Targets hide for now (visible far in the future), so nothing else is in the way.
  room.targets=[[900+i,-30.,-20.-3*i,'elf',s.now()+1000] for i in range(room.target_count())]
  bx,bz,_,_=s.FORT_BLOCKS[7];r=math.hypot(bx,bz);ux,uz=bx/r,bz/r
  p.x,p.z,p.y,p.a=bx-ux*8,bz-uz*8,0.,math.atan2(ux,uz);p.last_shot=-100
  await host.send_json({'t':'action','kind':'throw'})
  d=await until(guest,'state',lambda d:d['forts']==[[7,SF['hp']-1,-1]])
  assert any(e[1]=='snowhit' for e in d['sfx']) and row(d,p.id)[8]==0,'a block takes the hit, no points'
  p.x,p.z=-40.,-45.
  # A low ball brings the damaged block down; both see the heap.
  room.fort_hp[7]=1;room.shots+=1;room.projectiles.append([room.shots,p.id,bx-ux,bz-uz,.5,ux*21,uz*21,2.1,'snowball',0])
  d=await until(guest,'state',lambda d:any(f[0]==7 and f[1]==0 for f in d['forts']))
  assert any(e[1]=='crumble' for e in d['sfx']) and 0<=d['forts'][0][2]<2,d['forts']
  # The guest walks into a standing block of the next fort and stops at the wall.
  cx,cz,_,_=s.FORT_BLOCKS[12];rc=math.hypot(cx,cz)
  q.x,q.z=cx-cx/rc*2,cz-cz/rc*2;q.mx,q.mz,q.run,q.last_input=cx/rc,cz/rc,True,s.now()+5
  await asyncio.sleep(.6)
  assert math.hypot(q.x-cx,q.z-cz)>=SF['radius']+.45-1e-6,(q.x,q.z)
  q.mx=q.mz=0.;q.run=False;q.last_input=s.now()
  # E next to the heap rebuilds it: +3 for the guest, both see the fort whole again.
  await press(guest,q,bx-ux*1.5,bz-uz*1.5)
  d=await until(host,'state',lambda d:row(d,q.id)[8]==SF['build'])  # the host's queue still holds fresh-fort states
  assert d['forts']==[] and q.stats['forts']==1 and any(e[1]=='snowstack' for e in d['sfx']),(row(d,q.id),q.stats)
  q.x,q.z=-40.,-45.
  # A pause keeps the time until a collapsed block rebuilds itself.
  room.fort_hp[9]=0;room.fort_down[9]=s.now();down=room.fort_down[9]
  await host.send_json({'t':'pause'});await until(host,'state',lambda d:d['paused'])
  await asyncio.sleep(.6)
  await host.send_json({'t':'unpause'});await until(host,'state',lambda d:not d['paused'])
  assert room.fort_down[9]>down+.5,'the heap aged during the pause'

  # Results: the forts stand again for the next fight.
  room._started_us=s.clock_us(s.now())-s.ROUND_US-s.CONTEST_END_US-s.CLOCK_SCALE
  d=await until(guest,'state',lambda d:d['phase']=='results' and d['game']=='snowballs')
  assert d['forts']==[] and room.fort_hp==[SF['hp']]*len(s.FORT_BLOCKS) and room.fort_down=={},d['forts']
  for ws in (host,guest):await ws.close()
 print('Arena network PASS: six quiz questions with age, speed bonus, shared estimate, lock-in on the line, answer fields idle during the estimate, doubled estimate points, shared reveal with the closest guess, bell after the whistle, fresh forts, block hit by a thrown ball, collapse, wall stops a walker, rebuild with E, paused rebuild time, results cleanup')
if __name__=='__main__':asyncio.run(main())
