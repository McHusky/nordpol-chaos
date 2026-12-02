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
# Keep match deadlines in integer microseconds; float subtraction followed
# by ceil can otherwise introduce a whole extra second after a pause.
CLOCK_SCALE = 1_000_000
ROUND_US = round(ROUND*CLOCK_SCALE)
FREE_US = (ROUND_US+5)//10
CONTEST_END_US = (14*ROUND_US+7)//15
DURATIONS = (30,60,120,240)
GAMES = ['tree','cookies','gifts','snowballs','snowman','ice','race','hunt','quiz']
# First six are familiar; later cycles rotate through the additional games.
# In 30-minute mode hosts can opt for a shuffled selection of six.
RACE = [(-12,10),(0,-12),(13,10),(0,27)]
QUIZ = [
 ('Wie viele Kerzen hat ein klassischer Adventskranz?', ['3','4','6'],1),
 ('Welches Gewürz passt zu Zimtsternen?', ['Zimt','Pfeffer','Paprika'],0),
 ('Was ist gefrorenes Wasser?', ['Nebel','Dampf','Eis'],2),
 ('Wie viele Tage hat der Dezember?', ['30','31','28'],1),
 ('Welche Farbe entsteht aus Blau und Gelb?', ['Grün','Rot','Violett'],0),
 ('Wie viele Spitzen hat ein Stern aus zwei übereinanderliegenden Dreiecken?', ['4','5','6'],2),
 ('Welches Tier zieht traditionell Santas Schlitten?', ['Rentier','Pinguin','Eisbär'],0),
 ('Was wird oft auf die Spitze des Weihnachtsbaums gesetzt?', ['Schuh','Stern','Tasse'],1),
 ('Wie viele Stunden hat ein Tag?', ['12','20','24'],2),
 ('Welches Gebäck besteht typischerweise aus Lebkuchenteig?', ['Lebkuchenhaus','Baguette','Brezel'],0),
 ('Wie viele Monate hat ein Jahr?', ['10','12','14'],1),
 ('Welches davon ist keine Jahreszeit?', ['Winter','Herbst','Dezember'],2),
]
QUIZ_STATIONS = ['answerA','answerB','answerC']
# x,z,radius: the shared world uses the same coordinates on server and browser.
STATIONS = {
 'ornaments':(-9,6,2.4),'tree':(0,0,4.0),
 'flour':(-22,-7,2.5),'oven':(-28,-7,2.5),'cookies':(-34,-7,2.5),
 'toys':(22,-7,2.5),'wrap':(28,-7,2.5),'delivery':(34,-7,2.5),
 'snowpile':(-26,20,3),'snowman':(-12,23,3),
 'chaos':(8,8,2.5),'ice':(23,22,10),
 'answerA':(-5,15,2.2),'answerB':(0,15,2.2),'answerC':(5,15,2.2),
}
# Physical footprints of buildings, tree trunk and props (axis aligned).
OBSTACLES = [(-28,-19,8,7),(28,-19,8,7),(-35,13,5,4),(35,5,5,4),(0,0,1.3,1.3),(-10,-24,5,4),(10,-24,5,4)]
COLORS = ['#d44e47','#3da66d','#4d91db','#ad76de','#f0af41','#ea78a7','#34bfc0','#e8e2d4']
HATS = ('elf','santa','reindeer','snowman')
SKINS = ('#f5c6a1','#d69e73','#a86c49','#75462f')
EMOTES = ('wave','dance','cheer','bow')
EMOTE_SECONDS = 3.0
ROOMS = {}
LOG = logging.getLogger('christmas')

def now(): return time.monotonic()
def clock_us(t): return round(t*CLOCK_SCALE)
def seconds_left(deadline_us,t_us): return max(0,(deadline_us-t_us+CLOCK_SCALE-1)//CLOCK_SCALE)
def clamp(v,a,b): return max(a,min(b,v))
def near(p,s):
 x,z,r=STATIONS[s]; return (p.x-x)**2+(p.z-z)**2 <= r*r

def clean_name(value):
 if not isinstance(value,str): return 'Wichtel'
 return ''.join(c for c in value.strip() if c.isprintable())[:20] or 'Wichtel'

def cosmetic(value, choices):
 return value if isinstance(value,str) and value in choices else choices[0]

def spawn():
 a=random.uniform(0,math.tau); r=random.uniform(5,9)
 return math.cos(a)*r,math.sin(a)*r

class Player:
 def __init__(self,name,color,ws,hat=None,skin=None):
  self.id=secrets.token_hex(4); self.token=secrets.token_urlsafe(24)
  self.name=clean_name(name); self.color=color if color in COLORS else random.choice(COLORS)
  self.ws=ws; self.offline=0; self.x,self.z=spawn(); self.y=0.; self.vy=0.; self.a=0.
  self.mx=self.mz=0.; self.run=False; self.last_input=now(); self.kx=self.kz=0.
  self.item=''; self.raw=self.total=0; self.last_action=self.last_shot=self.last_push=0.
  self.hat=cosmetic(hat,HATS); self.skin=cosmetic(skin,SKINS)
  self.emote=''; self.emote_at=-100.; self.last_emote=-100.
  self.joined=now(); self.last_report=-100.; self.checkpoint=0; self.answered=-1; self.answer=-1
 @property
 def online(self): return self.ws is not None and not self.ws.closed
 def set_emote(self,kind,t):
  if not isinstance(kind,str) or kind not in EMOTES or t-self.last_emote<1.2: return False
  if abs(self.mx)+abs(self.mz)>.1 or self.y>.15: return False
  self.emote=kind; self.emote_at=t; self.last_emote=t; return True
 def data(self,t=None):
  t=now() if t is None else t; age=max(0,t-self.emote_at)
  active=self.emote if age<EMOTE_SECONDS else ''
  return [self.id,self.name,self.color,round(self.x,2),round(self.z,2),round(self.y,2),round(self.a,2),self.item,self.raw,self.total,int(self.online),self.hat,self.skin,active,round(age,2) if active else 0,int(self.run)]

class Room:
 def __init__(self,code,p,duration):
  self.code=code; self.players={p.id:p}; self.host=p.id; self.duration=duration
  self._started_us=None; self.phase='lobby'; self.round=-1; self.game='tree'; self.projectiles=[]; self.stars=[]
  self.last_active=now(); self._round_end_us=0; self.events=[]; self.shots=0; self.last_awarded=-1
  self.last_result=[]; self.paused_at=None; self.locked=False; self.mode='classic'; self.playlist=list(GAMES); self.schedule=[]; self.quiz_order=[]; self.quiz_index=-1; self.event_seq=0; self.weather='twilight'; self.modifier='normal'; self.history=[]; self.final_results=[]; self.props=[]; self.prop_seq=0; self.seed_props()
 @property
 def started(self):
  return None if self._started_us is None else self._started_us/CLOCK_SCALE
 @property
 def round_end(self): return self._round_end_us/CLOCK_SCALE
 def emit(self,text): self.events.append(str(text)[:150]); self.events=self.events[-6:]; self.event_seq+=1
 def seed_props(self):
  self.props=[]
  for i in range(18):
   _,x,z=self.new_hunt(i); self.add_prop(x,z)
 def add_prop(self,x,z):
  if len(self.props)>=40 or not (-42<x<42 and -32<z<33): return
  if any(abs(x-ox)<hx+.5 and abs(z-oz)<hz+.5 for ox,oz,hx,hz in OBSTACLES): return
  self.prop_seq+=1; self.props.append([self.prop_seq,round(x,2),round(z,2)])
 def reset(self):
  self._started_us=None; self.phase='lobby'; self.round=-1; self.last_awarded=-1; self.game='tree'; self.projectiles=[]; self.stars=[]; self.last_result=[]; self.paused_at=None; self.quiz_index=-1; self.history=[]; self.final_results=[]; self.schedule=[]; self.weather='twilight'; self.modifier='normal'; self.seed_props()
  self.players={k:p for k,p in self.players.items() if p.online}
  for p in self.players.values():
   p.emote=''; p.total=p.raw=0; p.item=''; p.x,p.z=spawn(); p.kx=p.kz=p.mx=p.mz=p.y=p.vy=0; p.run=False; p.checkpoint=0; p.answered=-1; p.answer=-1
 def start(self,d):
  if d not in DURATIONS: return
  self.reset(); self.duration=d; self._started_us=clock_us(now())
  if self.mode=='custom':
   self.schedule=(self.playlist*((d//5+len(self.playlist)-1)//len(self.playlist)))[:d//5]
  else:
   self.schedule=list(GAMES[:6])+random.sample(GAMES[6:],3) if self.mode=='classic' else random.sample(GAMES,len(GAMES))
   while len(self.schedule)<d//5:
    cycle=random.sample(GAMES,len(GAMES))
    if cycle[0]==self.schedule[-1]: cycle.append(cycle.pop(0))
    self.schedule.extend(cycle)
  self.schedule=self.schedule[:d//5]; self.emit('Die Weihnachtsolympiade beginnt!')
 def pause(self,t):
  if self._started_us is None or self.phase in ('lobby','final') or self.paused_at is not None: return False
  self.paused_at=t
  for p in self.players.values(): p.mx=p.mz=0; p.run=False
  self.emit('Spielpause. Zeit und Punkte sind eingefroren.'); return True
 def resume(self,t):
  if self.paused_at is None: return False
  delta_us=max(0,clock_us(t)-clock_us(self.paused_at)); self._started_us+=delta_us; self._round_end_us+=delta_us; self.paused_at=None
  self.emit('Weiter geht es!'); return True
 def stop(self,t):
  if self.phase in ('lobby','final'): return
  self.award(); self.capture_final(); self.phase='final'; self.paused_at=None; self._started_us=clock_us(t)-(self.duration//5)*ROUND_US; self.projectiles=[]; self.stars=[]; self.emit('Partie beendet!')
 def capture_final(self):
  self.final_results=[{'name':q.name,'points':q.total,'id':q.id} for q in sorted(self.players.values(),key=lambda q:(-q.total,q.name,q.id))]
 def remove(self,p):
  self.players.pop(p.id,None)
  if self.host==p.id:
   online=[q for q in self.players.values() if q.online]
   if online: self.host=min(online,key=lambda q:q.joined).id
  self.emit(p.name+' hat den Raum verlassen.')
 def award(self):
  if self.round<0 or self.last_awarded==self.round: return
  self.last_awarded=self.round
  ranked=sorted((p for p in self.players.values() if p.online or p.raw>0),key=lambda p:-p.raw)
  n=len(ranked); prev=None; rank=0; result=[]
  for i,p in enumerate(ranked):
   if p.raw!=prev: rank=i; prev=p.raw
   points=0 if p.raw<=0 else max(100,round(1000*(1-rank/max(n,1))))
   p.total+=points
   if p.raw>0: result.append([p.name,p.raw,points])
  self.last_result=result[:8]; self.history.append({'round':self.round+1,'game':self.game,'results':result})
  self.emit('Runde beendet! '+(result[0][0]+' liegt vorn.' if result else 'Keine Punkte in dieser Runde.'))
 def update_phase(self,t):
  if self._started_us is None or self.paused_at is not None or self.phase=='final': return
  elapsed_us=max(0,clock_us(t)-self._started_us); rounds=self.duration//5
  if elapsed_us>=rounds*ROUND_US:
   if self.phase!='final':
    self.award(); self.capture_final(); self.phase='final'; self.projectiles=[]; self.stars=[]; self.emit('Die Weihnachtsolympiade ist vorbei!')
   return
  idx,inside_us=divmod(elapsed_us,ROUND_US)
  if idx!=self.round:
   self.award(); self.round=idx; self.game=self.schedule[idx] if idx<len(self.schedule) else GAMES[idx%len(GAMES)]; self.phase='free'; self.projectiles=[]; self.stars=[]; self.last_result=[]
   self.seed_props(); self.quiz_index=-1; self.quiz_order=[]; self.weather=['twilight','night','day'][idx%3]; self.modifier='normal' if idx<6 else ['turbo','normal','lowgravity'][idx%3]
   for p in self.players.values(): p.raw=0; p.item=''; p.checkpoint=0; p.answered=-1; p.answer=-1
  phase='free' if inside_us<FREE_US else 'contest' if inside_us<CONTEST_END_US else 'results'
  if phase!=self.phase:
   self.phase=phase
   if phase=='contest':
    for p in self.players.values(): p.item=''
    self.projectiles=[]
    if self.game=='ice': self.stars=[self.new_star(i) for i in range(24)]
    if self.game=='hunt': self.stars=[self.new_hunt(i) for i in range(32)]
    if self.game=='race': self.stars=[[i,x,z] for i,(x,z) in enumerate(RACE)]
    if self.game=='quiz': self.quiz_order=random.sample(range(len(QUIZ)),5)
    self.emit('Disziplin gestartet!')
   elif phase=='results': self.award(); self.projectiles=[]; self.stars=[]
  if phase=='contest' and self.game=='quiz' and self.quiz_order:
   self.quiz_index=min(4,(inside_us-FREE_US)*5//(CONTEST_END_US-FREE_US))
  self._round_end_us=self._started_us+idx*ROUND_US+(FREE_US if phase=='free' else CONTEST_END_US if phase=='contest' else ROUND_US)
 def new_star(self,i):
  a=random.uniform(0,math.tau); r=random.uniform(1,9)
  return [i,round(23+math.cos(a)*r,2),round(22+math.sin(a)*r,2)]
 def new_hunt(self,i):
  for _ in range(100):
   x,z=random.uniform(-39,39),random.uniform(-29,30)
   if not any(abs(x-ox)<hx+2 and abs(z-oz)<hz+2 for ox,oz,hx,hz in OBSTACLES): return [i,round(x,2),round(z,2)]
  return [i,12,16]
 def action(self,p,kind):
  t=now()
  if self.phase in ('results','final') or self.paused_at is not None: return
  if kind=='drop':
   if t-p.last_action>=.33:
    if p.item=='gift' and self.phase in ('lobby','free'): self.add_prop(p.x+.7*math.sin(p.a),p.z+.7*math.cos(p.a))
    p.item=''; p.last_action=t
   return
  if kind=='jump':
   if p.y<=.01: p.vy=5.5 if self.modifier!='lowgravity' else 6.8; p.emote=''
   return
  if kind=='push':
   if t-p.last_push<1.1: return
   p.emote=''; p.last_push=t; dx,dz=math.sin(p.a),math.cos(p.a)
   for q in self.players.values():
    if q is p or not q.online: continue
    x,z=q.x-p.x,q.z-p.z
    if x*x+z*z<3.2**2 and x*dx+z*dz>0: q.kx=clamp(q.kx+dx*7,-18,18); q.kz=clamp(q.kz+dz*7,-18,18)
   return
  if kind=='throw':
   if t-p.last_shot<.48 or len(self.projectiles)>=400: return
   p.emote=''; p.last_shot=t; dx,dz=math.sin(p.a),math.cos(p.a); self.shots+=1
   item=p.item if p.item and (self.phase!='contest' or self.game=='snowballs') else 'snowball'
   if item==p.item: p.item=''
   self.projectiles.append([self.shots,p.id,p.x+dx*.9,p.z+dz*.9,p.y+1.15,dx*21,dz*21,2.1,item,0])
   return
  if kind!='interact' or t-p.last_action<.33: return
  p.last_action=t
  if self.phase!='contest':
   if p.item: return
   closest=min(self.props,key=lambda q:(q[1]-p.x)**2+(q[2]-p.z)**2,default=None)
   if closest and (closest[1]-p.x)**2+(closest[2]-p.z)**2<2.2**2: self.props.remove(closest); p.item='gift'
   elif near(p,'chaos'): p.item='gift'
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
  elif g=='race':
   x,z=RACE[p.checkpoint%len(RACE)]
   if (p.x-x)**2+(p.z-z)**2<3.2**2:
    p.checkpoint+=1; p.raw+=5+(20 if p.checkpoint%len(RACE)==0 else 0)
  elif g=='quiz' and 0<=self.quiz_index<len(self.quiz_order):
   if p.answered==self.quiz_index: return
   for i,station in enumerate(QUIZ_STATIONS):
    if near(p,station):
     p.answered=self.quiz_index; p.answer=i
     if i==QUIZ[self.quiz_order[self.quiz_index]][2]: p.raw+=20
     break
  elif g in ('ice','hunt'):
   for i,s in enumerate(self.stars):
    if (p.x-s[1])**2+(p.z-s[2])**2<2.2**2:
     p.raw+=5 if g=='ice' else 10; self.stars[i]=self.new_star(s[0]) if g=='ice' else self.new_hunt(s[0]); break
 def move_axis(self,p,x,z):
  x,z=clamp(x,-43,43),clamp(z,-33,34)
  for ox,oz,hx,hz in OBSTACLES:
   if abs(x-ox)<hx+.45 and abs(z-oz)<hz+.45: return False
  p.x,p.z=x,z; return True
 def tick(self,t,dt):
  self.update_phase(t)
  for p in list(self.players.values()):
   if not p.online:
    if self._started_us is None and t-p.offline>90: self.players.pop(p.id,None)
    continue
   if self.paused_at is not None: continue
   if t-p.last_input>0.6: p.mx=p.mz=0; p.run=False
   speed=(9.0 if p.run else 6.0)*(1.25 if self.modifier=='turbo' else 1)
   dx=(p.mx*speed+p.kx)*dt; dz=(p.mz*speed+p.kz)*dt
   self.move_axis(p,p.x+dx,p.z); self.move_axis(p,p.x,p.z+dz)
   decay=math.exp(-dt*5); p.kx*=decay; p.kz*=decay
   if p.y>0 or p.vy>0:
    p.y=max(0,p.y+p.vy*dt); p.vy-=(8 if self.modifier=='lowgravity' else 15)*dt
    if p.y==0: p.vy=0
  hp=self.players.get(self.host)
  if not hp or (not hp.online and t-hp.offline>45):
   online=[p for p in self.players.values() if p.online]
   if online: self.host=min(online,key=lambda p:p.joined).id; self.emit('Neuer Gastgeber: '+self.players[self.host].name)
  if any(p.online for p in self.players.values()): self.last_active=t
  if self.paused_at is not None: return
  # Spatial hash reduces projectile hit checks from all players to nearby cells.
  cells={}
  for p in self.players.values():
   if p.online: cells.setdefault((math.floor(p.x/3),math.floor(p.z/3)),[]).append(p)
  keep=[]
  for s in self.projectiles:
   # Use substeps so shots cannot tunnel through nearby targets.
   hit=False
   for _ in range(2):
    h=dt/2; s[2]+=s[5]*h; s[3]+=s[6]*h; s[7]-=h; s[9]+=h; s[4]=max(.3,s[4]-.5*h)
    if abs(s[2])>44 or abs(s[3])>35 or s[7]<=0: hit=True; break
    if any(abs(s[2]-ox)<hx and abs(s[3]-oz)<hz for ox,oz,hx,hz in OBSTACLES): hit=True; break
    cx,cz=math.floor(s[2]/3),math.floor(s[3]/3)
    candidates=(p for dx in (-1,0,1) for dz in (-1,0,1) for p in cells.get((cx+dx,cz+dz),()))
    for p in candidates:
     if p.id==s[1]: continue
     if (p.x-s[2])**2+(p.z-s[3])**2<.85**2 and abs(p.y+1-s[4])<1.1:
      p.kx=clamp(p.kx+s[5]*.28,-18,18); p.kz=clamp(p.kz+s[6]*.28,-18,18); hit=True
      shooter=self.players.get(s[1]);
      if shooter and self.phase=='contest' and self.game=='snowballs': shooter.raw+=10
      break
    if hit: break
   if not hit: keep.append(s)
   elif s[8]=='gift' and self.phase in ('lobby','free'): self.add_prop(s[2],s[3])
  self.projectiles=keep
  if any(p.online for p in self.players.values()): self.last_active=t
 def snapshot(self,t):
  t=self.paused_at if self.paused_at is not None else t
  t_us=clock_us(t)
  end_us=self._started_us+(self.duration//5)*ROUND_US if self._started_us is not None and self.phase!='final' else t_us
  question=None
  if self.phase=='contest' and self.game=='quiz' and 0<=self.quiz_index<len(self.quiz_order):
   text,answers,_=QUIZ[self.quiz_order[self.quiz_index]]; question={'index':self.quiz_index,'text':text,'answers':answers}
  return {'t':'state','room':self.code,'host':self.host,'duration':self.duration,'phase':self.phase,'game':self.game,'round':self.round+1,'rounds':self.duration//5,'remaining':seconds_left(end_us,t_us),'phaseRemaining':seconds_left(self._round_end_us,t_us) if self.phase not in ('lobby','final') else 0,'p':[p.data(t) for p in self.players.values()],'shots':[[s[0],round(s[2],2),round(s[3],2),round(s[4],2),s[8]] for s in self.projectiles],'stars':self.stars,'result':self.last_result,'events':self.events,'eventSeq':self.event_seq,'paused':self.paused_at is not None,'locked':self.locked,'mode':self.mode,'playlist':self.playlist,'weather':self.weather,'modifier':self.modifier,'quiz':question,'props':self.props if self.phase in ('lobby','free') else [],'finalResults':self.final_results if self.phase=='final' else [],'treeProgress':min(36,sum(p.raw for p in self.players.values())//10) if self.game=='tree' and self.phase in ('contest','results') else 0,'progress':{p.id:[p.checkpoint,p.answered,p.answer] for p in self.players.values()} if self.game in ('race','quiz') else {}}

async def send(ws,obj):
 if not ws.closed: await ws.send_str(json.dumps(obj,separators=(',',':'),ensure_ascii=False))

async def error(ws,msg): await send(ws,{'t':'error','message':msg})

async def socket(request):
 origin=request.headers.get('Origin')
 if origin:
  from urllib.parse import urlsplit
  try: same_origin=urlsplit(origin).netloc.lower()==request.host.lower()
  except ValueError: same_origin=False
  if not same_origin: raise web.HTTPForbidden(text='Cross-origin WebSocket not allowed')
 ws=web.WebSocketResponse(heartbeat=20,max_msg_size=4096,compress=False)
 await ws.prepare(request); room=p=None; window=now(); count=0
 async def join_timeout():
  await asyncio.sleep(15)
  if p is None and not ws.closed: await ws.close(code=1008,message=b'Join timeout')
 timeout_task=asyncio.create_task(join_timeout())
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
     p=Player(m.get('name'),m.get('color'),ws,m.get('hat'),m.get('skin')); room=ROOMS[code]=Room(code,p,d)
    else:
     code=str(m.get('room','')).upper()[:5]; room=ROOMS.get(code)
     if not room: await error(ws,'Raum nicht gefunden.'); continue
     if cmd=='resume':
      token=m.get('token'); p=next((x for x in room.players.values() if x.token==token),None)
      if p is None: await error(ws,'Sitzung abgelaufen. Bitte erneut beitreten.'); continue
      old=p.ws; p.ws=ws; p.offline=0; p.mx=p.mz=0
      if old and old is not ws and not old.closed: await old.close(code=4000,message=b'Reconnected')
     else:
      if room.locked: await error(ws,'Der Gastgeber hat den Raum gesperrt.'); continue
      if room.phase=='final': await error(ws,'Partie beendet. Warte auf eine neue Runde.'); continue
      if len(room.players)>=MAX_PLAYERS: await error(ws,'Dieser Raum ist voll (100 Plätze).'); continue
      p=Player(m.get('name'),m.get('color'),ws,m.get('hat'),m.get('skin')); room.players[p.id]=p; room.emit(p.name+' ist dabei!')
    timeout_task.cancel()
    await send(ws,{'t':'welcome','id':p.id,'token':p.token,'room':room.code,'host':room.host,'duration':room.duration})
    continue
   if p.ws is not ws or room.players.get(p.id) is not p: break
   if cmd=='leave':
    room.remove(p)
    if not room.players: ROOMS.pop(room.code,None)
    await ws.close(code=1000); break
   if cmd=='input':
    if room.paused_at is not None: continue
    try:
     x,z,a=(float(m.get(k,0)) for k in ('x','z','a'))
     if not all(math.isfinite(v) for v in (x,z,a)): continue
     mag=max(1,math.hypot(x,z)); p.mx=x/mag; p.mz=z/mag; p.a=a%math.tau; p.run=m.get('run') is True; p.last_input=t
     if abs(p.mx)+abs(p.mz)>.1: p.emote=''
    except (ValueError,TypeError,OverflowError): pass
   elif cmd=='action': room.action(p,m.get('kind'))
   elif cmd=='emote' and room.paused_at is None: p.set_emote(m.get('kind'),t)
   elif cmd=='ping': await send(ws,{'t':'pong','id':m.get('id')})
   elif cmd=='report' and room.phase=='final' and t-p.last_report>=1:
    p.last_report=t
    await send(ws,{'t':'report','room':room.code,'durationMinutes':room.duration,'rounds':room.history,'results':[{k:v for k,v in q.items() if k!='id'} for q in room.final_results]})
   elif p.id==room.host:
    if cmd=='duration' and room.phase=='lobby' and type(m.get('value'))==int and m['value'] in DURATIONS: room.duration=m['value']
    elif cmd=='start' and room.phase=='lobby': room.start(room.duration)
    elif cmd=='reset' and room.phase=='final': room.reset()
    elif cmd=='stop': room.stop(t)
    elif cmd=='pause': room.pause(t)
    elif cmd=='unpause': room.resume(t)
    elif cmd=='lock' and type(m.get('value')) is bool: room.locked=m['value']; room.emit('Raum gesperrt.' if room.locked else 'Raum geöffnet.')
    elif cmd=='mode' and room.phase=='lobby' and m.get('value') in ('classic','shuffle','custom'): room.mode=m['value']
    elif cmd=='playlist' and room.phase=='lobby':
     value=m.get('value')
     if isinstance(value,list) and 1<=len(value)<=len(GAMES) and all(isinstance(v,str) and v in GAMES for v in value) and len(set(value))==len(value): room.playlist=value
     else: await error(ws,'Bitte mindestens eine gültige Disziplin auswählen.')
    elif cmd=='kick' and isinstance(m.get('id'),str):
     q=room.players.get(m['id'])
     if q and q is not p:
      target=q.ws; room.remove(q)
      if target and not target.closed:
       try: await send(target,{'t':'removed','message':'Du wurdest vom Gastgeber aus dem Raum entfernt.'})
       except ConnectionError: pass
       await target.close(code=4003)
 except (ConnectionError,asyncio.CancelledError): pass
 finally:
  timeout_task.cancel()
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
   if not r.players or t-r.last_active>300: ROOMS.pop(code,None)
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
  response.headers['X-Content-Type-Options']='nosniff'
  response.headers['Referrer-Policy']='same-origin'
  response.headers['X-Frame-Options']='DENY'
  if request.path.startswith('/assets/'): response.headers['Cache-Control']='no-cache'
 app.on_response_prepare.append(asset_cache)
 app.router.add_get('/',index); app.router.add_get('/ws',socket); app.router.add_get('/health',health); app.router.add_static('/assets',ROOT,show_index=False)
 return app

if __name__=='__main__':
 logging.basicConfig(level=logging.INFO); web.run_app(create_app(),host='0.0.0.0',port=PORT,access_log=None)
