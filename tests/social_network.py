"""Real room chat, voice frames, mute, isolation and private events over WebSocket."""
import asyncio,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from aiohttp import ClientSession, WSMsgType, WSServerHandshakeError
from aiohttp.test_utils import TestServer
from load_test import until
import server as s, voice

async def main():
 s.ROOMS.clear()
 async with TestServer(s.create_app()) as app, ClientSession() as session:
  async def connect(m):
   ws=await session.ws_connect(app.make_url('/ws'));await ws.send_json(m);return ws,await until(ws,'welcome')
  async def join_voice(w):
   ws=await session.ws_connect(app.make_url('/voice'));await ws.send_json({'room':w['room'],'token':w['token']});ready=await until(ws,'ready');assert ready['maxTalkers']==voice.MAX_TALKERS;return ws
  a,aw=await connect({'t':'create','name':'A'});b,bw=await connect({'t':'join','room':aw['room'],'name':'B'});c,cw=await connect({'t':'join','room':aw['room'],'name':'C'});d,dw=await connect({'t':'create','name':'Other room'})
  room=s.ROOMS[aw['room']];p=room.players[aw['id']];q=room.players[bw['id']]
  # User cosmetic selections cannot change the allocated appearance through resume.
  profile=(p.color,p.hat,p.skin,p.outfit)
  await a.send_json({'t':'chat','text':'<b>Hallo Nordpol</b>'});m=await until(b,'state',lambda x:any(q[3]=='<b>Hallo Nordpol</b>' for q in x['chat']));assert m['chat'][-1][1]==p.id
  assert not (await until(d,'state'))['chat'];assert not (await until(b,'state'))['chat']
  await a.send_json({'t':'emote','kind':'dab'});await until(b,'state',lambda x:any(q[0]==p.id and q[13]=='dab' for q in x['p']))
  key,x,z,f=s.SEATS[0];p.x,p.z=x,f;await a.send_json({'t':'action','kind':'sit'});await until(b,'state',lambda x:any(q[0]==p.id and q[17]==key for q in x['p']));await a.send_json({'t':'action','kind':'jump'});await until(b,'state',lambda x:any(q[0]==p.id and q[17]=='' for q in x['p']))
  p.x,p.z=10,15;p.last_action=-100;room.toys=[[99,10,15,'giftlauncher']];await a.send_json({'t':'action','kind':'pickup'});await until(b,'state',lambda x:any(q[0]==p.id and q[18]=='giftlauncher' and q[19]==6 for q in x['p']));await a.send_json({'t':'action','kind':'throw'});await until(b,'state',lambda x:any(q[0]==p.id and q[19]==5 for q in x['p']))
  # Targeted scare is delivered as an individual packet, never in the common snapshot.
  p.scare_pending=True;await until(a,'scare',lambda x:x['kind']=='krampus');assert not p.scare_pending
  async def not_kind(ws,kind,delay=.25):
   deadline=asyncio.get_running_loop().time()+delay
   while True:
    left=deadline-asyncio.get_running_loop().time()
    if left<=0: return
    try: m=await asyncio.wait_for(ws.receive(),left)
    except asyncio.TimeoutError:return
    if m.type==WSMsgType.TEXT: assert m.json().get('t')!=kind
    elif m.type==WSMsgType.BINARY: raise AssertionError('Unexpected audio')
  await not_kind(b,'scare');await not_kind(c,'scare')
  # Voice endpoint denies invalid auth and cross-origin requests.
  bad=await session.ws_connect(app.make_url('/voice'));await bad.send_json({'room':aw['room'],'token':'not-a-token'});assert (await asyncio.wait_for(bad.receive(),2)).type in (WSMsgType.CLOSE,WSMsgType.CLOSED);await bad.close()
  try:
   await session.ws_connect(app.make_url('/voice'),headers={'Origin':'https://other.invalid'});raise AssertionError('cross origin voice accepted')
  except WSServerHandshakeError as e:assert e.status==403
  va,vb,vc,vd=await asyncio.gather(*(join_voice(w) for w in [aw,bw,cw,dw]))
  data=bytes([128])*voice.FRAME
  async def recv(ws,who):
   m=await asyncio.wait_for(ws.receive(),2);assert m.type==WSMsgType.BINARY,m;assert m.data==who.encode('ascii')+data
  await va.send_bytes(data);await recv(vb,p.id);await recv(vc,p.id);await not_kind(vd,'busy');await not_kind(va,'busy')
  await vb.send_json({'t':'mute','ids':[p.id],'all':False});await until(vb,'muted',lambda m:m['ids']==[p.id]);await va.send_bytes(data);await recv(vc,p.id);await not_kind(vb,'busy')
  await vb.send_json({'t':'mute','ids':[],'all':True});await until(vb,'muted',lambda m:m['all']);await vc.send_bytes(data);await recv(va,cw['id']);await not_kind(vb,'busy')
  await vb.send_json({'t':'mute','ids':[],'all':False});await until(vb,'muted',lambda m:not m['all']);await va.send_bytes(data);await recv(vb,p.id);await recv(vc,p.id)
  # A single speaker cap test; second speaker gets a busy response, no frame relay.
  old=voice.MAX_TALKERS;voice.MAX_TALKERS=1
  try:
   for peer in room.voice_peers.values():peer.last=0
   await va.send_bytes(data);await recv(vb,p.id);await recv(vc,p.id);await vc.send_bytes(data);await until(vc,'busy');await not_kind(vb,'busy',.1)
  finally:voice.MAX_TALKERS=old
  await a.close();await asyncio.sleep(.2);assert p.id not in room.voice_peers
  a,aw2=await connect({'t':'resume','room':aw['room'],'token':aw['token'],'hat':'snowman'});assert aw2['id']==aw['id'];assert (p.color,p.hat,p.skin,p.outfit)==profile;assert aw2['chat'][-1][3]=='<b>Hallo Nordpol</b>'
  await asyncio.gather(*(ws.close() for ws in [a,b,c,d,va,vb,vc,vd] if not ws.closed))
 print('Social network PASS: chat, seat, toys, private scare, voice authentication/isolation/individual mute/mute all/speaker cap, reconnect',flush=True)
if __name__=='__main__':asyncio.run(main())
