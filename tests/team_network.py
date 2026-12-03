"""rc.9: teams and the personal Krampus switch over real WebSockets (aiohttp TestServer)."""
import asyncio, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from aiohttp import ClientSession
from aiohttp.test_utils import TestServer
from load_test import until
import server

async def main():
 server.ROOMS.clear()
 async with TestServer(server.create_app()) as app, ClientSession() as session:
  url=str(app.make_url('/ws'))
  async def connect(data):
   ws=await session.ws_connect(url);await ws.send_json(data);return ws,await until(ws,'welcome')
  host,h=await connect({'t':'create','name':'Gastgeber','duration':30});room=h['room']
  guests=[await connect({'t':'join','name':f'Gast {i}','room':room}) for i in range(4)]
  # Only the host may choose the team mode, and only in the lobby.
  await guests[0][0].send_json({'t':'teams','value':'off'});await host.send_json({'t':'teams','value':'bogus'})
  s=await until(host,'state');assert s['teamMode']=='auto' and s['teams']==[],s['teamMode']
  await host.send_json({'t':'teams','value':'2'});await until(host,'state',lambda s:s['teamMode']=='2')
  # The personal switch is accepted silently by the server.
  await guests[1][0].send_json({'t':'prefs','scareOff':True})
  room_obj=server.ROOMS[room]
  for _ in range(40):
   if room_obj.players[guests[1][1]['id']].scare_off:break
   await asyncio.sleep(.05)
  assert room_obj.players[guests[1][1]['id']].scare_off,'prefs not applied'
  await host.send_json({'t':'start'})
  s=await until(host,'state',lambda s:s['phase']=='free' and s['teams'])
  teams={p[0]:p[27] for p in s['p']}
  assert sorted(r[0] for r in s['teams'])==['green','red'] and sum(r[2] for r in s['teams'])==5,s['teams']
  assert all(t in ('red','green') for t in teams.values()),teams
  sizes=[list(teams.values()).count(k) for k in ('red','green')];assert max(sizes)-min(sizes)<=1,sizes
  await host.send_json({'t':'teams','value':'off'});s=await until(host,'state');assert s['teamMode']=='2','team mode is locked after the start'
  # A late joiner is placed into the smaller team and announced with it.
  late,l=await connect({'t':'join','name':'Spaet','room':room})
  s=await until(late,'state',lambda s:any(p[0]==l['id'] and p[27] for p in s['p']))
  mine=next(p[27] for p in s['p'] if p[0]==l['id']);assert sizes[('red','green').index(mine)]==min(sizes),(mine,sizes)
  assert any('Spaet ist dabei! · Team' in e for e in s['events']),s['events']
  # A reconnect keeps the team.
  await late.close();late,l2=await connect({'t':'resume','room':room,'token':l['token']})
  s=await until(late,'state');assert next(p[27] for p in s['p'] if p[0]==l['id'])==mine
  await host.send_json({'t':'stop'});await until(host,'state',lambda s:s['phase']=='final' and s['finalTeams'])
  await host.send_json({'t':'report'});r=await until(host,'report');assert [t['team'] for t in r['teams']] and all('team' in q for q in r['results'])
  for ws,_ in guests:await ws.close()
  await late.close();await host.close()
 print('Team network PASS: host-only team mode, lobby lock, balanced teams, late joiner, reconnect, Krampus switch, report',flush=True)

if __name__=='__main__':asyncio.run(main())
