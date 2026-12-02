"""Bounded room-scoped live audio relay. No audio persistence or external service."""
import asyncio, json, os, time
from urllib.parse import urlsplit
from aiohttp import web, WSMsgType

RATE=16000
FRAME=640  # 40 ms of signed mu-law bytes at 16 kHz
try: MAX_TALKERS=max(1,min(16,int(os.getenv('VOICE_MAX_TALKERS','8'))))
except ValueError: MAX_TALKERS=8

class Peer:
 def __init__(self,room,player,ws):
  self.room,self.player,self.ws=room,player,ws
  self.muted=set(); self.deaf=False; self.last=0.; self.credit=5.; self.refill=time.monotonic(); self.queue=asyncio.Queue(maxsize=8); self.busy_at=0.
 def offer(self,payload):
  if not self.ws.closed and not self.queue.full(): self.queue.put_nowait(payload)
 async def writer(self):
  while True:
   data=await self.queue.get()
   if isinstance(data,bytes): await asyncio.wait_for(self.ws.send_bytes(data),.4)
   else: await asyncio.wait_for(self.ws.send_json(data),.4)
 def allowed(self,t):
  self.credit=min(5.,self.credit+(t-self.refill)*25); self.refill=t
  if self.credit<1: return False
  self.credit-=1; return True

async def endpoint(request,rooms):
 origin=request.headers.get('Origin')
 if origin:
  try: valid=urlsplit(origin).netloc.lower()==request.host.lower()
  except ValueError: valid=False
  if not valid: raise web.HTTPForbidden()
 ws=web.WebSocketResponse(heartbeat=20,max_msg_size=4096,compress=False)
 await ws.prepare(request); peer=None; writer=None
 try:
  first=await asyncio.wait_for(ws.receive(),5)
  if first.type!=WSMsgType.TEXT: return ws
  m=json.loads(first.data)
  if not isinstance(m,dict) or not isinstance(m.get('room'),str) or not isinstance(m.get('token'),str): return ws
  r=rooms.get(m['room']); p=next((p for p in r.players.values() if p.token==m['token'] and p.online),None) if r else None
  if p is None: return ws
  peers=r.voice_peers
  old=peers.get(p.id)
  if old: await old.ws.close(code=4000)
  peer=peers[p.id]=Peer(r,p,ws); writer=asyncio.create_task(peer.writer()); writer.add_done_callback(lambda task: asyncio.create_task(ws.close()) if not ws.closed and not task.cancelled() else None)
  peer.offer({'t':'ready','maxTalkers':MAX_TALKERS})
  controls=[]
  async for msg in ws:
   if not p.online or r.players.get(p.id) is not p or rooms.get(r.code) is not r: break
   t=time.monotonic()
   if msg.type==WSMsgType.TEXT:
    controls=[v for v in controls if t-v<1]
    if len(controls)>=40: continue
    controls.append(t)
    try: q=json.loads(msg.data)
    except (TypeError,ValueError): continue
    if not isinstance(q,dict): continue
    if q.get('t')=='mute':
     ids=q.get('ids'); peer.muted={x for x in ids if isinstance(x,str) and x in r.players} if isinstance(ids,list) and len(ids)<=100 else set()
     peer.deaf=q.get('all') is True
     # Discard queued audio; subsequent frames follow the new filter.
     while not peer.queue.empty(): peer.queue.get_nowait()
     peer.offer({'t':'muted','all':peer.deaf,'ids':sorted(peer.muted)})
    elif q.get('t')=='stop': peer.last=0.
   elif msg.type==WSMsgType.BINARY and len(msg.data)==FRAME and peer.allowed(t):
    if t-peer.last>.5 and sum(t-q.last<.5 for q in peers.values())>=MAX_TALKERS:
     if t-peer.busy_at>1: peer.busy_at=t; peer.offer({'t':'busy'})
     continue
    peer.last=t; frame=p.id.encode('ascii')+msg.data
    for q in list(peers.values()):
     if q is not peer and q.player.online and not q.deaf and p.id not in q.muted: q.offer(frame)
 except (asyncio.TimeoutError,ConnectionError,ValueError,TypeError): pass
 finally:
  if peer and peer.room.voice_peers.get(peer.player.id) is peer: peer.room.voice_peers.pop(peer.player.id,None)
  if writer:
   writer.cancel(); await asyncio.gather(writer,return_exceptions=True)
  if not ws.closed: await ws.close()
 return ws
