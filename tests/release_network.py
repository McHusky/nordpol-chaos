"""Actual WebSocket protocol test using aiohttp's local TestServer."""
import asyncio, json, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from aiohttp import ClientSession, WSServerHandshakeError
from aiohttp.test_utils import TestServer
from load_test import until
import server
async def main():
 server.ROOMS.clear()
 async with TestServer(server.create_app()) as app, ClientSession() as session:
  url=str(app.make_url('/ws'))
  try:
   await session.ws_connect(url,headers={'Origin':'https://other.invalid'})
   raise AssertionError('Cross-origin socket accepted')
  except WSServerHandshakeError as e: assert e.status==403
  async def connect(data):
   ws=await session.ws_connect(url);await ws.send_json(data);return ws,await until(ws,'welcome')
  host,h=await connect({'t':'create','name':'Gastgeber','duration':240});room=h['room']
  guest,g=await connect({'t':'join','name':'Gast','room':room})
  await guest.send_json({'t':'lock','value':True});await guest.send_json({'t':'mode','value':'shuffle'});ss=await until(host,'state');assert not ss['locked'] and ss['mode']=='classic'
  await host.send_json({'t':'mode','value':'custom'});await host.send_json({'t':'playlist','value':['race','quiz']});await until(host,'state',lambda s:s['mode']=='custom' and s['playlist']==['race','quiz']);await host.send_json({'t':'playlist','value':[]});assert 'Disziplin' in (await until(host,'error'))['message']
  await host.send_json({'t':'lock','value':True});await until(host,'state',lambda s:s['locked'])
  stranger=await session.ws_connect(url);await stranger.send_json({'t':'join','room':room,'name':'Stranger'});assert 'gesperrt' in (await until(stranger,'error'))['message'];await stranger.close()
  await guest.close();guest,g2=await connect({'t':'resume','room':room,'token':g['token']});assert g2['id']==g['id']
  await host.send_json({'t':'start'});await until(host,'state',lambda s:s['phase']=='free')
  await host.send_json({'t':'pause'});before=await until(host,'state',lambda s:s['paused']);await asyncio.sleep(1.15);after=await until(host,'state',lambda s:s['paused']);assert before['remaining']==after['remaining']
  await until(guest,'state',lambda s:s['paused']);await guest.send_json({'t':'unpause'});await guest.send_json({'t':'ping','id':99});await until(guest,'pong',lambda d:d['id']==99);assert (await until(guest,'state'))['paused']
  await host.send_json({'t':'unpause'});await until(host,'state',lambda s:not s['paused'])
  await host.send_json({'t':'kick','id':g['id']});assert 'entfernt' in (await until(guest,'removed'))['message'];await guest.close()
  removed=await session.ws_connect(url);await removed.send_json({'t':'resume','room':room,'token':g['token']});assert 'abgelaufen' in (await until(removed,'error'))['message'];await removed.close()
  await host.send_json({'t':'stop'});await until(host,'state',lambda s:s['phase']=='final');await host.send_json({'t':'report'});r=await until(host,'report');assert r['room']==room and r['durationMinutes']==240 and r['results'][0]['name']=='Gastgeber'
  await host.send_json({'t':'reset'});await until(host,'state',lambda s:s['phase']=='lobby');await host.send_json({'t':'leave'});await asyncio.sleep(.2);assert room not in server.ROOMS;await host.close()
 print('Release network PASS: Origin, roles, lock, resume, pause, kick, report, reset')
if __name__=='__main__':asyncio.run(main())
