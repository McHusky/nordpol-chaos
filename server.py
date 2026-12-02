"""Christmas Chaos: server-authoritative, in-memory multiplayer game."""
import asyncio, json, math, os, random, secrets, time, logging
from pathlib import Path
from aiohttp import web, WSMsgType

ROOT = Path(__file__).parent / 'public'
PORT = int(os.getenv('PORT','8080'))
MAX_ROOMS = int(os.getenv('MAX_ROOMS','8'))
MAX_PLAYERS = 100
TICK = 1/20
SNAP = 1/10
ROUND = float(os.getenv('ROUND_SECONDS','300'))
DURATIONS = (30,60,120,240)
GAMES = ['tree','cookies','gifts','snowballs','snowman','ice']
# x,z,radius: the shared world uses the same coordinates on server and browser.
STATIONS = {
 'ornaments':(-9,6,2.4),'tree':(0,0,4.0),
 'flour':(-22,-7,2.5),'oven':(-28,-7,2.5),'cookies':(-34,-7,2.5),
 'toys':(22,-7,2.5),'wrap':(28,-7,2.5),'delivery':(34,-7,2.5),
 'snowpile':(-26,20,3),'snowman':(-12,23,3),
 'chaos':(8,8,2.5),'ice':(23,22,10),
}
# Physical footprints of buildings, tree trunk and props (axis aligned).
OBSTACLES = [(-28,-19,8,7),(28,-19,8,7),(-35,13,5,4),(35,5,5,4),(0,0,1.3,1.3),(-10,-24,5,4),(10,-24,5,4)]
COLORS = ['#d44e47','#3da66d','#4d91db','#ad76de','#f0af41','#ea78a7','#34bfc0','#e8e2d4']
ROOMS = {}
LOG = logging.getLogger('christmas')

def now(): return time.monotonic()
def clamp(v,a,b): return max(a,min(b,v))
def near(p,s):
 x,z,r=STATIONS[s]; return (p.x-x)**2+(p.z-z)**2 <= r*r

def clean_name(value):
 if not isinstance(value,str): return 'Wichtel'
 return ''.join(c for c in value.strip() if c.isprintable())[:20] or 'Wichtel'

def spawn():
 a=random.uniform(0,math.tau); r=random.uniform(5,9)
 return math.cos(a)*r,math.sin(a)*r

class Player:
 def __init__(self,name,color,ws):
  self.id=secrets.token_hex(4); self.token=secrets.token_urlsafe(24)
  self.name=clean_name(name); self.color=color if color in COLORS else random.choice(COLORS)
  self.ws=ws; self.offline=0; self.x,self.z=spawn(); self.y=0.; self.vy=0.; self.a=0.
  self.mx=self.mz=0.; self.run=False; self.last_input=now(); self.kx=self.kz=0.
  self.item=''; self.raw=self.total=0; self.last_action=self.last_shot=self.last_push=0.
  self.joined=now()
 @property
 def online(self): return self.ws is not None and not self.ws.closed
 def data(self):
  return [self.id,self.name,self.color,round(self.x,2),round(self.z,2),round(self.y,2),round(self.a,2),self.item,self.raw,self.total,int(self.online)]

class Room:
 def __init__(self,code,p,duration):
  self.code=code; self.players={p.id:p}; self.host=p.id; self.duration=duration
  self.started=None; self.phase='lobby'; self.round=-1; self.game='tree'; self.projectiles=[]; self.stars=[]
  self.last_active=now(); self.round_end=0; self.events=[]; self.shots=0; self.last_awarded=-1
  self.last_result=[]
 def emit(self,text): self.events.append(str(text)[:150]); self.events=self.events[-6:]
 def reset(self):
  self.started=None; self.phase='lobby'; self.round=-1; self.last_awarded=-1; self.game='tree'; self.projectiles=[]; self.stars=[]; self.last_result=[]
  for p in self.players.values():
   p.total=p.raw=0; p.item=''; p.x,p.z=spawn(); p.kx=p.kz=0
 def start(self,d):
  if d not in DURATIONS: return
  self.reset(); self.duration=d; self.started=now(); self.emit('Die Weihnachtsolympiade beginnt!')
 def award(self):
  if self.round<0 or self.last_awarded==self.round: return
  self.last_awarded=self.round
  ranked=sorted(self.players.values(),key=lambda p:-p.raw)
  n=len(ranked); prev=None; rank=0; result=[]
  for i,p in enumerate(ranked):
   if p.raw!=prev: rank=i; prev=p.raw
   points=0 if p.raw<=0 else max(100,round(1000*(1-rank/max(n,1))))
   p.total+=points
   if p.raw>0: result.append([p.name,p.raw,points])
  self.last_result=result[:8]
  self.emit('Runde beendet! '+(result[0][0]+' liegt vorn.' if result else 'Keine Punkte in dieser Runde.'))
 def update_phase(self,t):
  if self.started is None: return
  elapsed=t-self.started; rounds=self.duration//5
  if t>=self.started+rounds*ROUND:
   if self.phase!='final':
    self.award(); self.phase='final'; self.projectiles=[]; self.stars=[]; self.emit('Die Weihnachtsolympiade ist vorbei!')
   return
  idx=int(elapsed//ROUND); inside=elapsed-idx*ROUND
  if idx!=self.round:
   self.award(); self.round=idx; self.game=GAMES[idx%len(GAMES)]; self.phase='free'; self.projectiles=[]; self.stars=[]; self.last_result=[]
   for p in self.players.values(): p.raw=0; p.item=''
  phase='free' if inside<ROUND*.10 else 'contest' if inside<ROUND*(280/300) else 'results'
  if phase!=self.phase:
   self.phase=phase
   if phase=='contest':
    for p in self.players.values(): p.item=''
    self.projectiles=[]
    if self.game=='ice': self.stars=[self.new_star(i) for i in range(24)]
    self.emit('Disziplin gestartet!')
   elif phase=='results': self.award(); self.projectiles=[]; self.stars=[]
  self.round_end=self.started+(idx+(0.10 if phase=='free' else 280/300 if phase=='contest' else 1))*ROUND
 def new_star(self,i):
  a=random.uniform(0,math.tau); r=random.uniform(1,9)
  return [i,round(23+math.cos(a)*r,2),round(22+math.sin(a)*r,2)]
 def action(self,p,kind):
  t=now()
  if self.phase in ('results','final'): return
  if kind=='jump':
   if p.y<=.01: p.vy=5.5
   return
  if kind=='push':
   if t-p.last_push<1.1: return
   p.last_push=t; dx,dz=math.sin(p.a),math.cos(p.a)
   for q in self.players.values():
    if q is p or not q.online: continue
    x,z=q.x-p.x,q.z-p.z
    if x*x+z*z<3.2**2 and x*dx+z*dz>0: q.kx+=dx*7; q.kz+=dz*7
   return
  if kind=='throw':
   if t-p.last_shot<.48 or len(self.projectiles)>=400: return
   p.last_shot=t; dx,dz=math.sin(p.a),math.cos(p.a); self.shots+=1
   item=p.item if p.item and (self.phase!='contest' or self.game=='snowballs') else 'snowball'
   if item==p.item: p.item=''
   self.projectiles.append([self.shots,p.id,p.x+dx*.9,p.z+dz*.9,p.y+1.15,dx*21,dz*21,2.1,item,0])
   return
  if kind!='interact' or t-p.last_action<.33: return
  p.last_action=t
  if self.phase!='contest':
   if near(p,'chaos'): p.item='' if p.item else 'gift'
   return
  g=self.game
  if g=='tree':
   if p.item=='ornament' and near(p,'tree'): p.raw+=10; p.item=''
   elif not p.item and near(p,'ornaments'): p.item='ornament'
  elif g=='cookies':
   if p.item=='cookie' and near(p,'cookies'): p.raw+=15; p.item=''
   elif p.item=='dough' and near(p,'oven'): p.item='cookie'
   elif not p.item and near(p,'flour'): p.item='dough'
  elif g=='gifts':
   if p.item=='gift' and near(p,'delivery'): p.raw+=15; p.item=''
   elif p.item=='toy' and near(p,'wrap'): p.item='gift'
   elif not p.item and near(p,'toys'): p.item='toy'
  elif g=='snowman':
   if p.item=='snow' and near(p,'snowman'): p.raw+=10; p.item=''
   elif not p.item and near(p,'snowpile'): p.item='snow'
  elif g=='ice':
   for i,s in enumerate(self.stars):
    if (p.x-s[1])**2+(p.z-s[2])**2<2.2**2:
     p.raw+=5; self.stars[i]=self.new_star(s[0]); break
 def move_axis(self,p,x,z):
  x,z=clamp(x,-43,43),clamp(z,-33,34)
  for ox,oz,hx,hz in OBSTACLES:
   if abs(x-ox)<hx+.45 and abs(z-oz)<hz+.45: return False
  p.x,p.z=x,z; return True
 def tick(self,t,dt):
  self.update_phase(t)
  for p in list(self.players.values()):
   if not p.online:
    if self.started is None and t-p.offline>90: self.players.pop(p.id,None)
    continue
   if t-p.last_input>0.6: p.mx=p.mz=0; p.run=False
   speed=9.0 if p.run else 6.0
   dx=(p.mx*speed+p.kx)*dt; dz=(p.mz*speed+p.kz)*dt
   self.move_axis(p,p.x+dx,p.z); self.move_axis(p,p.x,p.z+dz)
   decay=math.exp(-dt*5); p.kx*=decay; p.kz*=decay
   if p.y>0 or p.vy>0:
    p.y=max(0,p.y+p.vy*dt); p.vy-=15*dt
    if p.y==0: p.vy=0
  hp=self.players.get(self.host)
  if not hp or (not hp.online and t-hp.offline>45):
   online=[p for p in self.players.values() if p.online]
   if online: self.host=min(online,key=lambda p:p.joined).id; self.emit('Neuer Gastgeber: '+self.players[self.host].name)
  keep=[]
  for s in self.projectiles:
   # Use substeps so shots cannot tunnel through nearby targets.
   hit=False
   for _ in range(2):
    h=dt/2; s[2]+=s[5]*h; s[3]+=s[6]*h; s[7]-=h; s[9]+=h; s[4]=max(.3,s[4]-.5*h)
    if abs(s[2])>44 or abs(s[3])>35 or s[7]<=0: hit=True; break
    if any(abs(s[2]-ox)<hx and abs(s[3]-oz)<hz for ox,oz,hx,hz in OBSTACLES): hit=True; break
    for p in self.players.values():
     if p.id==s[1] or not p.online: continue
     if (p.x-s[2])**2+(p.z-s[3])**2<.85**2 and abs(p.y+1-s[4])<1.1:
      p.kx+=s[5]*.28; p.kz+=s[6]*.28; hit=True
      shooter=self.players.get(s[1]);
      if shooter and self.phase=='contest' and self.game=='snowballs': shooter.raw+=10
      break
    if hit: break
   if not hit: keep.append(s)
  self.projectiles=keep
  if any(p.online for p in self.players.values()): self.last_active=t
 def snapshot(self,t):
  end=self.started+(self.duration//5)*ROUND if self.started is not None else t
  return {'t':'state','room':self.code,'host':self.host,'duration':self.duration,'phase':self.phase,'game':self.game,'round':self.round+1,'rounds':self.duration//5,'remaining':max(0,math.ceil(end-t)),'phaseRemaining':max(0,math.ceil(self.round_end-t)) if self.phase not in ('lobby','final') else 0,'p':[p.data() for p in self.players.values()],'shots':[[s[0],round(s[2],2),round(s[3],2),round(s[4],2),s[8]] for s in self.projectiles],'stars':self.stars,'result':self.last_result,'events':self.events}

async def send(ws,obj):
 if not ws.closed: await ws.send_str(json.dumps(obj,separators=(',',':'),ensure_ascii=False))

async def error(ws,msg): await send(ws,{'t':'error','message':msg})

async def socket(request):
 ws=web.WebSocketResponse(heartbeat=20,max_msg_size=4096,compress=False)
 await ws.prepare(request); room=p=None; window=now(); count=0
 try:
  async for msg in ws:
   if msg.type!=WSMsgType.TEXT: continue
   t=now()
   if t-window>1: window=t; count=0
   count+=1
   if count>65: continue
   try: m=json.loads(msg.data)
   except (ValueError,TypeError): continue
   if not isinstance(m,dict): continue
   cmd=m.get('t')
   if p is None:
    if cmd not in ('create','join','resume'): continue
    if cmd=='create':
     if len(ROOMS)>=MAX_ROOMS: await error(ws,'Zu viele aktive Räume.'); continue
     code=''.join(secrets.choice('ABCDEFGHJKLMNPQRSTUVWXYZ23456789') for _ in range(5))
     while code in ROOMS: code=''.join(secrets.choice('ABCDEFGHJKLMNPQRSTUVWXYZ23456789') for _ in range(5))
     d=m.get('duration',30); d=d if type(d)==int and d in DURATIONS else 30
     p=Player(m.get('name'),m.get('color'),ws); room=ROOMS[code]=Room(code,p,d)
    else:
     code=str(m.get('room','')).upper()[:5]; room=ROOMS.get(code)
     if not room: await error(ws,'Raum nicht gefunden.'); continue
     if cmd=='resume':
      token=m.get('token'); p=next((x for x in room.players.values() if x.token==token),None)
      if p is None: await error(ws,'Sitzung abgelaufen. Bitte erneut beitreten.'); continue
      old=p.ws; p.ws=ws; p.offline=0; p.mx=p.mz=0
      if old and old is not ws and not old.closed: await old.close(code=4000,message=b'Reconnected')
     else:
      if room.phase=='final': await error(ws,'Partie beendet. Warte auf eine neue Runde.'); continue
      if len(room.players)>=MAX_PLAYERS: await error(ws,'Dieser Raum ist voll (100 Plätze).'); continue
      p=Player(m.get('name'),m.get('color'),ws); room.players[p.id]=p; room.emit(p.name+' ist dabei!')
    await send(ws,{'t':'welcome','id':p.id,'token':p.token,'room':room.code,'host':room.host,'duration':room.duration})
    continue
   if p.ws is not ws: break
   if cmd=='input':
    try:
     x,z,a=(float(m.get(k,0)) for k in ('x','z','a'))
     if not all(math.isfinite(v) for v in (x,z,a)): continue
     mag=max(1,math.hypot(x,z)); p.mx=x/mag; p.mz=z/mag; p.a=a%math.tau; p.run=m.get('run') is True; p.last_input=t
    except (ValueError,TypeError,OverflowError): pass
   elif cmd=='action': room.action(p,m.get('kind'))
   elif cmd=='ping': await send(ws,{'t':'pong','id':m.get('id')})
   elif p.id==room.host:
    if cmd=='duration' and room.phase=='lobby' and type(m.get('value'))==int and m['value'] in DURATIONS: room.duration=m['value']
    elif cmd=='start' and room.phase=='lobby': room.start(room.duration)
    elif cmd=='reset' and room.phase=='final': room.reset()
    elif cmd=='stop' and room.phase not in ('lobby','final'): room.award(); room.phase='final'; room.started=now()-(room.duration//5)*ROUND; room.projectiles=[]; room.stars=[]
 except (ConnectionError,asyncio.CancelledError): pass
 finally:
  if p and p.ws is ws: p.ws=None; p.offline=now(); p.mx=p.mz=0
 return ws

async def broadcast(room,payload):
 async def one(p):
  if not p.online: return
  try:
   transport=p.ws._writer.transport
   if transport.get_write_buffer_size()>256*1024: await p.ws.close(code=1013,message=b'Slow connection'); return
   await asyncio.wait_for(p.ws.send_str(payload),.25)
  except (ConnectionError,asyncio.TimeoutError,AttributeError): pass
 await asyncio.gather(*(one(p) for p in room.players.values()))

async def loop(app):
 last=now(); next_snap=last; next_tick=last
 while True:
  t=now(); dt=min(.12,max(.001,t-last)); last=t
  for code,r in list(ROOMS.items()):
   r.tick(t,dt)
   if t-r.last_active>300: ROOMS.pop(code,None)
  if t>=next_snap:
   next_snap=t+SNAP-.005
   for r in list(ROOMS.values()):
    if any(p.online for p in r.players.values()):
     payload=json.dumps(r.snapshot(t),ensure_ascii=False,separators=(',',':'))
     # At most one outstanding broadcast per room, to avoid a slow client blocking simulation.
     task=getattr(r,'broadcast_task',None)
     if task is None or task.done(): r.broadcast_task=asyncio.create_task(broadcast(r,payload))
  next_tick+=TICK
  if next_tick<t-.15: next_tick=t+TICK
  await asyncio.sleep(max(0,next_tick-now()))

async def context(app):
 task=asyncio.create_task(loop(app)); yield; task.cancel(); await asyncio.gather(task,return_exceptions=True)
 for r in ROOMS.values():
  if getattr(r,'broadcast_task',None): r.broadcast_task.cancel()

async def index(request): return web.FileResponse(ROOT/'index.html',headers={'Cache-Control':'no-cache'})
async def health(request): return web.json_response({'ok':True,'rooms':len(ROOMS),'players':sum(p.online for r in ROOMS.values() for p in r.players.values())})

def create_app():
 app=web.Application(client_max_size=16*1024); app.cleanup_ctx.append(context)
 async def asset_cache(request,response):
  if request.path.startswith('/assets/'): response.headers['Cache-Control']='no-cache'
 app.on_response_prepare.append(asset_cache)
 app.router.add_get('/',index); app.router.add_get('/ws',socket); app.router.add_get('/health',health); app.router.add_static('/assets',ROOT,show_index=False)
 return app

if __name__=='__main__':
 logging.basicConfig(level=logging.INFO); web.run_app(create_app(),host='0.0.0.0',port=PORT,access_log=None)
