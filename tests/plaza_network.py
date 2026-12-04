"""rc.14: light stages and the top star at the tree, pop-up targets and the snow king in the
snowball fight over real WebSockets, including a pause while the targets stand."""
import asyncio,sys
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
  room.mode='custom';room.playlist=['tree','snowballs'];room.start(30);room._started_us=s.clock_us(s.now()-31);room.update_phase(s.now())
  assert (room.game,room.phase)==('tree','contest')

  async def press(ws,player,x,z):
   player.x,player.z,player.last_action=x,z,-100
   await ws.send_json({'t':'action','kind':'interact'})

  # Tree: both see the same light stage; one ornament past the threshold lights all three.
  need=s.TREEFEST['stage']+2*s.TREEFEST['perPlayer']
  d=await until(guest,'state',lambda d:(d.get('treeFest') or {}).get('need')==need)
  assert d['treeFest']['stage']==0 and d['treeFest']['star'] is None,d['treeFest']
  room.tree_count=3*need-1;p.item='ornament-gold'
  tx,tz,tr=s.STATIONS['tree'];await press(host,p,tx,tz-(tr-.3))
  d=await until(guest,'state',lambda d:d['treeFest']['stage']==3 and d['treeFest']['star'] is not None)
  assert row(d,p.id)[8]==s.ORNAMENT_VALUES['gold']+3*s.TREEFEST['stageBonus'] and row(d,q.id)[8]==0,'only the helper gets the stage bonus'
  assert any(e.startswith('✨ Lichterstufe 3 von 3!') for e in d['events']) and any('Spitzenstern ist aufgetaucht' in e for e in d['events']),d['events']
  kinds=[e[1] for e in room.sfx];assert 'treestage' in kinds and 'fanfare' in kinds,kinds
  # The guest takes the star: it leaves the ground and travels with them.
  sx,sz=d['treeFest']['star'];room.ornaments=[];await press(guest,q,sx,sz)
  d=await until(host,'state',lambda d:row(d,q.id)[7]=='topstar' and d['treeFest']['carrier']==q.id and d['treeFest']['star'] is None)
  await press(guest,q,tx,tz-(tr-.3))
  d=await until(host,'state',lambda d:d['treeFest']['placed']=='B' and row(d,q.id)[7]=='' and row(d,q.id)[8]==s.TREEFEST['star'])
  assert any(e.startswith('🌟 B setzt den Spitzenstern auf die Baumspitze!') for e in d['events']),d['events']
  assert q.stats['topstars']==1 and p.stats['ornaments']==1

  # Snowball fight: next round. Targets stand around the plaza for both players.
  room._started_us-=s.ROUND_US;room.update_phase(s.now())
  d=await until(host,'state',lambda d:d['game']=='snowballs' and d['phase']=='contest' and len(d['targets'])==s.SNOWFIGHT['targets'])
  assert d['treeFest'] is None and d['snowKing'] is None and all(t[3] in ('elf','gold') and t[4]>=0 for t in d['targets']),d['targets']
  def far_targets(extra=()):
   t=s.now()-1;room.targets=[*extra,[998,20.,0.,'elf',t],[997,-20.,0.,'elf',t],[996,0.,20.,'elf',t]][:s.SNOWFIGHT['targets']]
   while len(room.targets)<s.SNOWFIGHT['targets']:room.targets.append([990+len(room.targets),-20.,-20.,'elf',t])
  far_targets([[999,0.,-14.,'gold',s.now()-1]])
  q.x,q.z=12.,-25.;p.x,p.z,p.a,p.last_shot=0.,-18.,0.,-100;raw=p.raw
  await host.send_json({'t':'action','kind':'throw'})
  d=await until(guest,'state',lambda d:row(d,p.id)[8]==raw+s.SNOWFIGHT['points']['gold'] and 999 not in [t[0] for t in d['targets']])
  assert p.stats['targets']==1 and any(e[1]=='targethit' for e in room.sfx)
  # The best elf gets the crown; a hit on the king pays the bonus.
  p.raw=40;d=await until(guest,'state',lambda d:d['snowKing']==p.id)
  assert any(e.startswith('👑 A ist Schneeballkönig!') for e in d['events']),d['events']
  far_targets();p.x,p.z=0.,-18.;q.x,q.z,q.a,q.last_shot=0.,-22.,0.,-100;raw=q.raw
  await guest.send_json({'t':'action','kind':'throw'})
  await until(host,'state',lambda d:row(d,q.id)[8]==raw+s.SNOWFIGHT['hit']+s.SNOWFIGHT['kingBonus'])
  assert q.stats['kinghits']==1 and any(e[1]=='crown' and e[4]==q.id for e in room.sfx)
  # A pause keeps the remaining time of every target.
  born=[t[4] for t in room.targets]
  await host.send_json({'t':'pause'});await until(host,'state',lambda d:d['paused'])
  await asyncio.sleep(.6)
  await host.send_json({'t':'unpause'});await until(host,'state',lambda d:not d['paused'])
  assert all(t[4]>b+.5 for t,b in zip(room.targets,born)),'targets aged during the pause'
  # Results: no targets, no crown.
  room._started_us=s.clock_us(s.now())-s.ROUND_US-s.CONTEST_END_US-s.CLOCK_SCALE;room.update_phase(s.now())
  d=await until(guest,'state',lambda d:d['phase']=='results')
  assert d['targets']==[] and d['snowKing'] is None,(d['targets'],d['snowKing'])
  for ws in (host,guest):await ws.close()
 print('Plaza network PASS: shared light stages, helper bonus, top star spawn/carry/place, targets for both players, target hit, snow king, king bonus, paused targets, results cleanup')
if __name__=='__main__':asyncio.run(main())
