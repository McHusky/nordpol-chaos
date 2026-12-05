"""Christmas Chaos: server-authoritative, in-memory multiplayer game."""
import asyncio, collections, functools, gzip, json, math, os, random, secrets, time, logging
from pathlib import Path
from aiohttp import web, WSMsgType
import voice

ROOT = Path(__file__).parent / 'public'
PORT = int(os.getenv('PORT','8080'))
MAX_ROOMS = int(os.getenv('MAX_ROOMS','8'))
MAX_PLAYERS = 100
TICK = 1/20
SNAP = 1/10
# rc.18: name, colour, hat, skin and outfit (indices in Player.data) go out only when they change,
# for new players, after a join and in a full roster every ROSTER_EVERY seconds; otherwise 0 (one
# byte; these fields are always strings, so 0 cannot be mistaken for a value).
ROSTER_FIELDS = (1,2,11,12,20)
ROSTER_EVERY = 3.
ROUND = float(os.getenv('ROUND_SECONDS','300'))
# Keep match deadlines in integer microseconds; float subtraction followed
# by ceil can otherwise introduce a whole extra second after a pause.
CLOCK_SCALE = 1_000_000
ROUND_US = round(ROUND*CLOCK_SCALE)
FREE_US = (ROUND_US+5)//10
CONTEST_END_US = (14*ROUND_US+7)//15
# Final stretch (rc.9): the last 30 s of every discipline (scaled with ROUND_SECONDS) count double.
STRETCH_US = (ROUND_US+5)//10
DURATIONS = (30,60,120,240)
# The first six form the classic 30-minute party; since rc.11 that includes the sleigh race
# and the tree toss on the Nordwiese. Longer parties play the other five next, then cycle.
# In 30-minute mode hosts can opt for a shuffled selection of six.
GAMES = ['tree','sleigh','gifts','snowballs','treetoss','cookies','snowman','ice','race','hunt','quiz']
WORLD=json.loads((ROOT/'world-layout.json').read_text(encoding='utf-8'))  # rc.15: clues have umlauts; never the locale default
BOUNDS=WORLD['bounds']; RACE=WORLD['race']; OBSTACLES=WORLD['obstacles']
STATIONS={k:tuple(v[:3]) for k,v in WORLD['stations'].items()}
BELTS=WORLD['belts']; BUILDINGS=WORLD['buildings']
CARGO_COLORS=('red','green','blue'); ORNAMENT_VALUES={'red':10,'blue':20,'gold':35}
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
 # rc.7: larger pool so long parties do not repeat questions.
 ('In welchem Land liegt Rovaniemi, die „Heimat des Weihnachtsmanns“?', ['Finnland','Norwegen','Kanada'],0),
 ('Wie heißt das Rentier mit der roten Nase?', ['Rudolph','Comet','Blitzen'],0),
 ('Welcher Heilige wird am 6. Dezember gefeiert?', ['St. Martin','St. Nikolaus','St. Patrick'],1),
 ('Wann ist Heiligabend?', ['23. Dezember','24. Dezember','25. Dezember'],1),
 ('Wie viele Türchen hat ein klassischer Adventskalender?', ['24','25','31'],0),
 ('In welchem Land wurde der Adventskranz erfunden?', ['Deutschland','Italien','Spanien'],0),
 ('Welche Stadt ist für ihren Christkindlesmarkt berühmt?', ['Nürnberg','Kiel','Bremerhaven'],0),
 ('Aus welcher Stadt stammt der berühmte Christstollen?', ['Dresden','München','Köln'],0),
 ('Was trinkt man traditionell auf dem Weihnachtsmarkt?', ['Glühwein','Eistee','Limonade'],0),
 ('Wie heißt der zottelige Begleiter des Nikolaus in den Alpen?', ['Krampus','Rübezahl','Zwerg Nase'],0),
 ('Was stellen Kinder am Abend vor Nikolaus vor die Tür?', ['Stiefel','Kerzen','Teller'],0),
 ('Wie heißt „Stille Nacht“ auf Englisch?', ['Silent Night','Holy Night','Quiet Night'],0),
 ('In welchem Land wurde „Stille Nacht“ zuerst gesungen?', ['Österreich','Schweiz','Deutschland'],0),
 ('In welchem Jahr wurde „Stille Nacht“ uraufgeführt?', ['1818','1918','1718'],0),
 ('Welche Pflanze mit roten Hochblättern heißt auch Weihnachtsstern?', ['Poinsettie','Tulpe','Kaktus'],0),
 ('Unter welchem Zweig küsst man sich traditionell?', ['Mistel','Tanne','Efeu'],0),
 ('Woraus besteht Marzipan hauptsächlich?', ['Mandeln und Zucker','Nüsse und Salz','Mehl und Butter'],0),
 ('Welche Stadt ist besonders für ihr Marzipan bekannt?', ['Lübeck','Bremen','Ulm'],0),
 ('Woher kommen die berühmten Elisenlebkuchen?', ['Nürnberg','Aachen','Dresden'],0),
 ('Aus welcher Stadt kommen die Printen?', ['Aachen','Berlin','Leipzig'],0),
 ('Welcher Baum wird in Deutschland am häufigsten als Christbaum verkauft?', ['Nordmanntanne','Eiche','Birke'],0),
 ('Wie viele Kerzen brennen am dritten Advent?', ['2','3','4'],1),
 ('Wie heißen die Heiligen Drei Könige?', ['Caspar, Melchior, Balthasar','Peter, Paul, Johann','Max, Moritz, Fritz'],0),
 ('Welche Gaben brachten die Heiligen Drei Könige?', ['Gold, Weihrauch, Myrrhe','Gold, Silber, Bronze','Brot, Salz, Wein'],0),
 ('Wann ist der Dreikönigstag?', ['6. Januar','1. Januar','31. Dezember'],0),
 ('Wie heißt der 31. Dezember?', ['Silvester','Neujahr','Fasching'],0),
 ('Wie heißt der Weihnachtsmann in Frankreich?', ['Père Noël','Papa Natale','Sinterklaas'],0),
 ('Wie heißt der Weihnachtsmann in Italien?', ['Babbo Natale','Père Noël','Ded Moros'],0),
 ('Wie sagt man „Frohe Weihnachten“ auf Spanisch?', ['Feliz Navidad','Buon Natale','Joyeux Noël'],0),
 ('Wie sagt man „Frohe Weihnachten“ auf Italienisch?', ['Buon Natale','Feliz Navidad','God Jul'],0),
 ('Welches Land schenkt London jedes Jahr den Baum am Trafalgar Square?', ['Norwegen','Schweden','Dänemark'],0),
 ('Welche Farbe haben die Beeren der heimischen Mistel?', ['Weiß','Rot','Blau'],0),
 ('In welchem Märchen steht ein Lebkuchenhaus?', ['Hänsel und Gretel','Rotkäppchen','Aschenputtel'],0),
 ('Wer komponierte das Ballett „Der Nussknacker“?', ['Tschaikowsky','Mozart','Beethoven'],0),
 ('Wer schrieb „Eine Weihnachtsgeschichte“ mit Ebenezer Scrooge?', ['Charles Dickens','Mark Twain','Jules Verne'],0),
 ('Wie heißt der grüne Weihnachtsmuffel von Dr. Seuss?', ['Grinch','Shrek','Hulk'],0),
 ('Welcher Märchenfilm läuft jedes Jahr zu Weihnachten im Fernsehen?', ['Drei Haselnüsse für Aschenbrödel','Vier Äpfel für Schneewittchen','Zwei Birnen für Rotkäppchen'],0),
 ('Wie heißt der Schneemann in „Die Eiskönigin“?', ['Olaf','Sven','Kristoff'],0),
 ('Welches Tier ist Sven in „Die Eiskönigin“?', ['Rentier','Pferd','Hund'],0),
 ('Wie viele Arme hat eine typische Schneeflocke?', ['4','6','8'],1),
 ('Bei wie viel Grad Celsius gefriert Wasser?', ['0','4','-10'],0),
 ('Welches dieser Tiere hält Winterschlaf?', ['Igel','Fuchs','Reh'],0),
 ('Wo leben Eisbären?', ['Arktis','Antarktis','Sahara'],0),
 ('Auf welcher Erdhalbkugel leben wilde Pinguine überwiegend?', ['Südhalbkugel','Nordhalbkugel','Am Nordpol'],0),
 ('Wie heißt der kürzeste Tag des Jahres?', ['Wintersonnenwende','Tagundnachtgleiche','Sommersonnenwende'],0),
 ('Wie heißen kleine, weiche Eiskörnchen, die vom Himmel fallen?', ['Graupel','Tau','Nebel'],0),
 ('Welche Farbe hat die Haut eines Eisbären?', ['Schwarz','Weiß','Rosa'],0),
 ('Wie nennt man den Polarstern auch?', ['Nordstern','Abendstern','Morgenstern'],0),
 ('Wie heißen die Polarlichter im Norden?', ['Aurora borealis','Aurora australis','Aurora solaris'],0),
 ('Was misst ein Thermometer?', ['Temperatur','Luftdruck','Windstärke'],0),
 ('Was ist ein Iglu?', ['Ein Schneehaus','Ein Boot','Eine Mütze'],0),
 ('Tragen auch weibliche Rentiere ein Geweih?', ['Ja','Nein','Nur im Sommer'],0),
 ('Welche Wintersportart verbindet Langlauf und Schießen?', ['Biathlon','Bobfahren','Curling'],0),
 ('Bei welchem Sport wischt man das Eis vor einem Stein?', ['Curling','Eishockey','Skispringen'],0),
 ('Wie viele Spieler einer Eishockeymannschaft sind gleichzeitig auf dem Eis?', ['6','5','11'],0),
 ('Wie viele Wochen hat ein Jahr?', ['52','48','60'],0),
 ('Welcher Planet ist der Sonne am nächsten?', ['Merkur','Venus','Mars'],0),
 ('Wie viele Beine hat eine Spinne?', ['6','8','10'],1),
 ('Welches ist das größte Tier der Erde?', ['Blauwal','Elefant','Giraffe'],0),
 ('Was ist die Hauptstadt von Österreich?', ['Wien','Salzburg','Graz'],0),
 ('Was ist die Hauptstadt von Norwegen?', ['Oslo','Bergen','Stockholm'],0),
 ('Wie viele Bundesländer hat Deutschland?', ['14','16','18'],1),
 ('Wie viele Sekunden hat eine Stunde?', ['3600','600','6000'],0),
 ('Welche Farbe entsteht aus Rot und Weiß?', ['Rosa','Orange','Lila'],0),
 ('Wie viele Flächen hat ein Würfel?', ['6','8','12'],0),
 ('Was ist schwerer: ein Kilo Federn oder ein Kilo Schnee?', ['Gleich schwer','Federn','Schnee'],0),
 ('Wie viele Zähne hat ein Erwachsener normalerweise?', ['32','28','36'],0),
 ('Welcher Ozean ist der größte?', ['Pazifik','Atlantik','Indischer Ozean'],0),
 ('Wie heißt der höchste Berg Deutschlands?', ['Zugspitze','Brocken','Feldberg'],0),
 ('Welches Gas brauchen wir zum Atmen?', ['Sauerstoff','Helium','Neon'],0),
 ('Was sammeln Bienen in Blüten?', ['Nektar','Sand','Schnee'],0),
 ('Wie viele Nullen hat eine Million?', ['6','9','5'],0),
 ('Was ist 7 × 8?', ['54','56','64'],1),
 ('Was ist 12 × 12?', ['144','124','122'],0),
 ('Wie viele Stück sind ein Dutzend?', ['12','10','20'],0),
 ('Welches Instrument hat meist 88 Tasten?', ['Klavier','Gitarre','Geige'],0),
 ('Wie viele Saiten hat eine klassische Gitarre?', ['6','4','8'],0),
 ('Welches Tier ist an Land am schnellsten?', ['Gepard','Löwe','Pferd'],0),
 ('Welcher Monat hat 28 oder 29 Tage?', ['Februar','April','November'],0),
 ('Wie viele Tage hat ein Schaltjahr?', ['366','365','364'],0),
 ('Aus welchem Teil der Pflanze wird Zimt gewonnen?', ['Rinde','Wurzel','Blüte'],0),
 ('Was ist Spekulatius?', ['Ein Gewürzkeks','Ein Eintopf','Ein Tanz'],0),
 ('Welches Gewürz ist typisch für Glühwein?', ['Nelken','Oregano','Curry'],0),
 ('Woraus wurden die ersten Christbaumkugeln gemacht?', ['Glas','Holz','Plastik'],0),
 ('Aus welchem Ort in Thüringen stammen die ersten gläsernen Christbaumkugeln?', ['Lauscha','Jena','Erfurt'],0),
 ('Was bedeutet das Wort „Advent“?', ['Ankunft','Abschied','Anfang'],0),
 ('Auf welchen Wochentag fällt der 1. Advent immer?', ['Sonntag','Samstag','Montag'],0),
 ('Wie heißen die Nächte zwischen Weihnachten und Dreikönig?', ['Raunächte','Lichtnächte','Wichtelnächte'],0),
 ('Wer bringt in Süddeutschland und Österreich traditionell die Geschenke?', ['Christkind','Osterhase','Zahnfee'],0),
 ('Wie heißt Väterchen Frost auf Russisch?', ['Ded Moros','Babuschka','Sinterklaas'],0),
 ('In welchem Land bringt Sinterklaas am 5. Dezember Geschenke?', ['Niederlande','Polen','Irland'],0),
 ('Wie nennt man das heimliche Geschenke-Tauschen unter Kollegen?', ['Wichteln','Kegeln','Würfeln'],0),
 ('Woraus war Lametta ursprünglich?', ['Metall','Plastik','Wolle'],0),
 ('Wie geht es weiter: „Leise rieselt der …“', ['Schnee','Regen','Sand'],0),
 ('Wie geht es weiter: „Morgen, Kinder, wird’s was …“', ['geben','regnen','schneien'],0),
 ('Wie geht es weiter: „Ihr Kinderlein, …“', ['kommet','singet','tanzet'],0),
 ('Wie geht es weiter: „O du …, o du selige“', ['fröhliche','lustige','traurige'],0),
 ('Was wird beim Wachsgießen an Silvester „vorhergesagt“?', ['Das neue Jahr','Das Wetter','Die Lottozahlen'],0),
 ('Was ist ein Wichtel?', ['Ein kleiner Helfer','Ein großer Riese','Ein Eisvogel'],0),
 ('Wie viele Kufen hat ein Schlittschuh?', ['1','2','3'],0),
 ('Welcher Vogel kann nicht fliegen, aber sehr gut schwimmen?', ['Pinguin','Möwe','Albatros'],0),
]
QUIZ_STATIONS = ['answerA','answerB','answerC']
COLORS = ['#d44e47','#3da66d','#4d91db','#ad76de','#f0af41','#ea78a7','#34bfc0','#e8e2d4','#874c37','#475376','#b6d84e','#f17d49','#8b3159','#1e746e','#b9acdb','#e9c38b']
HATS = ('elf','santa','reindeer','snowman','crown','gingerbread','penguin','tree')
SKINS = ('#f5c6a1','#d69e73','#a86c49','#75462f','#e9b38b','#935b43')
OUTFITS=('classic','scarf','baker','reindeer','snowman','royal')
EMOTES = ('wave','dance','cheer','bow','clap','laugh','dab','flex','shiver','facepalm','heart','twirl')
TOYS={'snowstorm':(48,.115,1,'snowball',24.),'giftlauncher':(6,.9,1,'gift',18.),'triple':(18,.55,3,'snowball',21.)}
# Each bench has two seats, facing away from its backrest (+Z). rc.18: a 'benchSouth' (in the
# Wichtelstube, facing the fireplace) has its backrest on the +Z side; its sitters look towards -Z.
# [seat id, x, z, where you stand up]; SEAT_ANGLE holds the facing of every seat.
SEATS=[(f'{i}:{j}',x+off,z,z+d/2+.65 if k=='bench' else z-d/2-.65) for i,(x,z,w,d,h,c,k) in enumerate(WORLD['props']) if k in ('bench','benchSouth') for j,off in enumerate((-.52,.52))]
SEAT_ANGLE={f'{i}:{j}':(0. if q[6]=='bench' else math.pi) for i,q in enumerate(WORLD['props']) if q[6] in ('bench','benchSouth') for j in (0,1)}
EMOTE_SECONDS = 3.0
EMOTE_COOLDOWN = 1.2
PUNCH_SECONDS=.38
KNOCK_SECONDS=1.05
PUNCH_REACH=2.6
PUNCH_CONE=.45
# Lag compensation: clients render others ~125 ms in the past, so a punch also
# counts against where the target stood 0.1 or 0.2 s ago (short trail per player).
PUNCH_REWIND=(.1,.2)
TRAIL_SECONDS=.45
SFX_LIFETIME=1.0
# Christmas market stalls (rc.8): E next to a stall in lobby/preparation gives a short
# treat. Order matches the stall props in world-layout.json and public/market.js.
STALL_TREATS=('cocoa','gingerbread','cocoa','gingerbread','gift','gift')
STALL_REACH=1.6
STALL_COOLDOWN=25.
BUFF_SECONDS=12.
COCOA_SPEED=1.2
GINGERBREAD_JUMP=1.3
# Hidden golden bells (rc.8): E next to one rings it; finding all of them is a small
# secret. Hands reach about 1.2 m above the feet, so the high bell needs a jump or a bench.
BELLS=[tuple(b) for b in WORLD['bells']]
ALL_BELLS=(1<<len(BELLS))-1
BELL_REACH=1.5
# Gift rain (rc.8): now and then, gifts drop onto the village square in lobby and
# preparation. Bounded by the 40-prop cap; gifts are ordinary pick-up props.
GIFT_RAIN_FIRST=(60.,120.)
GIFT_RAIN_EVERY=(150.,240.)
GIFT_RAIN_COUNT=10
# Teams (rc.9): with many players every round also counts for a team. A team's round
# score is the average round points of its members, so team size never decides.
TEAMS=(('red','Rote Zipfel'),('green','Grüne Tannen'),('blue','Blaue Eiszapfen'),('gold','Goldene Sterne'))
TEAM_NAMES=dict(TEAMS)
TEAM_MODES=('auto','off','2','4')
# Roaming Krampus (rc.9): in the lobby and preparation he sometimes stalks through the
# village, visible to everyone. Walking elves get caught, sprinting ones escape; houses
# and benches are safe and snowballs drive him away. Players who switched the Krampus
# off are never chased.
KRAMPUS_FIRST=(70.,130.)
KRAMPUS_EVERY=(160.,260.)
KRAMPUS_ROAM_SECONDS=50.
KRAMPUS_SPEED=6.8
KRAMPUS_FLEE_SPEED=9.5
KRAMPUS_SIGHT=26.
KRAMPUS_CATCH=1.15
KRAMPUS_HIT_RADIUS=1.25
KRAMPUS_DENS=((-64,-48),(64,-48),(-64,48),(64,48))
def team_count(mode,n):
 count=0 if mode=='off' else 2 if mode=='2' else 4 if mode=='4' else 0 if n<4 else 2 if n<12 else 4
 count=min(count,n)
 return count if count>=2 else 0
def krampus_hits_needed(n): return 5+math.ceil(max(1,n)/8)
STALLS=[(x,z,w,d,STALL_TREATS[i%len(STALL_TREATS)]) for i,(x,z,w,d,*_) in enumerate(q for q in WORLD['props'] if q[6]=='stall')]
# rc.18: the café counter (cocoa) and the gingerbread table in the Wichtelstube serve like stalls.
ROOM_STALLS=[tuple(q) for q in WORLD.get('rooms',{}).get('treats',[])]
# Clear, walkable locations away from existing competition stations.
BOUNCE_PADS=((-53,-40),(50,21),(-22,38),(20,-10))
# rc.11 Nordwiese: sleigh track (stadium oval) and tree toss. Same formulas as
# public/nordwiese.js; the numbers live in world-layout.json.
TRACK=WORLD['track']; TOSS=WORLD['toss']; SANTA=tuple(WORLD['santa'])
TRACK_CX,TRACK_CZ=TRACK['center']; TRACK_L=TRACK['half']; TRACK_R=TRACK['radius']; TRACK_W=TRACK['width']
TRACK_LENGTH=4*TRACK_L+2*math.pi*TRACK_R; GATES_PER_LAP=TRACK['gates']; RACE_LAPS=TRACK['laps']; GATE_SPACING=TRACK_LENGTH/GATES_PER_LAP
_S1=2*TRACK_L; _S2=2*TRACK_L+math.pi*TRACK_R; _S3=4*TRACK_L+math.pi*TRACK_R
GATE_POINTS=5; LAP_POINTS=20; FINISH_BONUS=(60,50,40,30,25,20); FINISH_POINTS=15
FIR_PILES=[tuple(v[:3]) for k,v in WORLD['stations'].items() if k.startswith('firpile')]
TOSS_LIMIT=150; TOSS_MAX_HOLD=6.; TOSS_MARKER_SECONDS=4.
SANTA_REACH=2.4; SANTA_COOLDOWN=45.; SANTA_LEAD=6.; SANTA_FLIGHT_SECONDS=14.
# rc.12: award ceremony on the podium south of the tree, honours and ratings in the final,
# and the new snowman discipline. The numbers live in world-layout.json (make_world.py).
PODIUM=WORLD['podium']; PATHS=WORLD['paths']; SNOW=WORLD['snowman']
PODIUM_STEPS={s[0]:tuple(s[1:]) for s in PODIUM['steps']}
PODIUM_FACING=math.pi  # winners look south at the audience, the audience looks north
# rc.13 Backstube & Werkstatt: recipes, bake times, toys, wishes (numbers in world-layout).
BAKERY=WORLD['bakery']; FACTORY=WORLD['factory']
DOUGHS={'flour':'butter','spice':'ginger'}; CUTTERS={'cut_star':'star','cut_heart':'heart','cut_tree':'tree'}
OVENS=('oven','oven2','oven3'); TOPPINGS=tuple(BAKERY['toppings']); COUNTERS=('cookies','cookies2')
PAPERS=FACTORY['papers']; REPAIRS=('repair','repair2')
# rc.14 Lichterbaum & Schneeballkönig: light stages and top star, targets and the snow king.
TREEFEST=WORLD['treefest']; SNOWFIGHT=WORLD['snowfight']; POWERUPS=SNOWFIGHT['powerups']; CASTLE=SNOWFIGHT['castle']
# rc.18 Bonus-Ereignisse (Goldene Minute, Schneesturm, Bescherung): seconds scale with the round length.
BONUS=WORLD['bonus']; BONUS_KINDS=('golden','storm','santa'); BONUS_SCALE=ROUND/300.
# rc.15 Eisbahn, Schatzkarte & Hürdenlauf: bollards, comets and star chains on the ice,
# treasure chests with clues, hurdles and lap times in the run. Numbers in world-layout.json;
# the formulas below are mirrored in public/parcours.js.
ICERINK=WORLD['icerink']; TREASURE=WORLD['treasure']; HURDLES=WORLD['hurdles']
def on_ice(x,z,y=0.):
 cx,cz=ICERINK['center']; return (x-cx)**2+(z-cz)**2<ICERINK['radius']**2 and y<.15
def chain_points(base,chain): return base+ICERINK['chainStep']*(clamp(chain,1,ICERINK['chainMax'])-1)
def bumper_bounce(x,z,vx,vz,radius=.45,bounce=None):
 # Push a body out of the snow bollards and reflect the velocity towards them. Returns the
 # new position and velocity and the impact speed (0 without contact).
 e=ICERINK['bounce'] if bounce is None else bounce; hit=0.
 for bx,bz,br in ICERINK['bumpers']:
  dx,dz=x-bx,z-bz; d=math.hypot(dx,dz); lim=br+radius
  if d>=lim: continue
  if d<1e-6: dx,dz,d=0.,1.,1.
  nx,nz=dx/d,dz/d; x,z=bx+nx*lim,bz+nz*lim; vn=vx*nx+vz*nz
  if vn<0: vx-=(1+e)*vn*nx; vz-=(1+e)*vn*nz; hit=max(hit,-vn)
 return x,z,vx,vz,hit
def comet_step(x,z,vx,vz,dt):
 # A comet glides straight on and bounces off the rink edge and the bollards without losing speed.
 cx,cz=ICERINK['center']; lim=ICERINK['radius']-1; x+=vx*dt; z+=vz*dt; dx,dz=x-cx,z-cz; d=math.hypot(dx,dz)
 if d>lim:
  nx,nz=dx/d,dz/d; x,z=cx+nx*lim,cz+nz*lim; vn=vx*nx+vz*nz
  if vn>0: vx-=2*vn*nx; vz-=2*vn*nz
 x,z,vx,vz,_=bumper_bounce(x,z,vx,vz,.5,1.)
 return x,z,vx,vz
def zone_radius(age):
 a,b=TREASURE['zone']; return a+(b-a)*clamp(age/TREASURE['reveal'],0,1)
def hurdle_cross(h,ox,oz,x,z):
 # Crossing the hurdle line in running direction, inside its width.
 hx,hz,yaw,_=h; ux,uz=math.sin(yaw),math.cos(yaw); a=(ox-hx)*ux+(oz-hz)*uz; b=(x-hx)*ux+(z-hz)*uz
 if not a<0<=b: return False
 f=a/(a-b); px,pz=ox+(x-ox)*f-hx,oz+(z-oz)*f-hz
 return abs(px*uz-pz*ux)<=HURDLES['width']/2
# rc.16 Quizshow & Schneeburg: mirrored in public/arena.js (same formulas, same numbers).
QUIZSHOW=WORLD['quizshow']; SNOWFORTS=WORLD['snowforts']; FORT_BLOCKS=SNOWFORTS['blocks']
QUIZ_SLOTS=6; ESTIMATE_INDEX=5  # five multiple-choice questions, then the estimate on the number line
def speed_bonus(age_us,window_us):
 # Whole microseconds: full bonus at the start of a question, one point less per step, 0 from
 # `speedUntil` of the question time on.
 until=max(1,int(window_us*QUIZSHOW['speedUntil'])); top=QUIZSHOW['speed']
 return max(0,top-top*max(0,age_us)//until)
def on_line(x,z):
 ln=QUIZSHOW['line']; (x0,z0),(x1,_)=ln['from'],ln['to']
 return x0-.5<=x<=x1+.5 and abs(z-z0)<=ln['width']/2
def estimate_value(x,lo,hi,step):
 (x0,_),(x1,_)=QUIZSHOW['line']['from'],QUIZSHOW['line']['to']
 v=lo+clamp((x-x0)/(x1-x0),0,1)*(hi-lo)
 return min(hi,lo+math.floor((v-lo)/step+.5)*step)
def estimate_x(v,lo,hi):
 (x0,_),(x1,_)=QUIZSHOW['line']['from'],QUIZSHOW['line']['to']; return x0+(x1-x0)*clamp((v-lo)/(hi-lo),0,1)
def estimate_points(guess,answer,lo,hi):
 # Points from the error relative to the whole scale; a near miss is a bullseye with a bonus.
 c=QUIZSHOW['estimate']; e=abs(guess-answer)/(hi-lo)
 pts=math.floor(c['points']*max(0.,1-e/c['tolerance'])+.5); bull=e<=c['bullseye']
 return pts+(c['bullseyeBonus'] if bull else 0),bull
def block_height(hp):
 return SNOWFORTS['height']*(.45+.55*hp/SNOWFORTS['hp']) if hp>0 else 0.
def fort_push(x,z,hps,y=0.,radius=.45):
 # Push a body out of the standing snow blocks it is not jumping over. In the seam between two
 # blocks it leaves along the normal of the wall on its own side: pushing straight away from one
 # block would bounce it into the other and back, and it could slip through.
 lim=SNOWFORTS['radius']+radius; inside=lim*lim-1e-9
 standing=[(bx,bz) for (bx,bz,_,_),hp in zip(FORT_BLOCKS,hps) if hp>0 and y<block_height(hp)]
 for _ in range(3):
  hit=sorted(((x-bx)**2+(z-bz)**2,bx,bz) for bx,bz in standing if (x-bx)**2+(z-bz)**2<lim*lim+1e-6)
  if not hit or hit[0][0]>=inside: break
  if len(hit)==1:
   d2,bx,bz=hit[0]; dx,dz,d=x-bx,z-bz,math.sqrt(d2)
   if d<1e-6: dx,dz,d=-bx,-bz,math.hypot(bx,bz)  # dead centre: towards the tree
   x,z=bx+dx/d*lim,bz+dz/d*lim; continue
  (_,ax,az),(_,cx,cz)=hit[0],hit[1]; mx,mz=(ax+cx)/2,(az+cz)/2; g=math.hypot(cx-ax,cz-az)
  nx,nz=-(cz-az)/g,(cx-ax)/g; side=(x-mx)*nx+(z-mz)*nz
  if abs(side)<1e-6: side=-(mx*nx+mz*nz)  # dead in the seam: towards the tree
  if side<0: nx,nz=-nx,-nz
  out=math.sqrt(max(0.,lim*lim-g*g/4)); x,z=mx+nx*out,mz+nz*out
 return x,z
def german_number(v):
 return f'{v:,}'.replace(',','.') if isinstance(v,int) else str(v).replace('.',',')
# Estimates for the number line: (question, answer, scale from, scale to, step, unit). Village facts
# come from the game itself, so they never drift from the code.
ESTIMATES=[
 ('Wie viele Türchen hat ein klassischer Adventskalender?',24,0,50,1,''),
 ('Wie viele Rentiere ziehen den Schlitten des Weihnachtsmanns, Rudolph mitgezählt?',9,0,20,1,''),
 ('Der wievielte Dezember ist der Nikolaustag?',6,1,31,1,''),
 ('Der wievielte Dezember ist der zweite Weihnachtsfeiertag?',26,1,31,1,''),
 ('Wie viel Grad hat schmelzendes Eis bei normalem Luftdruck?',0,-20,20,1,'°C'),
 ('Wie viele Arme hat ein Schneekristall?',6,0,12,1,''),
 ('Wie viele Minuten hat der Heiligabend?',1440,0,3000,10,''),
 ('Wie viele Geschenke gibt es im Lied „The Twelve Days of Christmas“ insgesamt?',364,0,600,2,''),
 ('Wie viele Zacken hat ein klassischer Herrnhuter Stern?',25,0,50,1,''),
 ('Wie viele volle Wochen hat ein Jahr?',52,0,100,1,''),
 ('Wie viele Tage hat der Dezember?',31,0,60,1,''),
 ('Wie viele goldene Glöckchen hängen im Nordpol-Dorf?',len(BELLS),0,20,1,''),
 ('Wie viele Checkpoints hat der Nordpol-Rundlauf?',len(RACE),0,20,1,''),
 ('Wie viele Tore hat die Schlittenbahn auf der Nordwiese?',TRACK['gates'],0,40,1,''),
 ('Wie viele Emotes kennt ein Wichtel in Nordpol Chaos?',len(EMOTES),0,30,1,''),
 ('Wie viele Outfit-Kombinationen hat der Überraschungs-Wichtel?',len(COLORS)*len(HATS)*len(SKINS)*len(OUTFITS),0,8000,8,''),
 ('Wie viele Wichtel passen höchstens in einen Raum?',MAX_PLAYERS,0,250,1,''),
 ('An wie vielen Orten im Dorf können Schatztruhen versteckt sein?',len(TREASURE['spots']),0,40,1,''),
 ('Wie viele Fragen hat der Quiz-Pool, ohne Schätzfragen?',len(QUIZ),0,300,1,''),
 ('Wie viele Punkte bringt eine goldene Baumkugel?',ORNAMENT_VALUES['gold'],0,100,1,''),
 ('Wie viele Disziplinen hat die Weihnachtsolympiade?',len(GAMES),0,30,1,''),
 ('Wie viele Schneeblöcke haben die vier Schneeburgen zusammen?',len(FORT_BLOCKS),0,50,1,''),
 ('Wie viele Kometen gleiten höchstens gleichzeitig über das Eis?',ICERINK['maxComets'],0,12,1,''),
]
RECIPE_NAMES={'butter':'Butter','ginger':'Lebkuchen','star':'Stern','heart':'Herz','tree':'Tanne','icing':'mit Zuckerguss','sprinkles':'mit Streuseln',
 'teddy':'Teddy','train':'Eisenbahn','robot':'Roboter','rocket':'Rakete','red':'in Rot','green':'in Grün','blue':'in Blau'}
def order_name(order):
 # German name of a bakery order [dough, shape, topping] or a wish [kind, paper].
 if len(order)==3: return ' '.join(x for x in (RECIPE_NAMES[order[0]]+'-'+RECIPE_NAMES[order[1]],RECIPE_NAMES.get(order[2],'')) if x)
 return RECIPE_NAMES[order[0]]+' '+RECIPE_NAMES[order[1]]
CEREMONY_SECONDS=26.
# Beats after the final whistle (seconds): third, second and first place, team, honours, end.
CEREMONY_BEATS=((3,7.),(2,10.5),(1,14.),('team',18.),('awards',21.),('end',CEREMONY_SECONDS))
MEDALS={1:'🥇',2:'🥈',3:'🥉'}
RATE_COOLDOWN=.2
SNOW_DECO=('nose','hat','scarf')
# Honours: [stat, icon, title, best value (max/min), singular, plural]. Values above zero only.
AWARDS=(
 ('toss','📏','Weitester Wurf','max','{} m','{} m'),
 ('lap','🛷','Schnellste Schlittenrunde','min','{:.1f} s','{:.1f} s'),
 ('hits','❄️','Schneeball-Ass','max','{} Treffer','{} Treffer'),
 ('ornaments','🎄','Baumschmuck-Profi','max','{} Kugel','{} Kugeln'),
 ('topstars','🌟','Spitzenstern-Bringer','max','{} Spitzenstern','{} Spitzensterne'),
 ('targets','🎯','Zielscheiben-Ass','max','{} Zielscheibe','{} Zielscheiben'),
 ('kinghits','👑','Königsjäger','max','{} Treffer am König','{} Treffer am König'),
 ('forts','🏰','Burgbaumeister','max','{} Schneeblock','{} Schneeblöcke'),
 ('cookies','🍪','Ofenzauber','max','{} Plätzchen','{} Plätzchen'),
 ('gifts','🎁','Fließband-Champion','max','{} Geschenk','{} Geschenke'),
 ('orders','🧾','Meisterbäckerei','max','{} Bestellung','{} Bestellungen'),
 ('wishes','📜','Wunscherfüller','max','{} Wunsch','{} Wünsche'),
 ('repairs','🔧','Reparatur-Genie','max','{} Reparatur','{} Reparaturen'),
 ('snowmen','⛄','Schneemann-Bauprofi','max','{} Schneemann','{} Schneemänner'),
 ('tallest','🏔️','Höchster Schneemann','max','{:.1f} m','{:.1f} m'),
 ('stars','⭐','Sternenfänger','max','{} Stern','{} Sterne'),
 ('comets','☄️','Kometenfänger','max','{} Komet','{} Kometen'),
 ('chests','🗝️','Schatzjäger','max','{} Schatztruhe','{} Schatztruhen'),
 ('quiz','🧠','Quiz-Genie','max','{} richtige Antwort','{} richtige Antworten'),
 ('speedy','⚡','Blitzmerker','max','{} Tempo-Punkt','{} Tempo-Punkte'),
 ('bullseyes','📏','Schätzkönig','max','{} Volltreffer','{} Volltreffer'),
 ('checkpoints','🏃','Rundlauf-Rakete','max','{} Kontrollpunkt','{} Kontrollpunkte'),
 ('runlap','⏱️','Schnellste Laufrunde','min','{:.1f} s','{:.1f} s'),
 ('hurdles','🚧','Hürdenkönig','max','{} Hürde','{} Hürden'),
 ('krampus','👹','Krampus-Schreck','max','{} Treffer am Krampus','{} Treffer am Krampus'),
 ('punches','🥊','Box-Champion','max','{} Treffer','{} Treffer'),
 ('sledspeed','💨','Rodel-Rakete','max','{} km/h','{} km/h'),
 ('bells','🔔','Glöckchen-Finder','max','{} Glöckchen','{} Glöckchen'),
 ('horns','📯','Lautester Wichtel','max','{}× getrötet','{}× getrötet'),
 ('emotes','💃','Stimmungskanone','max','{} Emote','{} Emotes'),
 ('santa','🎅','Liebling des Weihnachtsmanns','max','{} Geschenk vom Weihnachtsmann','{} Geschenke vom Weihnachtsmann'),
)
def on_path(x,z): return any(abs(x-px)<=w/2 and abs(z-pz)<=d/2 for px,pz,w,d in PATHS)
# rc.17 Rodelhang: free sleds in lobby and preparation, a hill in the track's infield. The same
# formulas are in public/rodel.js; the numbers live in world-layout.json (make_world.py).
SLED=WORLD['sledding']; HILL=SLED['hill']; SLED_RACKS=[tuple(r) for r in SLED['racks']]
def hill_height(x,z):
 # Plateau west edge at `top`, cosine slope towards -x, a short back slope, soft flanks.
 tx,tz=HILL['top']; u=tx-x; v=abs(z-tz); hw=HILL['width']/2; side=HILL['side']
 if v>=hw+side or u>=HILL['length'] or u<=-HILL['plateau']-HILL['back']: return 0.
 f=(1+math.cos(math.pi*u/HILL['length']))/2 if u>=0 else 1. if u>=-HILL['plateau'] else (1+math.cos(math.pi*(-u-HILL['plateau'])/HILL['back']))/2
 g=1. if v<=hw else (1+math.cos(math.pi*(v-hw)/side))/2
 return HILL['height']*f*g
def hill_slope(x,z,e=.05):
 # Central differences: (dh/dx, dh/dz); downhill is the negative gradient.
 return ((hill_height(x+e,z)-hill_height(x-e,z))/(2*e),(hill_height(x,z+e)-hill_height(x,z-e))/(2*e))
def sled_velocity(p,dt,scale=1.):
 # Like the race sleighs, the velocity follows the input with `grip`; the slope pulls downhill.
 top=(SLED['sprint'] if p.run else SLED['speed'])*scale*(SLED['path'] if on_path(p.x,p.z) else 1)
 gx,gz=hill_slope(p.x,p.z); a=1-math.exp(-dt*SLED['grip'])
 p.slide_x+=(p.mx*top-gx*SLED['pull']-p.slide_x)*a; p.slide_z+=(p.mz*top-gz*SLED['pull']-p.slide_z)*a
 return p.slide_x,p.slide_z
# rc.18 Party-Gaudi (numbers in world-layout.json 'gaudi'; the client mirrors them in public/gaudi.js).
GAUDI=WORLD['gaudi']; CANNON=GAUDI['cannon']; ICE_PATCHES=[tuple(q) for q in GAUDI['ice']]; SLIP=GAUDI['slip']; RIDE=GAUDI['ride']; DANCE=GAUDI['dance']
def on_patch(x,z): return any(((x-px)/rx)**2+((z-pz)/rz)**2<=1 for px,pz,rx,rz in ICE_PATCHES)
def near_rack(x,z):
 return next((r for r in SLED_RACKS if (x-r[0])**2+(z-r[1])**2<=SLED['reach']**2 and clear_line(x,z,r[0],r[1],ignore_end=True)),None)
def snowy(x,z):
 # Deep snow: outdoors, off the plaza, the cleared paths and the ice rink.
 ix,iz,ir=SNOW['ice']
 return x*x+z*z>SNOW['plaza']**2 and (x-ix)**2+(z-iz)**2>ir*ir and not on_path(x,z) and not indoors(x,z)
def ball_speed(r):
 # A big snowball is heavy: up to `slow` slower at the largest size (mirrored in game.js).
 return 1-SNOW['slow']*clamp((r-SNOW['start'])/(SNOW['max']-SNOW['start']),0,1)
def snowman_height(balls): return round(sum(2*r for r,_ in balls)*.85,1)
def track_point(s):
 s%=TRACK_LENGTH
 if s<_S1: return TRACK_CX-TRACK_L+s,TRACK_CZ-TRACK_R,1.,0.
 if s<_S2:
  f=-math.pi/2+(s-_S1)/TRACK_R; return TRACK_CX+TRACK_L+TRACK_R*math.cos(f),TRACK_CZ+TRACK_R*math.sin(f),-math.sin(f),math.cos(f)
 if s<_S3: return TRACK_CX+TRACK_L-(s-_S2),TRACK_CZ+TRACK_R,-1.,0.
 f=math.pi/2+(s-_S3)/TRACK_R; return TRACK_CX-TRACK_L+TRACK_R*math.cos(f),TRACK_CZ+TRACK_R*math.sin(f),-math.sin(f),math.cos(f)
def track_offset(s,d):
 x,z,tx,tz=track_point(s); return x-tz*d,z+tx*d
def track_coords(x,z):
 # Nearest centre-line distance and signed sideways offset (positive towards the infield).
 lx,lz=x-TRACK_CX,z-TRACK_CZ
 if lx>TRACK_L: f=math.atan2(lz,lx-TRACK_L); return _S1+(f+math.pi/2)*TRACK_R,TRACK_R-math.hypot(lx-TRACK_L,lz)
 if lx<-TRACK_L:
  f=math.atan2(lz,lx+TRACK_L)
  if f<0: f+=math.tau
  return _S3+(f-math.pi/2)*TRACK_R,TRACK_R-math.hypot(lx+TRACK_L,lz)
 return (lx+TRACK_L,lz+TRACK_R) if abs(lz+TRACK_R)<=abs(lz-TRACK_R) else (_S2+(TRACK_L-lx),TRACK_R-lz)
def on_track(x,z): return abs(track_coords(x,z)[1])<=TRACK_W
def gate_s(k): return (TRACK['finish']+k*GATE_SPACING)%TRACK_LENGTH
def gate_hit(k,x,z):
 gx,gz,tx,tz=track_point(gate_s(k)); dx,dz=x-gx,z-gz; along=dx*tx+dz*tz; lat=-dx*tz+dz*tx
 return abs(lat)<=TRACK_W+.8 and -1<=along<=3
def grid_slot(i):
 g=TRACK['grid']; slot=i%(g['columns']*14); row,col=divmod(slot,g['columns'])
 return track_offset(TRACK['finish']-2.2-row*g['rows'],(col-(g['columns']-1)/2)*g['spacing'])
BOOST_PADS=[track_offset(s,d) for s,d in TRACK['boosts']]
def toss_power(hold):
 c=TOSS['cycle']; ph=(hold%c)/c; return 1-abs(2*ph-1)
def toss_distance(power,runup=False):
 return (TOSS['base']+TOSS['reach']*clamp(power,0,1)**1.5)*(TOSS['runup'] if runup else 1)
ROOMS = {}
LOG = logging.getLogger('christmas')

def now(): return time.monotonic()
def clock_us(t): return round(t*CLOCK_SCALE)
def seconds_left(deadline_us,t_us): return max(0,(deadline_us-t_us+CLOCK_SCALE-1)//CLOCK_SCALE)
def clamp(v,a,b): return max(a,min(b,v))
def stall_distance(stall,x,z):
 sx,sz,w,d,_=stall; return math.hypot(max(0.,abs(x-sx)-w/2),max(0.,abs(z-sz)-d/2))
def nearest_stall(x,z):
 best=min(STALLS+ROOM_STALLS,key=lambda s:stall_distance(s,x,z),default=None)
 return best if best and stall_distance(best,x,z)<=STALL_REACH else None
def near(p,s):
 x,z,r=STATIONS[s]; return (p.x-x)**2+(p.z-z)**2 <= r*r and clear_line(p.x,p.z,x,z,ignore_end=s in ('tree','snowman','chaos'))
# Low obstacles (rc.8): benches and fences can be jumped over and stood on. Their
# "top" is the height the feet must reach; fences get extra clearance so only a high
# jump (gingerbread, low gravity) clears them. Everything else stays a solid wall.
JUMPABLE={'bench':0.,'benchSouth':0.,'fence':.1,'podium':0.}
OBSTACLE_TOPS=[next((q[4]+JUMPABLE[q[6]] for q in WORLD['props'] if q[6] in JUMPABLE and abs(q[0]-ox)<1e-6 and abs(q[1]-oz)<1e-6 and abs(q[2]/2-hx)<1e-6 and abs(q[3]/2-hz)<1e-6),math.inf) for ox,oz,hx,hz in OBSTACLES]
LOWEST_TOP=min(OBSTACLE_TOPS)
def solid(y=0.):
 return OBSTACLES if y<LOWEST_TOP else [o for o,top in zip(OBSTACLES,OBSTACLE_TOPS) if y<top]
def ground_height(x,z,y,margin=.45):
 # Highest jumpable obstacle top under the player's footprint that the feet are at or above.
 if y<LOWEST_TOP: return 0.
 return max((top for (ox,oz,hx,hz),top in zip(OBSTACLES,OBSTACLE_TOPS) if top<=y+1e-6 and abs(x-ox)<hx+margin and abs(z-oz)<hz+margin),default=0.)
def blocked(x,z,margin=.45,y=0.):
 return any(abs(x-ox)<hx+margin and abs(z-oz)<hz+margin for ox,oz,hx,hz in solid(y))
def clear_line(x,z,tx,tz,margin=.03,ignore_end=False,obstacles=None):
 # Exact segment/AABB intersection, including very thin walls.
 minx,maxx=sorted((x,tx)); minz,maxz=sorted((z,tz))
 for ox,oz,hx,hz in (OBSTACLES if obstacles is None else obstacles):
  if ignore_end and abs(tx-ox)<hx and abs(tz-oz)<hz: continue
  if maxx<ox-hx-margin or minx>ox+hx+margin or maxz<oz-hz-margin or minz>oz+hz+margin: continue
  lo,hi=0.,1.
  for a,d,mn,mx in ((x,tx-x,ox-hx-margin,ox+hx+margin),(z,tz-z,oz-hz-margin,oz+hz+margin)):
   if abs(d)<1e-10:
    if a<=mn or a>=mx: lo=2.; break
   else:
    u,v=sorted(((mn-a)/d,(mx-a)/d)); lo=max(lo,u); hi=min(hi,v)
    if lo>hi: break
  if lo<=hi: return False
 return True
def indoors(x,z):
 return any(opened and abs(x-bx)<w/2 and abs(z-bz)<d/2 for _,bx,bz,w,d,_,_,opened in BUILDINGS)
def factory_inside(p): return abs(p.x-34)<11.6 and abs(p.z+25)<11.6
# Coarse walkability grid for the roaming Krampus (built on first use, ~6k cells).
NAV_STEP=1.5
NAV_MARGIN=.65
@functools.cache
def nav_grid():
 cols=int((BOUNDS[1]-BOUNDS[0])/NAV_STEP)+1; rows=int((BOUNDS[3]-BOUNDS[2])/NAV_STEP)+1
 return frozenset((i,j) for i in range(cols) for j in range(rows) if not blocked(BOUNDS[0]+i*NAV_STEP,BOUNDS[2]+j*NAV_STEP,NAV_MARGIN))
def nav_point(c): return (BOUNDS[0]+c[0]*NAV_STEP,BOUNDS[2]+c[1]*NAV_STEP)
def nav_cell(x,z):
 grid=nav_grid(); i,j=round((x-BOUNDS[0])/NAV_STEP),round((z-BOUNDS[2])/NAV_STEP)
 if (i,j) in grid: return (i,j)
 near=[(i+a,j+b) for r in (1,2,3) for a in range(-r,r+1) for b in range(-r,r+1) if (i+a,j+b) in grid]
 return min(near,key=lambda c:(c[0]-i)**2+(c[1]-j)**2,default=None)
def nav_path(x,z,tx,tz):
 # Breadth-first search over the grid (8 directions, no corner cutting). Returns the
 # waypoints after the start cell, or [] when the goal cannot be reached.
 grid=nav_grid(); start,goal=nav_cell(x,z),nav_cell(tx,tz)
 if start is None or goal is None: return []
 if start==goal: return [nav_point(goal)]
 parent={start:None}; queue=collections.deque([start])
 while queue:
  c=queue.popleft()
  if c==goal: break
  for a,b in ((1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1)):
   n=(c[0]+a,c[1]+b)
   if n in parent or n not in grid or (a and b and ((c[0]+a,c[1]) not in grid or (c[0],c[1]+b) not in grid)): continue
   parent[n]=c; queue.append(n)
 if goal not in parent: return []
 path=[]; c=goal
 while c!=start: path.append(nav_point(c)); c=parent[c]
 return path[::-1]


def clean_name(value):
 if not isinstance(value,str): return 'Wichtel'
 return ''.join(c for c in value.strip() if c.isprintable())[:20] or 'Wichtel'

def cosmetic(value, choices):
 return value if isinstance(value,str) and value in choices else choices[0]

def spawn():
 for _ in range(100):
  a=random.uniform(0,math.tau); r=random.uniform(7,9)
  x,z=math.cos(a)*r,math.sin(a)*r
  if not blocked(x,z): return x,z
 return 0,8

class Player:
 def __init__(self,name,color,ws,hat=None,skin=None):
  self.id=secrets.token_hex(4); self.token=secrets.token_urlsafe(24)
  self.name=clean_name(name); self.color=color if color in COLORS else random.choice(COLORS)
  self.ws=ws; self.offline=0; self.x,self.z=spawn(); self.y=0.; self.vy=0.; self.a=0.
  self.mx=self.mz=self.slide_x=self.slide_z=0.; self.run=False; self.last_input=now(); self.kx=self.kz=0.
  self.item=''; self.work=0.; self.work_station=''; self.raw=self.total=0; self.last_action=self.last_shot=self.last_push=0.
  self.hat=cosmetic(hat,HATS); self.skin=cosmetic(skin,SKINS)
  self.emote=''; self.emote_at=-100.; self.last_emote=-100.
  self.buff=''; self.buff_until=0.; self.last_stall=-100.; self.bells=0; self.team=''; self.scare_off=False
  self.trail=[]; self.punch_until=self.knock_until=self.protect_until=0.; self.last_punch=self.last_horn=self.last_surprise=self.last_bounce=-100.; self.pad_inside=False; self.outfit='classic'; self.seat=''; self.toy=''; self.ammo=0; self.last_chat=-100.; self.chat_times=[]; self.scare_pending=False; self.last_scare=-1000.; self.last_seat=-100.; self.joined=now(); self.last_report=-100.; self.checkpoint=0; self.answered=-1; self.answer=-1
  # rc.11: sleigh race (boost, finishing place), tree toss (charging, best throw), Santa's gift.
  self.boost_until=0.; self.place=0; self.charge_at=None; self.best=0; self.throws=0; self.last_santa=-100.
  # rc.12: per-party statistics for the honours, the rolled snowball, lap timing, ratings.
  self.stats={}; self.ball=0.; self.lap_at=None; self.last_rate=-100.
  # rc.15: star chain on the ice, bollard sound cooldown, run lap timing and cleared hurdles.
  self.chain=0; self.chain_at=-100.; self.last_bump=-100.; self.run_at=None; self.run_best=0.; self.hurdle_mark={}
  # rc.17: on a free sled from a rack (lobby and preparation only).
  self.sled=False
  # rc.18 Doppelsitzer: id of the sledding elf this one rides behind ('' when not).
  self.ride=''
  # rc.18 Schneeballschlacht 2.0: power-up kind, charges left and when it runs out.
  self.power=''; self.power_left=0; self.power_until=0.
 def count(self,key,n=1): self.stats[key]=self.stats.get(key,0)+n
 def record(self,key,value,low=False):
  old=self.stats.get(key)
  if old is None or (value<old if low else value>old): self.stats[key]=value
 @property
 def online(self): return self.ws is not None and not self.ws.closed
 def set_emote(self,kind,t):
  # Deadlines, not elapsed times: (t+d)-t can round below d, so "t-start<d" would
  # randomly keep an emote alive at exactly start+d (CI failure after the rc.9 merge).
  if not isinstance(kind,str) or kind not in EMOTES or t<self.last_emote+EMOTE_COOLDOWN: return False
  if abs(self.mx)+abs(self.mz)>.1 or self.y>.15 or t<self.knock_until or t<self.punch_until: return False
  self.emote=kind; self.emote_at=t; self.last_emote=t; self.count('emotes'); return True
 def data(self,t=None):
  t=now() if t is None else t; age=max(0,t-self.emote_at)
  active=self.emote if t<self.emote_at+EMOTE_SECONDS else ''
  return [self.id,self.name,self.color,round(self.x,2),round(self.z,2),round(self.y,2),round(self.a,2),self.item,self.raw,self.total,int(self.online),self.hat,self.skin,active,round(age,2) if active else 0,int(self.run),round(self.work,2),self.seat,self.toy,self.ammo,self.outfit,round(max(0,self.punch_until-t),3),round(max(0,self.knock_until-t),3),self.buff if t<self.buff_until else '',round(max(0,self.buff_until-t),1),round(max(0,self.last_stall+STALL_COOLDOWN-t),1),self.bells,self.team,self.ride,self.power if self.power_left>0 and t<self.power_until else '',self.power_left if self.power_left>0 and t<self.power_until else 0]

class Room:
 def __init__(self,code,p,duration):
  self.code=code; self.players={p.id:p}; self.host=p.id; self.duration=duration
  self._started_us=None; self.phase='lobby'; self.round=-1; self.game='tree'; self.projectiles=[]; self.stars=[]
  self.last_active=now(); self._round_end_us=0; self.events=[]; self.shots=0; self.last_awarded=-1
  self.last_result=[]; self.paused_at=None; self.locked=False; self.mode='classic'; self.playlist=list(GAMES); self.schedule=[]; self.quiz_order=[]; self.quiz_index=-1; self.quiz_seen=set(); self.quiz_perm={}; self.event_seq=0; self.weather='twilight'; self.modifier='normal'; self.history=[]; self.final_results=[]; self.props=[]; self.prop_seq=0; self.ornaments=[]; self.belt_items=[]; self.belt_seq=0; self.tree_count=0; self.tree_decorations=[]; self.seed_props(); self.voice_peers={}; self.chat=[]; self.chat_seq=0; self.last_chat_sent=0; self.toys=[]; self.toy_seq=0; self.next_scare=now()+random.uniform(45,100); self.next_gift_rain=now()+random.uniform(*GIFT_RAIN_FIRST); self.effects=[]; self.sfx=[]; self.sfx_seq=0; self.last_sfx_sent=0; self.seed_toys()
  self.stretch=False; self.team_mode='auto'; self.teams=[]; self.team_points={}; self.team_round=[]; self.final_teams=[]
  self.krampus=None; self.next_krampus=now()+random.uniform(*KRAMPUS_FIRST); self.last_krampus_emit=-100.
  self.tosses=[]; self.toss_seq=0; self.toss_best=0; self.finishers=0; self.santa_flight=None; self.santa_for=None
  self.ceremony_at=None; self.ceremony_done=set(); self.podium=[]; self.honours=[]; self.final_awards=[]; self.ratings={}; self.snowmen=[]; self.snow_seq=0
  self.trays=[]; self.tray_seq=0; self.orders=[]; self.order_seq=0
  self.tree_stage=0; self.tree_helpers=set(); self.top_star=None; self.targets=[]; self.target_seq=0; self.snow_king=None
  self.comets=[]; self.comet_seq=0; self.chests=[]; self.chest_seq=0; self.hurdles_down={}; self.run_record=None
  # rc.16: the estimate of this quiz round, estimates already asked, its result; snow fort blocks.
  self.quiz_estimate=None; self.estimate_seen=set(); self.estimate_done=False; self.estimate_result=None
  self.fort_hp=[SNOWFORTS['hp']]*len(FORT_BLOCKS); self.fort_down={}
  # rc.18 Party-Gaudi: last group dance announcement, the plaza cannon's last shot and aim.
  self.last_group_dance=-100.; self.cannon_at=-100.; self.cannon_aim=0.
  # rc.18 Schneeballschlacht 2.0: [id, x, z, kind, born] on the snow, the castle holder.
  self.powerups=[]; self.powerup_seq=0; self.next_powerup=0.; self.castle_team=''; self.castle_since=0.; self.castle_next=0.
  self.bonus=None; self.bonus_gifts=[]; self.bonus_seq=0
  self.roster_sent={}; self.roster_next=0.; self.roster_full=True
 @property
 def started(self):
  return None if self._started_us is None else self._started_us/CLOCK_SCALE
 @property
 def round_end(self): return self._round_end_us/CLOCK_SCALE
 def emit(self,text): self.events.append(str(text)[:150]); self.events=self.events[-6:]; self.event_seq+=1
 def sound(self,kind,x,z,t,actor='',target=''):
  # Monotonic IDs + bounded short-lived event history. Only one event per salvo.
  self.sfx_seq+=1; self.sfx.append([self.sfx_seq,kind,round(x,2),round(z,2),actor,target,t]); self.sfx=self.sfx[-160:]
  return self.sfx_seq
 def burst(self,x,z,t,eid):
  self.effects.append([-eid,round(x,2),round(z,2),t]); self.effects=self.effects[-20:]
 def chaos_allowed(self): return self.phase in ('lobby','free') and self.paused_at is None
 def clear_chaos(self):
  self.sfx=[]; self.effects=[]
  for p in self.players.values():
   if p.knock_until: p.kx=p.kz=0.
   p.punch_until=p.knock_until=p.protect_until=0.; p.pad_inside=False; p.buff=''; p.buff_until=0.; p.sled=False; p.ride=''; p.power=''; p.power_left=0
 def rewound(self,q,when):
  # Trail sample closest to `when`, or None when the trail has no sample near it.
  best=min(q.trail,key=lambda e:abs(e[0]-when),default=None)
  return (best[1],best[2],best[3]) if best and abs(best[0]-when)<=.08 else None
 def punch(self,p,t):
  if not self.chaos_allowed() or p.seat or p.y>.4 or t<p.knock_until or t<p.last_punch+.85: return
  p.last_punch=t; p.punch_until=t+PUNCH_SECONDS; p.emote=''; dx,dz=math.sin(p.a),math.cos(p.a)
  self.sound('punch',p.x,p.z,t,p.id)
  targets=[]
  for q in self.players.values():
   if q is p or not q.online or q.seat or t<q.protect_until: continue
   best=None
   for qx,qz,qy in [(q.x,q.z,q.y)]+[pos for pos in (self.rewound(q,t-back) for back in PUNCH_REWIND) if pos]:
    if abs(qy-p.y)>.65: continue
    x,z=qx-p.x,qz-p.z; d=math.hypot(x,z)
    if .05<d<=PUNCH_REACH and x*dx+z*dz>=d*PUNCH_CONE and clear_line(p.x,p.z,qx,qz) and (best is None or d<best[0]): best=(d,x,z)
   if best: targets.append((best[0],q.id,q,best[1],best[2]))
  if not targets: return
  d,_,q,hx,hz=min(targets,key=lambda v:(v[0],v[1])); p.a=math.atan2(hx,hz)%math.tau; dx,dz=hx/d,hz/d; q.knock_until=t+KNOCK_SECONDS; q.protect_until=t+2.0; q.punch_until=0.; q.emote=''; q.work=0.; q.work_station=''; q.kx=clamp(q.kx+dx*10,-12,12); q.kz=clamp(q.kz+dz*10,-12,12)
  self.sound('bonk',q.x,q.z,t,p.id,q.id); p.count('punches')
 def horn(self,p,t):
  if not self.chaos_allowed() or t<p.last_horn+3 or t<p.knock_until: return
  p.last_horn=t; p.count('horns'); eid=self.sound('horn',p.x,p.z,t,p.id); self.burst(p.x,p.z,t,eid)
 def surprise(self,p,t):
  if not self.chaos_allowed() or p.seat or p.item!='gift' or t<p.last_surprise+2 or t<p.knock_until: return
  p.last_surprise=t; p.item=''; p.emote=''; kind=random.choice(('confetti','spring','bonus'))
  if kind=='spring': p.vy=max(p.vy,9.0)
  elif kind=='bonus': p.toy=random.choice(tuple(TOYS)); p.ammo=TOYS[p.toy][0]
  eid=self.sound('surpriseConfetti' if kind=='confetti' else kind,p.x,p.z,t,p.id); self.burst(p.x,p.z,t,eid)
 def bounce_tick(self,p,t):
  on=any((p.x-x)**2+(p.z-z)**2<1.35**2 for x,z in BOUNCE_PADS) if self.chaos_allowed() else False
  if on and not p.pad_inside and not p.seat and t>=p.knock_until and p.y<=.08 and p.vy<=0 and t>=p.last_bounce+2:
   p.last_bounce=t; p.vy=10.4; p.emote=''; eid=self.sound('springpad',p.x,p.z,t,p.id); self.burst(p.x,p.z,t,eid)
  p.pad_inside=on
 def seed_props(self):
  self.props=[]
  for i in range(18):
   _,x,z=self.new_hunt(i); self.add_prop(x,z)
 def add_prop(self,x,z):
  if len(self.props)>=40 or not (BOUNDS[0]+1<x<BOUNDS[1]-1 and BOUNDS[2]+1<z<BOUNDS[3]-1): return False
  if blocked(x,z,.5): return False
  self.prop_seq+=1; self.props.append([self.prop_seq,round(x,2),round(z,2)]); return True
 def random_player(self,p):
  # The network join path never trusts user-selected cosmetic fields.
  occupied={(q.color,q.hat,q.skin,q.outfit) for q in self.players.values() if q is not p}
  available=[(c,h,s,o) for c in COLORS for h in HATS for s in SKINS for o in OUTFITS if (c,h,s,o) not in occupied]
  p.color,p.hat,p.skin,p.outfit=random.choice(available)
 def chat_message(self,p,text,t):
  if not isinstance(text,str): return False
  text=''.join(c for c in text if c.isprintable()).strip()[:240]
  p.chat_times=[a for a in p.chat_times if t<a+10]
  if not text or len(p.chat_times)>=5 or t<p.last_chat+.7: return False
  p.last_chat=t; p.chat_times.append(t); self.chat_seq+=1
  self.chat.append([self.chat_seq,p.id,p.name,text]); self.chat=self.chat[-200:]; return True
 def seed_toys(self):
  self.toys=[]
  for i in range(min(18,max(9,len(self.players)//4))): self.spawn_toy(list(TOYS)[i%len(TOYS)])
 def spawn_toy(self,kind):
  for _ in range(40):
   _,x,z=self.new_hunt(0)
   if x*x+z*z>12**2 and not any((x-q[1])**2+(z-q[2])**2<4**2 for q in self.toys):
    self.toy_seq+=1; self.toys.append([self.toy_seq,x,z,kind]); return
 def toy_allowed(self): return self.phase in ('lobby','free') or (self.phase=='contest' and self.game=='snowballs')
 def pickup_toy(self,p,t):
  if not self.toy_allowed() or p.seat or p.y>.15 or t<p.last_action+.33: return
  q=min((q for q in self.toys if (p.x-q[1])**2+(p.z-q[2])**2<2.2**2 and clear_line(p.x,p.z,q[1],q[2])),key=lambda q:(p.x-q[1])**2+(p.z-q[2])**2,default=None)
  if q is not None:
   self.toys.remove(q); p.toy=q[3]; p.ammo=TOYS[p.toy][0]; p.last_action=t; self.spawn_toy(q[3])
 def stand(self,p):
  if not p.seat: return
  seat=next((q for q in SEATS if q[0]==p.seat),None); p.seat=''
  if seat:
   _,x,z,front=seat
   for nx,nz in ((x,front),(x+.7,front),(x-.7,front),(x,front+.7)):
    if not blocked(nx,nz): p.x,p.z=nx,nz; break
  p.kx=p.kz=p.mx=p.mz=0.
 def sit(self,p,t):
  if t<p.last_seat+.35: return
  p.last_seat=t
  if p.seat: self.stand(p); return
  if self.phase not in ('lobby','free') or p.y>.15 or p.item or p.work or p.sled or p.ride: return
  occupied={q.seat for q in self.players.values() if q.online and q.seat}
  choices=[q for q in SEATS if q[0] not in occupied and not blocked(q[1],q[3]) and (p.x-q[1])**2+(p.z-q[3])**2<1.6**2 and clear_line(p.x,p.z,q[1],q[3])]
  if choices:
   seat,x,z,_=min(choices,key=lambda q:(p.x-q[1])**2+(p.z-q[3])**2); p.seat=seat; p.x,p.z,p.a=x,z,SEAT_ANGLE[seat]; p.mx=p.mz=p.kx=p.kz=p.y=p.vy=0.; p.emote=''
 def gift_rain_tick(self,t):
  if not self.chaos_allowed() or t<self.next_gift_rain: return 0
  self.next_gift_rain=t+random.uniform(*GIFT_RAIN_EVERY)
  if not any(p.online for p in self.players.values()): return 0
  placed=0
  for _ in range(80):
   if placed>=GIFT_RAIN_COUNT or len(self.props)>=40: break
   a=random.uniform(0,math.tau); r=random.uniform(9,26); x,z=math.cos(a)*r,math.sin(a)*r+4
   if not indoors(x,z) and self.add_prop(x,z): placed+=1
  if placed: self.emit(f'🎁 Geschenkeregen! {placed} Geschenke sind auf dem Dorfplatz gelandet.'); self.sound('surpriseConfetti',0,8,t)
  return placed
 def krampus_data(self,t):
  k=self.krampus
  if not k: return None
  return [round(k['x'],2),round(k['z'],2),round(k['a'],2),int(k['flee']),k['hits'],k['need'],round(max(0.,t-k['born']),2),k['target']]
 def krampus_prey(self,p,t):
  # Benches and houses are safe; switched-off, knocked-down and just-caught elves too.
  return p.online and not p.scare_off and not p.seat and p.y<.9 and not indoors(p.x,p.z) and t>=p.protect_until and t>=p.knock_until
 def krampus_tick(self,t,dt):
  k=self.krampus
  if not self.chaos_allowed():
   self.krampus=None; return
  if k is None:
   if t<self.next_krampus: return
   self.next_krampus=t+random.uniform(*KRAMPUS_EVERY)
   prey=[p for p in self.players.values() if p.online and not p.scare_off]
   if not prey: return
   q=random.choice(prey); x,z=min(KRAMPUS_DENS,key=lambda d:(d[0]-q.x)**2+(d[1]-q.z)**2)
   self.krampus={'x':float(x),'z':float(z),'a':math.atan2(-x,-z)%math.tau,'born':t,'until':t+KRAMPUS_ROAM_SECONDS,'hits':0,'need':krampus_hits_needed(len(prey)),'hitters':{},'flee':False,'target':'','path':[],'goal':None,'replan':0.,'caught':0,'stuck':0.}
   self.emit('👹 Der Krampus ist im Dorf! Renn mit Shift, flüchte ins Haus oder auf eine Bank – Schneebälle (F) vertreiben ihn.')
   self.sound('krampusRoar',x,z,t)
   return
  if t<k['born']+1.2: return  # still climbing out of the snow
  if not k['flee'] and t>=k['until']:
   k['flee']=True; k['path']=[]; k['target']=''; self.emit('👹 Der Krampus zieht weiter.')
  if k['flee']:
   gx,gz=min(KRAMPUS_DENS,key=lambda d:(d[0]-k['x'])**2+(d[1]-k['z'])**2)
   if (k['x']-gx)**2+(k['z']-gz)**2<1.5**2 or t>k['until']+20: self.krampus=None; return
   self.krampus_step(k,gx,gz,KRAMPUS_FLEE_SPEED,t,dt); return
  q=self.players.get(k['target'])
  if not q or not self.krampus_prey(q,t) or (q.x-k['x'])**2+(q.z-k['z'])**2>(KRAMPUS_SIGHT+6)**2:
   k['target']=''; options=[p for p in self.players.values() if self.krampus_prey(p,t) and (p.x-k['x'])**2+(p.z-k['z'])**2<KRAMPUS_SIGHT**2]
   q=min(options,key=lambda p:(p.x-k['x'])**2+(p.z-k['z'])**2,default=None)
   if q: k['target']=q.id; k['path']=[]
  if q:
   if (q.x-k['x'])**2+(q.z-k['z'])**2<KRAMPUS_CATCH**2: self.krampus_catch(k,q,t); return
   self.krampus_step(k,q.x,q.z,KRAMPUS_SPEED,t,dt); return
  # Nobody in sight: stroll towards a random elf.
  if k['goal'] is None or (k['goal'][0]-k['x'])**2+(k['goal'][1]-k['z'])**2<2**2:
   others=[p for p in self.players.values() if p.online and not p.scare_off]
   r=random.choice(others) if others else None
   k['goal']=(r.x+random.uniform(-5,5),r.z+random.uniform(-5,5)) if r else (random.uniform(-40,40),random.uniform(-35,35)); k['path']=[]
  self.krampus_step(k,*k['goal'],KRAMPUS_SPEED*.9,t,dt)
 def krampus_step(self,k,tx,tz,speed,t,dt):
  # Straight towards the goal when the way is free, otherwise along a grid path.
  if clear_line(k['x'],k['z'],tx,tz,NAV_MARGIN): wx,wz=tx,tz; k['path']=[]
  else:
   if not k['path'] or t>=k['replan']:
    k['path']=nav_path(k['x'],k['z'],tx,tz); k['replan']=t+.7
    if not k['path']: k['target']=''; k['goal']=None; return
   path=k['path']
   while len(path)>1 and ((path[0][0]-k['x'])**2+(path[0][1]-k['z'])**2<.7**2 or clear_line(k['x'],k['z'],path[1][0],path[1][1],NAV_MARGIN)): path.pop(0)
   wx,wz=path[0]
  dx,dz=wx-k['x'],wz-k['z']; d=math.hypot(dx,dz)
  if d<1e-6: return
  step=min(d,speed*dt); ux,uz=dx/d,dz/d; k['a']=math.atan2(ux,uz)%math.tau; ox,oz=k['x'],k['z']
  nx=clamp(k['x']+ux*step,BOUNDS[0],BOUNDS[1])
  if not blocked(nx,k['z'],NAV_MARGIN-.1): k['x']=nx
  nz=clamp(k['z']+uz*step,BOUNDS[2],BOUNDS[3])
  if not blocked(k['x'],nz,NAV_MARGIN-.1): k['z']=nz
  k['stuck']=k['stuck']+dt if (k['x']-ox)**2+(k['z']-oz)**2<(step*.25)**2 else 0.
  if k['stuck']>.8: k['stuck']=0.; k['path']=[]; k['replan']=0.; k['goal']=None
 def krampus_catch(self,k,q,t):
  dx,dz=q.x-k['x'],q.z-k['z']; d=math.hypot(dx,dz) or 1.
  q.knock_until=t+1.3; q.protect_until=t+5.; q.punch_until=0.; q.emote=''; q.work=0.; q.work_station=''
  q.kx=clamp(q.kx+dx/d*9,-12,12); q.kz=clamp(q.kz+dz/d*9,-12,12)
  if q.item=='gift': self.add_prop(q.x,q.z)
  q.item=''; k['target']=''; k['path']=[]; k['caught']+=1
  self.sound('krampusCatch',q.x,q.z,t,'',q.id)
  if t>self.last_krampus_emit+4: self.last_krampus_emit=t; self.emit(f'👹 Der Krampus hat {q.name} erwischt!')
 def krampus_hit(self,k,s,t):
  k['hits']+=1; k['hitters'][s[1]]=k['hitters'].get(s[1],0)+1
  if s[1] in self.players: self.players[s[1]].count('krampus')
  self.sound('snowhit' if s[8]!='gift' else 'giftpop',s[2],s[3],t,s[1])
  if k['hits']<k['need']: return
  # Driven off: he flees and loses his sack of gifts.
  k['flee']=True; k['until']=t; k['path']=[]; k['target']=''
  best=max(k['hitters'].items(),key=lambda kv:kv[1],default=None); hero=self.players.get(best[0]) if best else None
  self.emit('🎉 Krampus vertrieben! '+(f'Meiste Treffer: {hero.name} ({best[1]}). ' if hero else '')+'Er hat seinen Geschenkesack verloren!')
  self.burst(k['x'],k['z'],t,self.sound('surpriseConfetti',k['x'],k['z'],t,s[1]))
  for i in range(5):
   a=i*math.tau/5; x,z=k['x']+math.sin(a)*1.6,k['z']+math.cos(a)*1.6
   if not indoors(x,z): self.add_prop(x,z)
 def scare_tick(self,t):
  if self.phase not in ('lobby','free','contest') or self.paused_at is not None or t<self.next_scare: return
  self.next_scare=t+random.uniform(50,110)
  candidates=[p for p in self.players.values() if p.online and t>p.last_scare+240 and not p.scare_pending and not p.scare_off]
  if candidates:
   p=random.choice(candidates); p.last_scare=t; p.scare_pending=True
 def reset(self):
  self._started_us=None; self.phase='lobby'; self.round=-1; self.last_awarded=-1; self.game='tree'; self.projectiles=[]; self.stars=[]; self.last_result=[]; self.paused_at=None; self.quiz_index=-1; self.history=[]; self.final_results=[]; self.schedule=[]; self.quiz_seen=set(); self.quiz_perm={}; self.weather='twilight'; self.modifier='normal'; self.ornaments=[]; self.belt_items=[]; self.tree_count=0; self.tree_decorations=[]; self.seed_props()
  self.estimate_seen=set(); self.quiz_estimate=None; self.estimate_done=False; self.estimate_result=None; self.reset_forts()
  self.players={k:p for k,p in self.players.items() if p.online}
  self.seed_toys(); self.clear_chaos(); self.stretch=False; self.teams=[]; self.team_points={}; self.team_round=[]; self.final_teams=[]; self.clear_nordwiese(); self.bonus=None; self.bonus_gifts=[]
  self.ceremony_at=None; self.ceremony_done=set(); self.podium=[]; self.honours=[]; self.final_awards=[]; self.ratings={}; self.snowmen=[]
  for p in self.players.values():
   p.stats={}; p.ball=0.; p.lap_at=None; p.chain=0; p.run_at=None; p.run_best=0.; p.hurdle_mark={}
   p.seat=p.toy=''; p.ammo=0; p.emote=''; p.total=p.raw=0; p.item=''; p.work=0.; p.work_station=''; p.x,p.z=spawn(); p.kx=p.kz=p.mx=p.mz=p.slide_x=p.slide_z=p.y=p.vy=0; p.run=False; p.checkpoint=0; p.answered=-1; p.answer=-1; p.team=''
 def start(self,d):
  if d not in DURATIONS: return
  self.reset(); self.duration=d; self._started_us=clock_us(now())
  if self.mode=='custom':
   self.schedule=(self.playlist*((d//5+len(self.playlist)-1)//len(self.playlist)))[:d//5]
  else:
   self.schedule=list(GAMES[:6])+random.sample(GAMES[6:],len(GAMES)-6) if self.mode=='classic' else random.sample(GAMES,len(GAMES))
   while len(self.schedule)<d//5:
    cycle=random.sample(GAMES,len(GAMES))
    if cycle[0]==self.schedule[-1]: cycle.append(cycle.pop(0))
    self.schedule.extend(cycle)
  self.schedule=self.schedule[:d//5]; self.emit('Die Weihnachtsolympiade beginnt!'); self.assign_teams()
 def assign_teams(self):
  # Shuffled round robin: team sizes differ by at most one.
  online=[p for p in self.players.values() if p.online]; n=team_count(self.team_mode,len(online))
  self.teams=[k for k,_ in TEAMS[:n]]; self.team_points={k:0 for k in self.teams}; self.team_round=[]
  for p in self.players.values(): p.team=''
  random.shuffle(online)
  for i,p in enumerate(online): p.team=self.teams[i%n] if n else ''
  if n: self.emit(f'{n} Teams: '+' · '.join(TEAM_NAMES[k] for k in self.teams)+'. Jede Runde zählt auch für dein Team!')
 def join_team(self,p):
  # Late joiners go to the smallest team; ties go to the team that is behind.
  if not self.teams or p.team in self.teams: return
  size={k:0 for k in self.teams}
  for q in self.players.values():
   if q.online and q is not p and q.team in size: size[q.team]+=1
  p.team=min(self.teams,key=lambda k:(size[k],self.team_points.get(k,0),self.teams.index(k)))
 def team_rows(self):
  return [[k,self.team_points.get(k,0),sum(1 for q in self.players.values() if q.online and q.team==k)] for k in self.teams]
 def pause(self,t):
  if self._started_us is None or self.phase in ('lobby','final') or self.paused_at is not None: return False
  self.paused_at=t; self.clear_chaos()
  for p in self.players.values(): p.mx=p.mz=p.slide_x=p.slide_z=0; p.run=False
  self.emit('Spielpause. Zeit und Punkte sind eingefroren.'); return True
 def resume(self,t):
  if self.paused_at is None: return False
  delta_us=max(0,clock_us(t)-clock_us(self.paused_at)); self._started_us+=delta_us; self._round_end_us+=delta_us; self.paused_at=None
  for p in self.players.values():
   if p.lap_at is not None: p.lap_at+=delta_us/CLOCK_SCALE  # a pause does not count into the lap time
  for q in self.trays: q[5]+=delta_us/CLOCK_SCALE  # nothing bakes during a pause
  for q in self.targets: q[4]+=delta_us/CLOCK_SCALE  # targets keep their remaining time
  # rc.15: chains, lap times, hidden comets and chests, fallen hurdles keep their time too.
  shift=delta_us/CLOCK_SCALE
  for p in self.players.values():
   p.chain_at+=shift
   if p.run_at is not None: p.run_at+=shift
  for q in self.comets: q[5]+=shift
  for q in self.chests: q[5]+=shift
  self.hurdles_down={i:d+shift for i,d in self.hurdles_down.items()}
  self.fort_down={i:d+shift for i,d in self.fort_down.items()}  # rc.16: collapsed blocks keep their time
  if self.bonus:  # rc.18: the bonus event, Santa's flight and his gifts keep their time
   for k in ('at','until'): self.bonus[k]+=shift
   if self.bonus['kind']=='santa' and self.santa_flight is not None: self.santa_flight+=shift
  for g in self.bonus_gifts: g[4]+=shift; g[5]+=shift
  self.emit('Weiter geht es!'); return True
 def stop(self,t):
  if self.phase in ('lobby','final'): return
  self.finish(t,'Partie beendet!'); self._started_us=clock_us(t)-(self.duration//5)*ROUND_US
 def finish(self,t,text):
  # One final whistle for both ways into the final (time is up, or the host stops early).
  # The ceremony event comes before the team announcement, which stays the last event.
  if self.phase=='contest' and self.game=='quiz': self.resolve_estimate(t)
  self.award(); self.capture_final(); self.phase='final'; self.paused_at=None; self.clear_chaos(); self.projectiles=[]; self.stars=[]; self.ornaments=[]; self.belt_items=[]; self.tosses=[]; self.snowmen=[]; self.trays=[]; self.orders=[]; self.stretch=False; self.targets=[]; self.top_star=None; self.snow_king=None
  self.comets=[]; self.chests=[]; self.hurdles_down={}; self.run_record=None; self.reset_forts()
  self.emit(text); self.begin_ceremony(t); self.announce_team_winner()
 def capture_final(self):
  self.final_results=[{'name':q.name,'points':q.total,'id':q.id,'team':q.team} for q in sorted(self.players.values(),key=lambda q:(-q.total,q.name,q.id))]
  self.final_teams=[{'team':k,'name':TEAM_NAMES[k],'points':pts,'members':n} for k,pts,n in sorted(self.team_rows(),key=lambda r:(-r[1],self.teams.index(r[0])))]
  self.final_awards=self.compute_awards()
 def compute_awards(self):
  rows=[]
  for key,icon,title,best,one,many in AWARDS:
   values={}
   for q in self.players.values():
    v=bin(q.bells).count('1') if key=='bells' else q.stats.get(key,0)
    if v>0: values[q.id]=(q,v)
   if not values: continue
   top=(min if best=='min' else max)(v for _,v in values.values())
   names=[q.name for q,v in sorted(values.values(),key=lambda e:(e[0].name,e[0].id)) if v==top]
   text=(one if top==1 else many).format(top)
   rows.append([icon,title,names[:4],text.replace('.',',') if isinstance(top,float) else text])
  return rows
 # rc.12 award ceremony -------------------------------------------------------------
 def place_player(self,p,x,z,y,a):
  self.stand(p); p.x,p.z,p.y,p.a=x,z,y,a; p.vy=p.mx=p.mz=p.kx=p.kz=p.slide_x=p.slide_z=0.; p.run=False; p.trail=[]; p.emote=''; p.work=0.; p.work_station=''; p.item=''; p.knock_until=p.punch_until=0.
 def begin_ceremony(self,t):
  # Competition ranking: ties share a place (and a step, at most two elves per step).
  # Winners must have points; offline winners are named but have no avatar on the step.
  self.ceremony_at=t; self.ceremony_done=set(); self.podium=[]; self.honours=[]; self.ratings={}
  rank={}; prev=None; place=0
  for i,row in enumerate(self.final_results):
   if row['points']!=prev: place=i+1; prev=row['points']
   rank[row['id']]=place
  for place in (1,2,3):
   rows=[row for row in self.final_results if rank[row['id']]==place and row['points']>0]
   if not rows: continue
   self.honours.append([place,[row['name'] for row in rows],rows[0]['points']])
   here=[q for q in (self.players.get(row['id']) for row in rows) if q and q.online][:2]
   x,z,top=PODIUM_STEPS[place]
   for i,q in enumerate(here):
    self.place_player(q,x+(0. if len(here)==1 else (-.3,.3)[i]),z,top,PODIUM_FACING); self.podium.append([q.id,place])
  # Everybody else gathers in rows in front of the podium, the best placed in front.
  on={e[0] for e in self.podium}; a=PODIUM['audience']; n=a['columns']; slot=0
  cols=sorted(range(n),key=lambda c:(abs(c-(n-1)/2),c))
  for q in sorted((q for q in self.players.values() if q.online and q.id not in on),key=lambda q:(rank.get(q.id,10**6),q.name,q.id)):
   while slot<n*12:
    row,c=divmod(slot,n); slot+=1; x=(cols[c]-(n-1)/2)*a['spacing']; z=a['z']+row*a['row']
    if not blocked(x,z): self.place_player(q,x,z,0.,(PODIUM_FACING+math.pi)%math.tau); break
  for q in self.players.values():
   if not q.online: q.item=''
  self.emit('🏆 Siegerehrung am Weihnachtsbaum! Alle Wichtel versammeln sich vor dem Podest.')
  self.sound('jingle',0,PODIUM_STEPS[1][1],t)
 def on_podium(self,p,t):
  return self.phase=='final' and self.ceremony_at is not None and t<self.ceremony_at+CEREMONY_SECONDS and any(e[0]==p.id for e in self.podium)
 def ceremony_tick(self,t):
  # Deadlines, not elapsed times: a beat fires once t reaches start+offset.
  if self.phase!='final' or self.ceremony_at is None: return
  for beat,at in CEREMONY_BEATS:
   if beat in self.ceremony_done or t<self.ceremony_at+at: continue
   self.ceremony_done.add(beat)
   if beat in (1,2,3): self.honour(beat,t)
   elif beat=='team':
    if self.final_teams and self.final_teams[0]['points']>0: self.sound('fanfare',0,PODIUM_STEPS[1][1],t)
   elif beat=='awards':
    if self.final_awards: self.emit('🎖️ Ehrungen: '+' · '.join(f'{a[0]} {a[1]}: '+' & '.join(a[2]) for a in self.final_awards[:3])+(' …' if len(self.final_awards)>3 else ''))
   else:
    self.emit('Danke fürs Mitspielen! Frohe Weihnachten! 🎄'); self.sound('jingle',0,PODIUM_STEPS[1][1],t)
 def honour(self,place,t):
  h=next((h for h in self.honours if h[0]==place),None)
  if not h: return
  names=' & '.join(h[1])
  self.emit(f'🥇 Sieg: {names} mit {h[2]} Punkten! Herzlichen Glückwunsch!' if place==1 else f'{MEDALS[place]} Platz {place}: {names} ({h[2]} Punkte)')
  x,z,_=PODIUM_STEPS[place]; self.burst(x,z,t,self.sound('fanfare',x,z,t))
  for pid,step in self.podium:
   q=self.players.get(pid)
   if q and step==place: q.item=f'trophy{place}'; q.emote='cheer'; q.emote_at=t
 def played(self): return list(dict.fromkeys(h['game'] for h in self.history))
 def rate(self,p,game,stars,t):
  # One to five stars per discipline that was actually played; the last vote counts.
  if self.phase!='final' or type(stars) is not int or not 1<=stars<=5 or not isinstance(game,str) or game not in self.played() or t<p.last_rate+RATE_COOLDOWN: return False
  p.last_rate=t; self.ratings.setdefault(p.id,{})[game]=stars; return True
 def rating_counts(self):
  out={}
  for votes in self.ratings.values():
   for game,stars in votes.items(): out.setdefault(game,[0]*5)[stars-1]+=1
  return out
 def rating_report(self):
  return {g:{'average':round(sum((i+1)*c for i,c in enumerate(cs))/sum(cs),2),'votes':sum(cs),'stars':cs} for g,cs in self.rating_counts().items()}
 def ceremony_data(self,t):
  if self.phase!='final' or self.ceremony_at is None: return None
  return {'age':round(max(0.,t-self.ceremony_at),2),'honours':self.honours,'podium':self.podium,'awards':self.final_awards,'played':self.played(),'ratings':self.rating_counts()}
 def announce_team_winner(self):
  if not self.final_teams or self.final_teams[0]['points']<=0: return
  best=[r['name'] for r in self.final_teams if r['points']==self.final_teams[0]['points']]
  self.emit(('🏆 Teamsieg: ' if len(best)==1 else '🏆 Geteilter Teamsieg: ')+' & '.join(best)+'!')
 def remove(self,p):
  self.players.pop(p.id,None)
  peer=self.voice_peers.pop(p.id,None)
  if peer and not peer.ws.closed: asyncio.create_task(peer.ws.close())
  if self.host==p.id:
   online=[q for q in self.players.values() if q.online]
   if online: self.host=min(online,key=lambda q:q.joined).id
  self.emit(p.name+' hat den Raum verlassen.')
 def award(self):
  if self.round<0 or self.last_awarded==self.round: return
  self.last_awarded=self.round
  ranked=sorted((p for p in self.players.values() if p.online or p.raw>0),key=lambda p:-p.raw)
  n=len(ranked); prev=None; rank=0; result=[]; earned={}
  for i,p in enumerate(ranked):
   if p.raw!=prev: rank=i; prev=p.raw
   points=0 if p.raw<=0 else max(100,round(1000*(1-rank/max(n,1))))
   p.total+=points; earned[p.id]=points
   if p.raw>0: result.append([p.name,p.raw,points])
  self.last_result=result[:8]; self.history.append({'round':self.round+1,'game':self.game,'results':result})
  winners=''
  if self.teams:
   rows=[]
   for k in self.teams:
    members=[p for p in ranked if p.team==k]
    score=round(sum(earned[p.id] for p in members)/len(members)) if members else 0
    self.team_points[k]+=score; rows.append([k,score,len(members)])
   self.team_round=sorted(rows,key=lambda r:(-r[1],self.teams.index(r[0]))); self.history[-1]['teams']=self.team_round
   top=self.team_round[0][1]; best=[TEAM_NAMES[r[0]] for r in self.team_round if r[1]==top]
   if top>0: winners=('Rundensieg: ' if len(best)==1 else 'Gleichstand: ')+' & '.join(best)+'. '
  self.emit('Runde beendet! '+winners+(result[0][0]+' liegt vorn.' if result else 'Keine Punkte in dieser Runde.'))
 def update_phase(self,t):
  if self._started_us is None or self.paused_at is not None or self.phase=='final': return
  elapsed_us=max(0,clock_us(t)-self._started_us); rounds=self.duration//5
  if elapsed_us>=rounds*ROUND_US:
   if self.phase!='final': self.finish(t,'Die Weihnachtsolympiade ist vorbei!')
   return
  idx,inside_us=divmod(elapsed_us,ROUND_US)
  if idx!=self.round:
   if self.phase=='contest' and self.game=='quiz': self.resolve_estimate(t)  # skipped results: still score it
   self.award(); self.round=idx; self.game=self.schedule[idx] if idx<len(self.schedule) else GAMES[idx%len(GAMES)]; self.phase='free'; self.projectiles=[]; self.stars=[]; self.last_result=[]
   self.seed_props(); self.seed_toys(); self.ornaments=[]; self.belt_items=[]; self.tree_count=0; self.tree_decorations=[]; self.quiz_index=-1; self.quiz_order=[]; self.weather=['twilight','night','day'][idx%3]; self.modifier='normal' if idx<6 else ['turbo','normal','lowgravity'][idx%3]
   self.clear_nordwiese(); self.snowmen=[]; self.trays=[]; self.orders=[]
   self.tree_stage=0; self.tree_helpers=set(); self.top_star=None; self.targets=[]; self.snow_king=None
   self.comets=[]; self.chests=[]; self.hurdles_down={}; self.run_record=None
   self.quiz_estimate=None; self.estimate_done=False; self.estimate_result=None; self.reset_forts(); self.bonus=None; self.bonus_gifts=[]
   for p in self.players.values(): p.chain=0; p.run_at=None; p.run_best=0.; p.hurdle_mark={}
   for p in self.players.values(): p.raw=0; p.ball=0.; p.item=''; p.work=0.; p.work_station=''; p.slide_x=p.slide_z=0.; p.checkpoint=0; p.answered=-1; p.answer=-1
  phase='free' if inside_us<FREE_US else 'contest' if inside_us<CONTEST_END_US else 'results'
  stretch=phase=='contest' and inside_us>=CONTEST_END_US-STRETCH_US
  if stretch and not self.stretch: self.emit('🔥 Schlussspurt! Die letzten 30 Sekunden zählen doppelt.')
  self.stretch=stretch
  if phase!=self.phase:
   self.phase=phase
   if phase=='contest':
    self.clear_chaos()
    for p in self.players.values():
     self.stand(p); p.item=''; p.work=0.; p.work_station=''
     if self.game!='snowballs': p.toy=''; p.ammo=0
    self.projectiles=[]
    if self.game=='tree': self.seed_ornaments(); self.tree_stage=0; self.tree_helpers=set(); self.top_star=None
    if self.game=='snowballs': self.targets=[]; self.snow_king=None; self.reset_forts(); self.fill_targets(t); self.reset_snowfight(t)
    self.schedule_bonus(t)
    if self.game=='gifts': self.seed_belts()
    if self.game in ('cookies','gifts'): self.orders=[]; self.fill_orders()
    online=sum(p.online for p in self.players.values())
    if self.game=='ice': self.stars=[self.new_star(i) for i in range(clamp(online//2,24,48))]; self.comets=[]; self.fill_comets(t)
    if self.game=='hunt': self.stars=[self.new_hunt(i) for i in range(clamp(online*2//3,32,64))]; self.chests=[]; self.fill_chests(t)
    if self.game=='race': self.stars=[[i,x,z] for i,(x,z) in enumerate(RACE)]
    if self.game=='quiz': self.pick_quiz()
    if self.game in ('sleigh','treetoss'): self.line_up()
    self.emit('Disziplin gestartet!' if self.game!='sleigh' else '🛷 Alle Schlitten in die Startaufstellung! 3 … 2 … 1 …')
   elif phase=='results':
    self.clear_chaos()
    # After clear_chaos() (it empties the sounds, the bell must stay) and before award(): the estimate counts for this round.
    if self.game=='quiz': self.resolve_estimate(t)
    self.award(); self.projectiles=[]; self.stars=[]; self.ornaments=[]; self.belt_items=[]; self.tosses=[]; self.trays=[]; self.targets=[]; self.snow_king=None
    self.comets=[]; self.chests=[]; self.hurdles_down={}; self.reset_forts(); self.reset_snowfight(t); self.end_bonus(t,quiet=True)
    if self.top_star and not self.top_star.get('placed'): self.top_star=None
    for p in self.players.values():
     p.work=0.; p.work_station=''
     if p.item=='topstar': p.item=''
  if phase=='contest' and self.game=='quiz' and self.quiz_order:
   self.quiz_index=min(QUIZ_SLOTS-1,(inside_us-FREE_US)*QUIZ_SLOTS//(CONTEST_END_US-FREE_US))
  self._round_end_us=self._started_us+idx*ROUND_US+(FREE_US if phase=='free' else CONTEST_END_US if phase=='contest' else ROUND_US)
 def pick_quiz(self):
  # Five unseen questions per quiz round; the pool only refills when exhausted.
  pool=[i for i in range(len(QUIZ)) if i not in self.quiz_seen]
  if len(pool)<5: self.quiz_seen=set(); pool=list(range(len(QUIZ)))
  self.quiz_order=random.sample(pool,5); self.quiz_seen.update(self.quiz_order)
  self.quiz_perm={q:random.sample(range(3),3) for q in self.quiz_order}
  # rc.16: one estimate per quiz round, no repeats within a match until the pool is used up.
  left=[i for i in range(len(ESTIMATES)) if i not in self.estimate_seen]
  if not left: self.estimate_seen=set(); left=list(range(len(ESTIMATES)))
  self.quiz_estimate=random.choice(left); self.estimate_seen.add(self.quiz_estimate); self.estimate_done=False; self.estimate_result=None
 def quiz_answers(self,q):
  perm=self.quiz_perm.get(q,(0,1,2)); return [QUIZ[q][1][j] for j in perm]
 def quiz_correct(self,q):
  return list(self.quiz_perm.get(q,(0,1,2))).index(QUIZ[q][2])
 def new_star(self,i):
  # On the rink, at least 0.8 m clear of the snow bollards (rc.15).
  cx,cz=ICERINK['center']
  for _ in range(60):
   a=random.uniform(0,math.tau); r=random.uniform(1,ICERINK['radius']-1.5); x,z=cx+math.cos(a)*r,cz+math.sin(a)*r
   if all((x-bx)**2+(z-bz)**2>(br+.8)**2 for bx,bz,br in ICERINK['bumpers']): break
  return [i,round(x,2),round(z,2)]
 def new_hunt(self,i):
  for _ in range(250):
   x,z=random.uniform(-65,65),random.uniform(-50,50)
   if not blocked(x,z,2) and not indoors(x,z): return [i,round(x,2),round(z,2)]
  return [i,12,16]
 def new_ornament(self,i,sector=None,previous=None):
  # Spread the initial field across eight sectors; no supply table or spawn at the tree.
  for _ in range(300):
   a=random.uniform(0,math.tau) if sector is None else (sector+random.random())*math.tau/8
   color=random.choices(('red','blue','gold'),(65,27,8))[0]  # rc.14: rarer colours lie farther out
   r=random.uniform(TREEFEST['ring'][color],TREEFEST['outer']); x,z=math.cos(a)*r,math.sin(a)*r
   if not (BOUNDS[0]+2<x<BOUNDS[1]-2 and BOUNDS[2]+2<z<BOUNDS[3]-2) or blocked(x,z,1.5) or indoors(x,z): continue
   if previous is not None and (x-previous[0])**2+(z-previous[1])**2<8**2: continue
   if any((x-q[1])**2+(z-q[2])**2<2.8**2 for q in self.ornaments if q[0]!=i): continue
   return [i,round(x,2),round(z,2),color]
  for _ in range(100):
   _,x,z=self.new_hunt(i)
   if x*x+z*z>=17**2 and (previous is None or (x-previous[0])**2+(z-previous[1])**2>=8**2): return [i,x,z,'red']
  return [i,0,-45 if previous is not None and previous[1]>0 else 40,'red']
 def seed_ornaments(self):
  self.ornaments=[]
  for i in range(min(120,max(40,len(self.players)*2))): self.ornaments.append(self.new_ornament(i,i%8))
 def seed_belts(self):
  self.belt_items=[]
  for lane,x,z,w,d in BELTS:
   for i in range(6): self.add_belt_item(lane,x-w/2+.5+i*(w-1)/6,z)
 def add_belt_item(self,lane,x,z):
  # rc.13: [id, lane, x, z, kind, broken]; a broken toy has to be repaired before packing.
  self.belt_seq+=1; self.belt_items.append([self.belt_seq,lane,x,z,random.choice(FACTORY['kinds']),int(random.random()<FACTORY['broken'])])
 def tick_belts(self,dt):
  for lane,x,z,w,d in BELTS:
   left,right=x-w/2+.45,x+w/2-.45
   items=[q for q in self.belt_items if q[1]==lane]
   for q in items: q[2]+=dt*2.15
   self.belt_items=[q for q in self.belt_items if q[1]!=lane or q[2]<=right]
   if not any(q[1]==lane and q[2]<left+2.25 for q in self.belt_items): self.add_belt_item(lane,left,z)
# --- rc.14 Lichterbaum & Schneeballkönig -----------------------------------------
 def tree_need(self):
  # Ornaments per light stage; stage k is lit at k·need. More people, more ornaments.
  return TREEFEST['stage']+TREEFEST['perPlayer']*sum(p.online for p in self.players.values())
 def deliver_ornament(self,p,t):
  color=p.item.split('-')[1]; self.gain(p,ORNAMENT_VALUES[color]); p.item=''; self.tree_count+=1; p.count('ornaments'); self.tree_helpers.add(p.id)
  if len(self.tree_decorations)<72: self.tree_decorations.append(color)
  while self.tree_stage<TREEFEST['stages'] and self.tree_count>=(self.tree_stage+1)*self.tree_need():
   # A light stage: everyone who brought at least one ornament this round gets the bonus.
   self.tree_stage+=1; helpers=[q for q in self.players.values() if q.id in self.tree_helpers]
   for q in helpers: self.gain(q,TREEFEST['stageBonus'])
   self.burst(0.,0.,t,self.sound('treestage',0.,0.,t,p.id))
   self.emit(f'✨ Lichterstufe {self.tree_stage} von {TREEFEST["stages"]}! {len(helpers)} Helfer bekommen je +{TREEFEST["stageBonus"]}.')
   if self.tree_stage==TREEFEST['stages']: self.spawn_top_star(t)
 def spawn_top_star(self,t):
  # Far out, free and reachable like an ornament; announced to everybody.
  for _ in range(300):
   a=random.uniform(0,math.tau); r=random.uniform(*TREEFEST['starRing']); x,z=math.cos(a)*r,math.sin(a)*r
   if BOUNDS[0]+2<x<BOUNDS[1]-2 and BOUNDS[2]+2<z<BOUNDS[3]-2 and not blocked(x,z,1.5) and not indoors(x,z): break
  else: x,z=0.,40.
  self.top_star={'x':round(x,2),'z':round(z,2),'carrier':None,'placed':None}
  self.sound('fanfare',x,z,t); self.emit('🌟 Der Spitzenstern ist aufgetaucht! Wer bringt ihn zur Baumspitze?')
 def take_top_star(self,p):
  star=self.top_star
  if not star or star['placed'] or star['carrier'] is not None: return False
  if (p.x-star['x'])**2+(p.z-star['z'])**2>TREEFEST['reach']**2 or not clear_line(p.x,p.z,star['x'],star['z']): return False
  star['carrier']=p.id; p.item='topstar'; self.emit(f'🌟 {p.name} trägt den Spitzenstern!'); return True
 def place_top_star(self,p,t):
  star=self.top_star; self.gain(p,TREEFEST['star']); p.item=''; p.count('topstars')
  star.update(carrier=None,placed=p.name,x=0.,z=0.); self.burst(0.,0.,t,self.sound('fanfare',0.,0.,t,p.id))
  self.emit(f'🌟 {p.name} setzt den Spitzenstern auf die Baumspitze! +{TREEFEST["star"]}')
 def star_tick(self):
  # The star follows its carrier; dropped (R), knocked over or gone, it lies where they were.
  star=self.top_star
  if not star or star['placed'] or star['carrier'] is None: return
  q=self.players.get(star['carrier'])
  if q is not None and q.online and q.item=='topstar': star['x'],star['z']=round(q.x,2),round(q.z,2); return
  star['carrier']=None
  if q is not None and q.item=='topstar': q.item=''
 def tree_data(self):
  star=self.top_star or {}
  return {'stage':self.tree_stage,'stages':TREEFEST['stages'],'count':self.tree_count,'need':self.tree_need(),'helpers':len(self.tree_helpers),
   'star':[star['x'],star['z']] if star and not star['placed'] and star['carrier'] is None else None,'carrier':star.get('carrier'),'placed':star.get('placed')}
 def target_count(self):
  return clamp(SNOWFIGHT['targets']+sum(p.online for p in self.players.values())//SNOWFIGHT['perPlayers'],1,SNOWFIGHT['maxTargets'])
 def new_target(self,t,delay=0.):
  # [id, x, z, kind, visible from]: a wooden elf (rarely golden) around the plaza, facing the tree.
  self.target_seq+=1; lo,hi=SNOWFIGHT['ring']
  for _ in range(200):
   a=random.uniform(0,math.tau); r=random.uniform(lo,hi); x,z=math.cos(a)*r,math.sin(a)*r
   if blocked(x,z,1.) or indoors(x,z): continue
   if any((x-q[1])**2+(z-q[2])**2<SNOWFIGHT['gap']**2 for q in self.targets): continue
   if any((x-bx)**2+(z-bz)**2<(SNOWFORTS['radius']+1.2)**2 for bx,bz,_,_ in FORT_BLOCKS): continue  # rc.16
   if (x-CASTLE['pos'][0])**2+(z-CASTLE['pos'][1])**2<(CASTLE['radius']+1.)**2: continue  # rc.18: not in the castle ring
   break
  return [self.target_seq,round(x,2),round(z,2),'gold' if random.random()<SNOWFIGHT['gold'] else 'elf',t+delay]
 def fill_targets(self,t):
  # rc.18: new targets start part-way through their life, so they never all fold away at once.
  while len(self.targets)<self.target_count():
   q=self.new_target(t); q[4]=round(q[4]-random.uniform(0,SNOWFIGHT['life']*.7),3); self.targets.append(q)
 def targets_tick(self,t):
  # rc.18: at most half of the targets are away at once (one may always go). Tick jitter shifts
  # each target's rhythm a little every round, so the staggered start alone would drift back
  # together: when one more folds away, the waiting one that is due next pops up right now.
  limit=max(1,len(self.targets)//2)
  for i,q in enumerate(self.targets):
   if t<q[4]+SNOWFIGHT['life']: continue
   new=self.targets[i]=self.new_target(t,.4)  # stood long enough: pops up elsewhere
   away=[o for o in self.targets if t<o[4] and o is not new]
   if len(away)>=limit: min(away,key=lambda o:o[4])[4]=t
  self.fill_targets(t)
 def target_hit(self,tg,s,t):
  self.targets[self.targets.index(tg)]=self.new_target(t,SNOWFIGHT['respawn'])
  self.burst(tg[1],tg[2],t,self.sound('targethit',tg[1],tg[2],t,s[1]))
  shooter=self.players.get(s[1])
  if shooter: self.gain(shooter,SNOWFIGHT['points'][tg[3]]); shooter.count('targets')
 # rc.18 Schneeballschlacht 2.0 -------------------------------------------------
 def reset_snowfight(self,t):
  self.powerups=[]; self.next_powerup=t+2.; self.castle_team=''; self.castle_since=t; self.castle_next=t+CASTLE['every']
  for p in self.players.values(): p.power=''; p.power_left=0
 def new_powerup(self,t):
  lo,hi=SNOWFIGHT['ring']; cx,cz=CASTLE['pos']
  for _ in range(120):
   a=random.uniform(0,math.tau); r=random.uniform(lo,hi); x,z=math.cos(a)*r,math.sin(a)*r
   if blocked(x,z,.9) or indoors(x,z) or any((x-q[1])**2+(z-q[2])**2<9 for q in self.powerups): continue
   if any((x-bx)**2+(z-bz)**2<(SNOWFORTS['radius']+1.)**2 for bx,bz,_,_ in FORT_BLOCKS): continue
   if (x-cx)**2+(z-cz)**2<(CASTLE['radius']+1.)**2: continue
   self.powerup_seq+=1; return [self.powerup_seq,round(x,2),round(z,2),random.choice(POWERUPS['kinds']),t]
  return None
 def powerups_tick(self,t):
  # Power-ups lie on the snow for `life` seconds; one appears every `every` seconds up to `max`.
  self.powerups=[q for q in self.powerups if t<q[4]+POWERUPS['life']]
  if len(self.powerups)<POWERUPS['max'] and t>=self.next_powerup:
   self.next_powerup=t+POWERUPS['every']; q=self.new_powerup(t)
   if q: self.powerups.append(q)
  reach=POWERUPS['reach']**2
  for p in self.players.values():
   if p.power and t>=p.power_until: p.power=''; p.power_left=0
   if not p.online or t<p.knock_until or p.y>1.2: continue
   q=next((q for q in self.powerups if (p.x-q[1])**2+(p.z-q[2])**2<=reach),None)
   if q is None: continue
   self.powerups.remove(q); p.power=q[3]; p.power_left=POWERUPS['charges'][q[3]]; p.power_until=t+POWERUPS['hold']; p.count('powerups')
   self.sound('powerup',q[1],q[2],t,p.id)
 def use_power(self,p,kind,t):
  # One charge of the power-up `kind`, only in the snowball fight; False when there is none.
  if p.power!=kind or p.power_left<=0 or t>=p.power_until or not (self.phase=='contest' and self.game=='snowballs'): return False
  p.power_left-=1
  if p.power_left<=0: p.power=''
  return True
 def castle_tick(self,t):
  # König der Burg (teams only): every second the team with the most elves in the ring holds the
  # castle and each of them scores; a tie or an empty ring leaves it without a holder.
  if not self.teams or t<self.castle_next: return
  self.castle_next=t+CASTLE['every']; cx,cz=CASTLE['pos']; r2=CASTLE['radius']**2
  inside={}
  for p in self.players.values():
   if p.online and p.team in self.teams and t>=p.knock_until and p.y<1.5 and (p.x-cx)**2+(p.z-cz)**2<=r2: inside.setdefault(p.team,[]).append(p)
  best=max((len(v) for v in inside.values()),default=0)
  leaders=[k for k,v in inside.items() if len(v)==best]
  holder=leaders[0] if best and len(leaders)==1 else ''
  if holder!=self.castle_team:
   self.castle_team=holder; self.castle_since=t
   if holder: self.emit(f'🏰 {TEAM_NAMES[holder]} erobern die Burg!'); self.sound('castle',cx,cz,t)
  for p in inside.get(holder,[]): self.gain(p,CASTLE['points']); p.count('castle')
 def compact_rows(self,rows,t):
  # rc.18 smaller snapshots: the rarely changing fields of a player row are sent as 0 when every
  # client already has them (the browser keeps the last values). One payload goes to everyone, so
  # a join or resume asks for a full roster; a full one also goes out every ROSTER_EVERY seconds.
  full=self.roster_full or t>=self.roster_next
  if full: self.roster_full=False; self.roster_next=t+ROSTER_EVERY
  sent=self.roster_sent; self.roster_sent={}; out=[]
  for q in rows:
   key=tuple(q[i] for i in ROSTER_FIELDS); self.roster_sent[q[0]]=key
   if full or sent.get(q[0])!=key: out.append(q); continue
   q=list(q)
   for i in ROSTER_FIELDS: q[i]=0
   out.append(q)
  return out
 # rc.18 Bonus-Ereignisse ------------------------------------------------------
 def schedule_bonus(self,t):
  # At most one event per discipline, starting in its middle and ending before the final stretch.
  self.bonus=None; self.bonus_gifts=[]
  kinds=[k for k in BONUS_KINDS if self.game in BONUS[k]['games']]
  if not kinds or random.random()>=BONUS['chance']: return
  kind=random.choice(kinds); lo,hi=BONUS['window']; span=(CONTEST_END_US-STRETCH_US-FREE_US)/CLOCK_SCALE
  self.start_bonus(kind,t+random.uniform(lo,hi)*span)
 def start_bonus(self,kind,at):
  self.bonus={'kind':kind,'at':at,'until':at+self.bonus_seconds(kind),'started':False,'wind':random.uniform(0,math.tau)}; self.bonus_gifts=[]
 def bonus_seconds(self,kind):
  if kind=='santa': return BONUS['santa']['drop'][1]+BONUS['santa']['fall']+max(8.,BONUS['santa']['life']*BONUS_SCALE)
  return max(5.,BONUS[kind]['seconds']*BONUS_SCALE)
 def bonus_on(self,kind):
  b=self.bonus; return bool(b and b['started'] and b['kind']==kind and self.phase=='contest')
 def wind(self):
  # The storm's push on snowballs (m/s²), or None.
  if not self.bonus_on('storm'): return None
  w=self.bonus['wind']; return (math.sin(w)*BONUS['storm']['wind'],math.cos(w)*BONUS['storm']['wind'])
 def end_bonus(self,t,quiet=False):
  b=self.bonus; self.bonus=None; self.bonus_gifts=[]
  if quiet or not b or not b['started']: return
  if b['kind']=='golden': self.emit('Die Goldene Minute ist vorbei – ab jetzt zählt wieder alles einfach.')
  elif b['kind']=='storm': self.emit('Der Schneesturm legt sich.')
 def santa_gifts(self,t):
  # Gifts leave the sleigh along its path over the plaza and land a little to the side of it.
  S=BONUS['santa']; F=BONUS['flight']; online=sum(p.online for p in self.players.values())
  n=clamp(S['gifts'][0]+online//S['perPlayers'],S['gifts'][0],S['gifts'][1]); gifts=[]
  for i in range(n):
   age=S['drop'][0]+(S['drop'][1]-S['drop'][0])*(i+.5)/n+random.uniform(-.1,.1); k=age-F['drop']
   fx,fz=F['dir'][0]*F['speed']*k,F['z']+F['dir'][1]*F['speed']*k
   for tries in range(12):
    side=random.uniform(-S['scatter'],S['scatter'])*(1-tries/12); x,z=fx-F['dir'][1]*side,fz+F['dir'][0]*side
    if BOUNDS[0]+2<x<BOUNDS[1]-2 and BOUNDS[2]+2<z<BOUNDS[3]-2 and not blocked(x,z,.7) and not indoors(x,z) and all((x-g[1])**2+(z-g[2])**2>4. for g in gifts): break
   else: continue
   self.bonus_seq+=1; gifts.append([self.bonus_seq,round(x,2),round(z,2),'gold' if random.random()<S['gold'] else 'gift',t+age,t+age+S['fall']])
  return gifts
 def bonus_tick(self,t):
  b=self.bonus
  if not b or t<b['at']: return
  if not b['started']:
   b['started']=True
   if b['kind']=='golden': self.emit(f'✨ Goldene Minute! {round(b["until"]-b["at"])} Sekunden lang zählen alle Punkte doppelt.'); self.sound('golden',0,8,t)
   elif b['kind']=='storm': self.emit('🌨️ Schneesturm! Der Wind treibt die Schneebälle ab.'); self.sound('storm',0,8,t)
   else:
    self.santa_flight=t; self.santa_for=None; self.bonus_gifts=self.santa_gifts(t); self.sound('jingle',0,40,t)
    self.emit('🎅 Bescherung! Der Weihnachtsmann wirft Geschenke über dem Dorfplatz ab – schnapp sie dir!')
  if t>=b['until']: self.end_bonus(t); return
  if b['kind']!='santa' or not self.bonus_gifts: return
  S=BONUS['santa']; reach=S['reach']**2
  for p in self.players.values():
   if not p.online or t<p.knock_until or p.y>1.2 or p.seat: continue
   g=next((g for g in self.bonus_gifts if t>=g[5] and (p.x-g[1])**2+(p.z-g[2])**2<=reach),None)
   if g is None: continue
   self.bonus_gifts.remove(g); self.gain(p,S['points'][g[3]]); p.count('santa')
   self.burst(g[1],g[2],t,self.sound('present',g[1],g[2],t,p.id))
 def bonus_data(self,t):
  b=self.bonus
  if not b or not b['started'] or self.phase!='contest': return None
  return [b['kind'],round(max(0.,b['until']-t),1),round(b['wind'],2)]
 def update_king(self,t):
  # The crown goes to the online player with the most discipline points (at least `king`);
  # on a tie the current king keeps it.
  king=self.players.get(self.snow_king)
  if king is not None and not king.online: king=None; self.snow_king=None
  best=max((q for q in self.players.values() if q.online),key=lambda q:q.raw,default=None)
  if best is None or best.raw<SNOWFIGHT['king'] or best is king or (king is not None and best.raw<=king.raw): return
  self.snow_king=best.id; self.sound('crown',best.x,best.z,t,best.id)
  self.emit(f'👑 {best.name} ist Schneeballkönig! Ein Treffer auf die Krone bringt +{SNOWFIGHT["kingBonus"]}.')
# --- rc.15 Eisbahn & Schatzkarte ------------------------------------------------
 def ice_points(self,p,t,base):
  # Every catch within `chain` seconds of the last one extends the chain (deadline, not elapsed).
  p.chain=min(ICERINK['chainMax'],p.chain+1) if p.chain and t<p.chain_at+ICERINK['chain'] else 1
  p.chain_at=t; return chain_points(base,p.chain)
 def bollards(self,p,t):
  # Snow bollards on the rink: sliding elves bounce off; a hard bump makes a sound.
  x,z,sx,sz,hit=bumper_bounce(p.x,p.z,p.slide_x,p.slide_z)
  if (x,z)==(p.x,p.z) or blocked(x,z,y=p.y): return
  p.x,p.z,p.slide_x,p.slide_z=x,z,sx,sz
  if hit>3 and not t<p.last_bump+.25: p.last_bump=t; self.sound('bump',x,z,t,p.id)
 def comet_count(self):
  return clamp(ICERINK['comets']+sum(p.online for p in self.players.values())//ICERINK['perComet'],1,ICERINK['maxComets'])
 def new_comet(self,t,delay=0.):
  # [id, x, z, vx, vz, visible from]: enters near the rink edge and glides across the ice.
  self.comet_seq+=1; cx,cz=ICERINK['center']; a=random.uniform(0,math.tau); r=ICERINK['radius']-2
  h=a+math.pi+random.uniform(-.6,.6); v=ICERINK['cometSpeed']
  return [self.comet_seq,round(cx+math.cos(a)*r,2),round(cz+math.sin(a)*r,2),round(math.cos(h)*v,3),round(math.sin(h)*v,3),t+delay]
 def fill_comets(self,t):
  while len(self.comets)<self.comet_count(): self.comets.append(self.new_comet(t))
 def comets_tick(self,t,dt):
  for c in self.comets:
   if not t<c[5]: c[1],c[2],c[3],c[4]=comet_step(c[1],c[2],c[3],c[4],dt)
  self.fill_comets(t)
 def catch_comet(self,p,t):
  reach=ICERINK['cometReach']**2
  c=min((c for c in self.comets if not t<c[5] and (p.x-c[1])**2+(p.z-c[2])**2<=reach),key=lambda c:(p.x-c[1])**2+(p.z-c[2])**2,default=None)
  if c is None: return False
  self.gain(p,self.ice_points(p,t,ICERINK['cometPoints'])); p.count('comets')
  self.burst(c[1],c[2],t,self.sound('comet',c[1],c[2],t,p.id))
  self.comets[self.comets.index(c)]=self.new_comet(t,ICERINK['cometRespawn'])
  return True
 def chest_count(self):
  return clamp(TREASURE['chests']+sum(p.online for p in self.players.values())//TREASURE['perChest'],1,TREASURE['maxChests'])
 def new_chest(self,t,previous=None,delay=0.):
  # [id, x, z, zone x, zone z, hidden from, spot]: near a landmark no other chest uses. The
  # search circle is centred a little off the chest, so even the smallest one still holds it.
  spots=range(len(TREASURE['spots'])); used={c[6] for c in self.chests}
  spot=random.choice([i for i in spots if i not in used and i!=previous] or [i for i in spots if i!=previous])
  sx,sz,_=TREASURE['spots'][spot]; x,z=sx,sz
  for _ in range(100):
   a=random.uniform(0,math.tau); r=random.uniform(0,TREASURE['spread']); cx,cz=sx+math.cos(a)*r,sz+math.sin(a)*r
   if BOUNDS[0]+2<cx<BOUNDS[1]-2 and BOUNDS[2]+2<cz<BOUNDS[3]-2 and not blocked(cx,cz,1.) and not indoors(cx,cz): x,z=cx,cz; break
  a=random.uniform(0,math.tau); r=random.uniform(0,TREASURE['zone'][1]*.6); self.chest_seq+=1
  return [self.chest_seq,round(x,2),round(z,2),round(x+math.cos(a)*r,2),round(z+math.sin(a)*r,2),t+delay,spot]
 def fill_chests(self,t):
  while len(self.chests)<self.chest_count(): self.chests.append(self.new_chest(t))
 def open_chest(self,p,t):
  reach=TREASURE['reach']**2
  c=next((c for c in self.chests if not t<c[5] and (p.x-c[1])**2+(p.z-c[2])**2<=reach and clear_line(p.x,p.z,c[1],c[2])),None)
  if c is None: return False
  self.gain(p,TREASURE['points']); p.count('chests')
  self.burst(c[1],c[2],t,self.sound('chest',c[1],c[2],t,p.id))
  self.emit(f'🗝️ {p.name} hat einen Schatz gefunden: {TREASURE["spots"][c[6]][2]} · +{TREASURE["points"]}')
  self.chests[self.chests.index(c)]=self.new_chest(t,c[6],2.)
  return True
# --- rc.16 Quizshow & Schneeburg -------------------------------------------------
 def quiz_age_us(self,t):
  # Microseconds since the current quiz question appeared (None without a running clock).
  if self._started_us is None or self.quiz_index<0: return None
  inside=max(0,clock_us(t)-self._started_us)%ROUND_US; span=CONTEST_END_US-FREE_US
  return inside-FREE_US-(-(-self.quiz_index*span//QUIZ_SLOTS))
 def quiz_bonus(self,t):
  age=self.quiz_age_us(t)
  return 0 if age is None else speed_bonus(age,(CONTEST_END_US-FREE_US)//QUIZ_SLOTS)
 def lock_estimate(self,p,t):
  if self.quiz_estimate is None or p.answered==ESTIMATE_INDEX or not on_line(p.x,p.z): return False
  _,_,lo,hi,step,_=ESTIMATES[self.quiz_estimate]
  p.answered=ESTIMATE_INDEX; p.answer=estimate_value(p.x,lo,hi,step); self.sound('lockin',p.x,p.z,t,p.id)
  return True
 def resolve_estimate(self,t):
  # After the last question: every fixed guess scores by its error; the closest are announced.
  if self.estimate_done or self.quiz_estimate is None: return
  self.estimate_done=True; _,answer,lo,hi,_,unit=ESTIMATES[self.quiz_estimate]; rows=[]
  for p in self.players.values():
   if p.answered!=ESTIMATE_INDEX: continue
   pts,bull=estimate_points(p.answer,answer,lo,hi)
   if pts: self.gain(p,pts,QUIZSHOW['estimate']['double'])
   if bull: p.count('bullseyes')
   rows.append((abs(p.answer-answer),p.name,p.answer))
  rows.sort(key=lambda r:(r[0],r[1])); unit=' '+unit if unit else ''
  self.estimate_result={'answer':answer,'best':[[n,g] for _,n,g in rows[:3]]}
  self.emit(f'📏 Schätzfrage: {german_number(answer)}{unit}'+(f' · am nächsten: {rows[0][1]} ({german_number(rows[0][2])}{unit})' if rows else ''))
  (x0,z0),(x1,_)=QUIZSHOW['line']['from'],QUIZSHOW['line']['to']; self.sound('bell',estimate_x(answer,lo,hi),z0,t)
 def reset_forts(self):
  self.fort_hp=[SNOWFORTS['hp']]*len(FORT_BLOCKS); self.fort_down={}
 def fort_collide(self,p):
  x,z=fort_push(p.x,p.z,self.fort_hp,p.y)
  if (x,z)!=(p.x,p.z) and not blocked(x,z,y=p.y): p.x,p.z=x,z
 def forts_tick(self,t):
  for i,d in list(self.fort_down.items()):
   if not t<d+SNOWFORTS['rebuild']:
    del self.fort_down[i]; self.fort_hp[i]=SNOWFORTS['hp']; bx,bz,_,_=FORT_BLOCKS[i]; self.sound('snowstack',bx,bz,t)
 def block_hit(self,s):
  lim=(SNOWFORTS['radius']+.1)**2
  for i,(bx,bz,_,_) in enumerate(FORT_BLOCKS):
   hp=self.fort_hp[i]
   if hp>0 and s[4]<block_height(hp) and (s[2]-bx)**2+(s[3]-bz)**2<lim: return i
  return None
 def damage_block(self,i,s,t):
  bx,bz,_,_=FORT_BLOCKS[i]; self.fort_hp[i]=max(0,self.fort_hp[i]-(2 if s[8]=='giant' else 1))  # rc.18: a giant ball hits twice as hard
  if self.fort_hp[i]>0: self.sound('snowhit',s[2],s[3],t,s[1]); return
  self.fort_down[i]=t; self.sound('crumble',bx,bz,t,s[1])
 def rebuild_block(self,p,t):
  # E next to a damaged or collapsed block: back to full height; a collapsed one scores.
  reach=SNOWFORTS['reach']**2; full=SNOWFORTS['hp']
  near_blocks=[(i,(p.x-bx)**2+(p.z-bz)**2) for i,(bx,bz,_,_) in enumerate(FORT_BLOCKS) if self.fort_hp[i]<full]
  i=min((q for q in near_blocks if q[1]<=reach),key=lambda q:q[1],default=(None,0))[0]
  if i is None: return False
  bx,bz,_,_=FORT_BLOCKS[i]
  if not clear_line(p.x,p.z,bx,bz): return False
  if self.fort_hp[i]==0: self.gain(p,SNOWFORTS['build']); p.count('forts')
  self.fort_hp[i]=full; self.fort_down.pop(i,None); self.sound('snowstack',bx,bz,t,p.id)
  return True
# --- rc.13 Backstube & Werkstatt -------------------------------------------------
 def fill_orders(self):
  # Open bakery orders / wish list: more with more players, never two equal ones open.
  cfg=BAKERY if self.game=='cookies' else FACTORY
  online=sum(p.online for p in self.players.values())
  target=clamp(cfg['orders' if cfg is BAKERY else 'wishes']+online//cfg['perPlayers'],1,cfg['maxOrders' if cfg is BAKERY else 'maxWishes'])
  if cfg is BAKERY: pool=[[d,sh,top] for d in BAKERY['doughs'] for sh in BAKERY['shapes'] for top in ('',)+TOPPINGS]
  else: pool=[[k,c] for k in FACTORY['kinds'] for c in CARGO_COLORS]
  while len(self.orders)<target:
   free=[o for o in pool if o not in [q[1:] for q in self.orders]]
   if not free: break
   self.order_seq+=1; self.orders.append([self.order_seq,*random.choice(free)])
 def tray_quality(self,tray,t):
  # Deadlines from the moment the tray went in: raw, light, golden brown, burnt.
  at=tray[5]
  if t<at+BAKERY['pale']: return ''
  if t<at+BAKERY['golden']: return 'pale'
  if t<at+BAKERY['burnt']: return 'golden'
  return 'burnt'
 def bakery_interact(self,p,t):
  if p.work: return False
  parts=p.item.split('-') if p.item else []
  oven=next((k for k in OVENS if near(p,k)),None)
  if not parts:
   if oven:
    tray=min((q for q in self.trays if q[1]==p.id and q[2]==oven),key=lambda q:q[5],default=None)
    if tray is not None:
     quality=self.tray_quality(tray,t)
     if not quality: return False  # still raw: leave it in
     self.trays.remove(tray); p.item='-'.join(('cookie',tray[3],tray[4],quality)); self.sound('clank',*STATIONS[oven][:2],t,p.id); return True
   station=next((k for k in DOUGHS if near(p,k)),None)
   if station: p.item='dough-'+DOUGHS[station]; return True
   return False
  if parts[0]=='dough' and len(parts)==2:
   station=next((k for k in CUTTERS if near(p,k)),None)
   if station: p.work=BAKERY['cut']; p.work_station=station; return True
   return False
  if parts[0]=='dough' and len(parts)==3:
   if oven and sum(q[1]==p.id for q in self.trays)<BAKERY['trays']:
    self.tray_seq+=1; self.trays.append([self.tray_seq,p.id,oven,parts[1],parts[2],t]); p.item=''; self.sound('clank',*STATIONS[oven][:2],t,p.id); return True
   return False
  if parts[0]=='cookie' and len(parts) in (4,5):
   if any(near(p,k) for k in COUNTERS): self.deliver_cookie(p,parts,t); return True
   station=next((k for k in TOPPINGS if near(p,k)),None)
   if station and len(parts)==4 and parts[3]!='burnt': p.work=BAKERY['decorate']; p.work_station=station; return True
  return False
 def deliver_cookie(self,p,parts,t):
  _,dough,shape,quality,*rest=parts; topping=rest[0] if rest else ''
  points=BAKERY['points'][quality]+(BAKERY['decorated'] if topping else 0)
  order=next((o for o in self.orders if o[1:]==[dough,shape,topping]),None) if quality!='burnt' else None
  if order:
   points+=BAKERY['order'] if quality=='golden' else BAKERY['orderPale']
   self.orders.remove(order); p.count('orders'); self.emit(f'🧾 {p.name} liefert die Bestellung: {order_name(order[1:])}')
   self.sound('order',p.x,p.z,t,p.id); self.fill_orders()
  self.gain(p,points); p.item=''; p.count('cookies')
 def factory_interact(self,p,t):
  if not factory_inside(p) or p.work: return False
  if p.item.startswith('gift-'):
   if near(p,'delivery_'+p.item.split('-')[1]): self.deliver_gift(p,t); return True
   return False
  if p.item.startswith('toy-'):
   broken=p.item.endswith('-broken')
   for station in (REPAIRS if broken else PAPERS):
    if near(p,station): p.work=FACTORY['repair' if broken else 'wrap']; p.work_station=station; return True
   return False
  if p.item: return False
  # The conveyor itself is intentionally solid. Pickup reaches over its edge,
  # but is only possible from inside the building, next to an actual toy.
  q=min((q for q in self.belt_items if (p.x-q[2])**2+(p.z-q[3])**2<=2.35**2),key=lambda q:(p.x-q[2])**2+(p.z-q[3])**2,default=None)
  if q is None: return False
  p.item='toy-'+q[4]+('-broken' if q[5] else ''); self.belt_items.remove(q); return True
 def deliver_gift(self,p,t):
  _,color,kind=p.item.split('-')
  points=FACTORY['points']; wish=next((o for o in self.orders if o[1:]==[kind,color]),None)
  if wish:
   points+=FACTORY['wish']; self.orders.remove(wish); p.count('wishes'); self.emit(f'📜 {p.name} erfüllt einen Wunsch: {order_name(wish[1:])}')
   self.sound('order',p.x,p.z,t,p.id); self.fill_orders()
  self.gain(p,points); p.item=''; p.count('gifts')
 def work_done(self,p,station,t):
  # A timed job finished at `station`: cut, decorate, repair or pack.
  if self.game=='cookies':
   if station in CUTTERS and p.item.startswith('dough-') and p.item.count('-')==1: p.item+='-'+CUTTERS[station]
   elif station in TOPPINGS and p.item.startswith('cookie-') and p.item.count('-')==3 and not p.item.endswith('-burnt'): p.item+='-'+station
  elif self.game=='gifts' and p.item.startswith('toy-'):
   if station in REPAIRS and p.item.endswith('-broken'): p.item=p.item[:-len('-broken')]; self.gain(p,FACTORY['fixed']); p.count('repairs'); self.sound('repair',p.x,p.z,t,p.id)
   elif station in PAPERS and not p.item.endswith('-broken'): p.item='gift-'+PAPERS[station]+'-'+p.item[len('toy-'):]
 def advance_work(self,p,dt):
  if p.work<=0 or self.paused_at is not None: return
  if self.phase!='contest' or not near(p,p.work_station): p.work=0.; p.work_station=''; return
  p.work=max(0,p.work-dt)
  if p.work<=1e-7:
   station=p.work_station; p.work=0.; p.work_station=''
   self.work_done(p,station,now())
 def action(self,p,kind):
  t=now()
  if self.phase in ('results','final') or self.paused_at is not None or t<p.knock_until: return
  if kind=='charge': self.toss_charge(p,t); return
  if kind=='toss': self.toss_release(p,t); return
  if kind=='punch': self.punch(p,t); return
  if kind=='horn': self.horn(p,t); return
  if kind=='surprise': self.surprise(p,t); return
  if kind=='sit': self.sit(p,t); return
  if kind=='pickup': self.pickup_toy(p,t); return
  if kind=='discardToy': p.toy=''; p.ammo=0; return
  if p.seat:
   if kind=='jump': self.stand(p)
   return
  if kind=='drop':
   p.work=0.; p.work_station=''
   if t>=p.last_action+.33:
    if p.item=='gift' and self.phase in ('lobby','free'):
     if not any(clear_line(p.x,p.z,x,z) and self.add_prop(x,z) for x,z in [(p.x+.7*math.sin(p.a),p.z+.7*math.cos(p.a)),(p.x,p.z),(p.x-.7*math.sin(p.a),p.z-.7*math.cos(p.a))]): return
    p.item=''; p.ball=0.; p.last_action=t
   return
  if kind=='jump':
   if self.sleighing(p): return
   if p.ride: self.hop_off(p,t); return
   if p.y<=ground_height(p.x,p.z,p.y)+.01: p.vy=(5.5 if self.modifier!='lowgravity' else 6.8)*(GINGERBREAD_JUMP if self.buffed(p,'gingerbread',t) else 1); p.emote=''
   return
  if kind=='push':
   if t<p.last_push+1.1: return
   p.emote=''; p.last_push=t; dx,dz=math.sin(p.a),math.cos(p.a)
   for q in self.players.values():
    if q is p or not q.online or self.sleighing(q): continue
    x,z=q.x-p.x,q.z-p.z
    if x*x+z*z<3.2**2 and x*dx+z*dz>0 and clear_line(p.x,p.z,q.x,q.z): q.kx=clamp(q.kx+dx*7,-18,18); q.kz=clamp(q.kz+dz*7,-18,18)
   return
  if kind=='throw':
   toy=p.toy if p.ammo>0 and self.toy_allowed() and p.toy in TOYS else ''
   _,cooldown,count,kindshot,speed=TOYS[toy] if toy else (0,.48,1,'snowball',21.)
   if t<p.last_shot+cooldown or len(self.projectiles)+count>400: return
   # rc.18 Schneeballschlacht 2.0: a giant ball or a fan of three instead of the plain snowball.
   power='' if toy or p.item else 'giant' if self.use_power(p,'giant',t) else 'triple' if self.use_power(p,'triple',t) else ''
   if power=='giant': count,speed=1,POWERUPS['giantSpeed']
   elif power=='triple': count=3
   p.emote=''; p.last_shot=t; dx,dz=math.sin(p.a),math.cos(p.a)
   if not clear_line(p.x,p.z,p.x+dx*.9,p.z+dz*.9): return
   item=kindshot if toy else p.item if p.item and (self.phase!='contest' or self.game=='snowballs') else 'giant' if power=='giant' else 'snowball'
   if toy:
    p.ammo-=1
    if not p.ammo: p.toy=''
   elif item==p.item: p.item=''
   before=self.shots
   for i in range(count):
    a=p.a+(i-(count-1)/2)*.14; dx,dz=math.sin(a),math.cos(a)
    if not clear_line(p.x,p.z,p.x+dx*.9,p.z+dz*.9): continue
    self.shots+=1; self.projectiles.append([self.shots,p.id,p.x+dx*.9,p.z+dz*.9,p.y+1.15,dx*speed,dz*speed,2.1,item,0])
   if self.shots>before: self.sound(toy or ('giftthrow' if item=='gift' else 'giantthrow' if item=='giant' else 'triple' if power=='triple' else 'throw'),p.x,p.z,t,p.id)
   return
  if kind!='interact' or t<p.last_action+.33: return
  p.last_action=t
  if self.phase!='contest':
   if self.toggle_ride(p,t) or self.fire_cannon(p,t) or self.toggle_sled(p,t): return
   if not p.item:
    closest=min(self.props,key=lambda q:(q[1]-p.x)**2+(q[2]-p.z)**2,default=None)
    if closest and (closest[1]-p.x)**2+(closest[2]-p.z)**2<2.2**2 and clear_line(p.x,p.z,closest[1],closest[2]): self.props.remove(closest); p.item='gift'; return
    if near(p,'chaos'): p.item='gift'; return
   if self.santa_gift(p,t) or self.ring_bell(p,t): return
   self.stall_treat(p,t)
   return
  g=self.game
  if g=='tree':
   if p.item=='topstar' and near(p,'tree'): self.place_top_star(p,t)
   elif p.item.startswith('ornament-') and near(p,'tree'): self.deliver_ornament(p,t)
   elif not p.item and self.take_top_star(p): pass
   elif not p.item:
    q=min((q for q in self.ornaments if (p.x-q[1])**2+(p.z-q[2])**2<=2.2**2 and clear_line(p.x,p.z,q[1],q[2])),key=lambda q:(p.x-q[1])**2+(p.z-q[2])**2,default=None)
    if q is not None: p.item='ornament-'+q[3]; self.ornaments[self.ornaments.index(q)]=self.new_ornament(q[0],previous=q[1:3])
  elif g=='cookies': self.bakery_interact(p,t)
  elif g=='gifts': self.factory_interact(p,t)
  elif g=='snowman': self.snowman_interact(p,t)
  elif g=='race': self.race_checkpoint(p,t)
  elif g=='treetoss':
   if not p.item and any(near(p,k) for k in WORLD['stations'] if k.startswith('firpile')): p.item='fir'
  elif g=='quiz' and 0<=self.quiz_index<len(self.quiz_order):
   if p.answered==self.quiz_index: return
   for i,station in enumerate(QUIZ_STATIONS):
    if near(p,station):
     p.answered=self.quiz_index; p.answer=i
     if i==self.quiz_correct(self.quiz_order[self.quiz_index]):
      bonus=self.quiz_bonus(t); self.gain(p,QUIZSHOW['points']+bonus); p.count('quiz')
      if bonus: p.count('speedy',bonus)
     break
  elif g=='quiz' and self.quiz_index==ESTIMATE_INDEX: self.lock_estimate(p,t)
  elif g=='snowballs': self.rebuild_block(p,t)
  elif g=='ice' and self.catch_comet(p,t): pass
  elif g=='hunt' and self.open_chest(p,t): pass
  elif g in ('ice','hunt'):
   for i,s in enumerate(self.stars):
    if (p.x-s[1])**2+(p.z-s[2])**2<2.2**2 and clear_line(p.x,p.z,s[1],s[2]):
     self.gain(p,self.ice_points(p,t,ICERINK['star']) if g=='ice' else TREASURE['star']); p.count('stars'); self.stars[i]=self.new_star(s[0]) if g=='ice' else self.new_hunt(s[0]); break
 def gain(self,p,points,double=None):
  # `double` overrides the final stretch, e.g. for the estimate that is scored after the whistle.
  p.raw+=points*(2 if ((self.stretch or self.bonus_on('golden')) if double is None else double) else 1)
 def buffed(self,p,kind,t): return p.buff==kind and t<p.buff_until and self.chaos_allowed()
 def ring_bell(self,p,t):
  if not self.chaos_allowed(): return False
  for i,(x,z,y) in enumerate(BELLS):
   if (p.x-x)**2+(p.z-z)**2<=BELL_REACH**2 and p.y+1.2>=y-.8 and clear_line(p.x,p.z,x,z,ignore_end=True):
    new=not p.bells>>i&1; p.bells|=1<<i; p.emote=''; eid=self.sound('bell',x,z,t,p.id)
    if new: self.burst(x,z,t,eid)
    if new and p.bells==ALL_BELLS: self.emit(f'🔔 {p.name} hat alle {len(BELLS)} goldenen Glöckchen gefunden!')
    return True
  return False
 def emote(self,p,kind,t):
  # rc.18 Gruppentanz: the same emote close by restarts in sync for everyone in the circle;
  # from DANCE['min'] elves on it is announced (once per cooldown) with confetti.
  if not p.set_emote(kind,t): return False
  r2=DANCE['radius']**2
  group=[q for q in self.players.values() if q.online and q.emote==kind and t<q.emote_at+EMOTE_SECONDS and (q.x-p.x)**2+(q.z-p.z)**2<=r2]
  if len(group)>=2:
   for q in group: q.emote_at=t
  if len(group)>=DANCE['min'] and t>=self.last_group_dance+DANCE['cooldown']:
   self.last_group_dance=t; cx=sum(q.x for q in group)/len(group); cz=sum(q.z for q in group)/len(group)
   for q in group: q.count('groupdances')
   self.sound('groupdance',cx,cz,t,p.id); self.emit(f'💃 Gruppentanz! {len(group)} Wichtel feiern zusammen.')
  return True
 def follow(self,p,d):
  # The passenger sits behind the driver, facing where the sled slides (or the driver looks).
  h=math.atan2(d.slide_x,d.slide_z) if math.hypot(d.slide_x,d.slide_z)>.6 else d.a
  p.x=d.x-math.sin(h)*RIDE['back']; p.z=d.z-math.cos(h)*RIDE['back']; p.a=h; p.y=d.y; p.vy=0.; p.mx=p.mz=p.kx=p.kz=0.
 def toggle_ride(self,p,t):
  # rc.18 Doppelsitzer: E beside a sledding elf hops on behind them, E (or jump) hops off again.
  if p.ride: self.hop_off(p,t); return True
  if not self.chaos_allowed() or p.sled or p.seat or p.item or p.work or p.y>.15 or t<p.knock_until: return False
  taken={q.ride for q in self.players.values() if q.ride}
  free=[q for q in self.players.values() if q is not p and q.online and q.sled and not q.ride and q.id not in taken and (q.x-p.x)**2+(q.z-p.z)**2<=RIDE['reach']**2 and clear_line(p.x,p.z,q.x,q.z)]
  if not free: return False
  d=min(free,key=lambda q:(q.x-p.x)**2+(q.z-p.z)**2)
  p.ride=d.id; p.emote=''; self.follow(p,d); self.sound('hop',d.x,d.z,t,p.id,d.id); p.count('rides'); return True
 def hop_off(self,p,t=None):
  # Step off sideways (or back) onto free ground next to the sled.
  p.ride=''; p.y=0.; p.vy=0.; ox,oz=p.x,p.z
  for dx,dz in ((math.cos(p.a),-math.sin(p.a)),(-math.cos(p.a),math.sin(p.a)),(-math.sin(p.a),-math.cos(p.a))):
   spot=next(((ox+dx*k,oz+dz*k) for k in (1.,1.6) if not blocked(ox+dx*k,oz+dz*k) and clear_line(ox,oz,ox+dx*k,oz+dz*k)),None)
   if spot: p.x,p.z=spot; break
  if t is not None: self.sound('hop',p.x,p.z,t,p.id)
 def fire_cannon(self,p,t):
  # rc.18 Schneeballkanone: E beside the cannon on the plaza fires a fan of snowballs in the
  # direction the elf looks (lobby and preparation, one volley per cooldown for the whole room).
  cx,cz=CANNON['pos']
  if not self.chaos_allowed() or p.item or p.sled or (p.x-cx)**2+(p.z-cz)**2>CANNON['reach']**2 or not clear_line(p.x,p.z,cx,cz,ignore_end=True): return False
  if t<self.cannon_at+CANNON['cooldown'] or len(self.projectiles)+CANNON['balls']>400: return True
  self.cannon_at=t; self.cannon_aim=p.a; n=CANNON['balls']; p.count('cannon')
  for i in range(n):
   a=p.a+(i-(n-1)/2)*CANNON['spread']/max(1,n-1); dx,dz=math.sin(a),math.cos(a); x,z=cx+dx*1.1,cz+dz*1.1
   if not clear_line(cx,cz,x,z,ignore_end=False,obstacles=[o for o in OBSTACLES if (o[0],o[1])!=(cx,cz)]): continue
   self.shots+=1; self.projectiles.append([self.shots,p.id,x,z,CANNON['height'],dx*CANNON['speed'],dz*CANNON['speed'],CANNON['life'],'snowball',0])
  self.sound('cannon',cx,cz,t,p.id); self.effects.append([self.shots,round(cx+math.sin(p.a)*1.2,2),round(cz+math.cos(p.a)*1.2,2),t]); self.effects=self.effects[-20:]
  return True
 def toggle_sled(self,p,t):
  # rc.17: E at a rack takes a sled, E on a sled gets off again (the sled goes back).
  if not self.chaos_allowed(): return False
  if p.sled:
   p.sled=False; p.slide_x=p.slide_z=0.; self.sound('sled',p.x,p.z,t,p.id); return True
  if p.seat or p.y>.15 or p.work or near_rack(p.x,p.z) is None: return False
  p.sled=True; p.slide_x=p.slide_z=0.; p.emote=''; self.sound('sled',p.x,p.z,t,p.id); return True
 def stall_treat(self,p,t):
  # Market stalls only serve in lobby and preparation, once per cooldown per player.
  stall=nearest_stall(p.x,p.z)
  if stall is None or not self.chaos_allowed() or t<p.last_stall+STALL_COOLDOWN: return False
  treat=stall[4]
  if treat=='gift':
   if p.item: return False
   p.item='gift'
  else: p.buff=treat; p.buff_until=t+BUFF_SECONDS
  p.last_stall=t; p.emote=''; self.burst(p.x,p.z,t,self.sound('treat',p.x,p.z,t,p.id)); return True
 # rc.11 Nordwiese -------------------------------------------------------------------
 def clear_nordwiese(self):
  self.tosses=[]; self.toss_best=0; self.finishers=0
  for p in self.players.values(): p.boost_until=0.; p.place=0; p.charge_at=None; p.best=0; p.throws=0; p.lap_at=None
 def line_up(self):
  # Sleigh race: start grid behind the finish line. Tree toss: behind the throwing line.
  # Everybody gets a fair start, wherever they spent the preparation.
  players=[p for p in self.players.values() if p.online]; random.shuffle(players)
  for i,p in enumerate(players):
   if self.game=='sleigh': p.x,p.z=grid_slot(i); p.a=math.pi/2
   else:
    for _ in range(40):
     x,z=random.uniform(TOSS['line']-11,TOSS['line']-1.5),random.uniform(TOSS['field'][0]+2,TOSS['field'][1]-2)
     if not blocked(x,z): break
    p.x,p.z=x,z; p.a=math.pi/2
   p.y=p.vy=p.kx=p.kz=p.slide_x=p.slide_z=0.; p.trail=[]
 def race_go(self):
  # The countdown ends a fixed time after the contest began; pauses shift it with the clock.
  return (self._started_us+self.round*ROUND_US+FREE_US)/CLOCK_SCALE+TRACK['countdown'] if self._started_us is not None else 0.
 def sleighing(self,p): return self.phase=='contest' and self.game=='sleigh' and p.online
 def sleigh_gate(self,p,t):
  nxt=(p.checkpoint+1)%GATES_PER_LAP
  if not gate_hit(nxt,p.x,p.z): return False
  p.checkpoint+=1; lap=p.checkpoint%GATES_PER_LAP==0
  self.gain(p,GATE_POINTS+(LAP_POINTS if lap else 0))
  if lap:
   # Lap time from the start signal (first lap) or the previous lap; pauses are shifted out.
   start=self.race_go() if p.lap_at is None else p.lap_at; p.lap_at=t; p.record('lap',round(t-start,2),low=True)
  if lap and p.checkpoint==GATES_PER_LAP*RACE_LAPS and not p.place:
   self.finishers+=1; p.place=self.finishers
   self.gain(p,FINISH_BONUS[p.place-1] if p.place<=len(FINISH_BONUS) else FINISH_POINTS)
   if p.place<=3: self.emit(('🏁 '+p.name+' gewinnt das Schlittenrennen!','🥈 '+p.name+' kommt als Zweite:r ins Ziel.','🥉 '+p.name+' holt Platz drei.')[p.place-1])
   self.sound('finish',p.x,p.z,t,p.id)
  return True
 def sleigh_boost(self,p,t):
  r2=TRACK['boostRadius']**2
  if t>=p.boost_until-TRACK['boostSeconds']+.5 and any((p.x-x)**2+(p.z-z)**2<=r2 for x,z in BOOST_PADS):
   p.boost_until=t+TRACK['boostSeconds']; self.sound('boost',p.x,p.z,t,p.id)
 def tossing(self,p): return self.phase=='contest' and self.game=='treetoss' and self.paused_at is None
 def toss_charge(self,p,t):
  if not self.tossing(p) or p.item!='fir' or p.seat: return False
  p.charge_at=t; p.emote=''; return True
 def toss_release(self,p,t):
  if not self.tossing(p) or p.item!='fir' or p.charge_at is None or len(self.tosses)>=TOSS_LIMIT: return False
  # The charge expires six seconds after it began (deadline, not elapsed time).
  start=p.charge_at; p.charge_at=None
  if t>start+TOSS_MAX_HOLD: return False
  hold=t-start
  runup=p.run and math.hypot(p.mx,p.mz)>.5
  d=toss_distance(toss_power(hold),runup); x1,z1=p.x+math.sin(p.a)*d,p.z+math.cos(p.a)*d
  foul=p.x>TOSS['line']; out=not (TOSS['field'][0]<=z1<=TOSS['field'][1]) or x1<=TOSS['line']
  points=0 if foul or out else max(1,round(x1-TOSS['line']))
  self.toss_seq+=1; p.item=''; p.throws+=1; p.last_shot=t
  self.tosses.append([self.toss_seq,p.id,round(p.x,2),round(p.z,2),round(clamp(x1,BOUNDS[0],BOUNDS[1]),2),round(clamp(z1,BOUNDS[2],BOUNDS[3]),2),t,.9+d/45,points,1 if foul else 2 if out else 0,False])
  self.sound('toss',p.x,p.z,t,p.id); return True
 def toss_tick(self,t):
  for q in self.tosses:
   if q[10] or t<q[6]+q[7]: continue
   q[10]=True; p=self.players.get(q[1]); self.sound('thud',q[4],q[5],t,q[1])
   if not p or not self.tossing(p) or q[8]<=0: continue
   self.gain(p,q[8]); p.record('toss',q[8])
   if q[8]>p.best: p.best=q[8]
   if q[8]>self.toss_best:
    self.toss_best=q[8]
    if q[8]>=25: self.emit(f'📏 {p.name} wirft {q[8]} m – Rundenrekord!')
  self.tosses=[q for q in self.tosses if t<q[6]+q[7]+TOSS_MARKER_SECONDS]
 def santa_gift(self,p,t):
  # Lobby and preparation only: Santa hands every elf a present now and then.
  if not self.chaos_allowed() or p.item or (p.x-SANTA[0])**2+(p.z-SANTA[1])**2>SANTA_REACH**2 or self.santa_flying(t): return False
  if t<p.last_santa+SANTA_COOLDOWN: return False
  p.item='gift'; p.last_santa=t; p.emote=''; p.count('santa'); self.burst(SANTA[0],SANTA[1],t,self.sound('jingle',SANTA[0],SANTA[1],t,p.id)); return True
 def santa_flying(self,t): return self.santa_flight is not None and self.santa_flight<=t<self.santa_flight+SANTA_FLIGHT_SECONDS
 def santa_tick(self,t):
  # Santa takes off shortly before every gift rain and flies over the square with it.
  if self.chaos_allowed() and self.santa_for!=self.next_gift_rain and t>=self.next_gift_rain-SANTA_LEAD and any(p.online for p in self.players.values()):
   self.santa_for=self.next_gift_rain; self.santa_flight=t; self.emit('🎅 Ho ho ho! Der Weihnachtsmann fliegt mit dem Rentierschlitten übers Dorf!'); self.sound('jingle',0,40,t)
 def race_checkpoint(self,p,t=None):
  x,z=RACE[p.checkpoint%len(RACE)]
  if (p.x-x)**2+(p.z-z)**2<3.2**2 and clear_line(p.x,p.z,x,z):
   p.checkpoint+=1; lap=p.checkpoint%len(RACE)==0; self.gain(p,5+(20 if lap else 0)); p.count('checkpoints')
   if lap: self.finish_lap(p,now() if t is None else t)
   return True
  return False
 # rc.15 Hürdenlauf ---------------------------------------------------------------
 def finish_lap(self,p,t):
  # A lap time needs a whole lap: from one completed lap to the next (pauses shifted out).
  if p.run_at is not None and self.phase=='contest':
   lap=round(t-p.run_at,1); p.record('runlap',lap,low=True)
   if not p.run_best or lap<p.run_best: p.run_best=lap
   if self.run_record is None or lap<self.run_record[1]:
    self.run_record=[p.name,lap]; self.sound('bonus',p.x,p.z,t,p.id)
    self.emit(f'⏱️ Neuer Rundenrekord: {p.name} · '+f'{lap:.1f}'.replace('.',',')+' s')
  p.run_at=t
 def hurdle_check(self,p,ox,oz,t):
  # Hurdles of the leg towards the next checkpoint: clean over them once per lap, or stumble.
  leg=(p.checkpoint-1)%len(RACE)
  for i,h in enumerate(HURDLES['list']):
   if h[3]!=leg or p.hurdle_mark.get(i)==p.checkpoint: continue
   if i in self.hurdles_down and t<self.hurdles_down[i]+HURDLES['reset']: continue
   if not hurdle_cross(h,ox,oz,p.x,p.z): continue
   p.hurdle_mark[i]=p.checkpoint
   if p.y>=HURDLES['clear']: self.gain(p,HURDLES['points']); p.count('hurdles'); self.sound('hop',h[0],h[1],t,p.id)
   else:
    self.hurdles_down[i]=t; p.knock_until=max(p.knock_until,t+HURDLES['stumble']); p.slide_x=p.slide_z=0.
    self.sound('hurdle',h[0],h[1],t,p.id)
 # rc.12 snowman ----------------------------------------------------------------------
 def snowman_reach(self,p,st):
  return (p.x-st['x'])**2+(p.z-st['z'])**2<=(st['balls'][0][0]+SNOW['reach'])**2 and clear_line(p.x,p.z,st['x'],st['z'])
 def snowman_interact(self,p,t):
  # Empty hands: decoration from Herr Frost, a bigger start ball at the snow pile, or a
  # small ball anywhere in deep snow. With a ball: stack it (each ball at least `step`
  # smaller than the one below) or set it down as a new base. With decoration: dress a
  # finished snowman (nose, hat, scarf).
  S=SNOW
  if p.item=='ball':
   r=p.ball
   st=min((s for s in self.snowmen if len(s['balls'])<3 and self.snowman_reach(p,s)),key=lambda s:(p.x-s['x'])**2+(p.z-s['z'])**2,default=None)
   if st and S['min']-1e-9<=r<=st['balls'][-1][0]-S['step']+1e-9:
    st['balls'].append([round(r,3),p.id]); p.item=''; p.ball=0.; self.sound('snowstack',st['x'],st['z'],t,p.id)
    if len(st['balls'])==3: self.snowman_done(st,t)
    return True
   if r<S['base']-1e-9 or len(self.snowmen)>=S['limit']: return False
   d=r+.45; x,z=p.x+math.sin(p.a)*d,p.z+math.cos(p.a)*d
   if not (BOUNDS[0]+r<x<BOUNDS[1]-r and BOUNDS[2]+r<z<BOUNDS[3]-r) or not snowy(x,z) or blocked(x,z,r*.8) or not clear_line(p.x,p.z,x,z): return False
   if any((x-s['x'])**2+(z-s['z'])**2<S['gap']**2 for s in self.snowmen): return False
   self.snow_seq+=1; self.snowmen.append({'id':self.snow_seq,'x':round(x,2),'z':round(z,2),'a':round(math.atan2(p.x-x,p.z-z)%math.tau,2),'balls':[[round(r,3),p.id]],'deco':[]})
   p.item=''; p.ball=0.; self.sound('snowstack',x,z,t,p.id); return True
  if p.item=='deko':
   st=min((s for s in self.snowmen if len(s['balls'])==3 and len(s['deco'])<len(SNOW_DECO) and self.snowman_reach(p,s)),key=lambda s:(p.x-s['x'])**2+(p.z-s['z'])**2,default=None)
   if not st: return False
   st['deco'].append(p.id); p.item=''; self.gain(p,S['deco']); self.burst(st['x'],st['z'],t,self.sound('treat',st['x'],st['z'],t,p.id)); return True
  if p.item: return False
  if near(p,'snowman'): p.item='deko'; return True
  if near(p,'snowpile'): p.item='ball'; p.ball=S['pile']; return True
  if p.y<.15 and snowy(p.x,p.z): p.item='ball'; p.ball=S['start']; return True
  return False
 def snowman_done(self,st,t):
  # Points only for finished snowmen: each builder gets points ~ r^3 for their own balls,
  # plus a completion bonus (and a giant bonus for a big base) once per snowman.
  S=SNOW; giant=st['balls'][0][0]>=S['giant']-1e-9; h=snowman_height(st['balls']); share={}
  for r,pid in st['balls']: share[pid]=share.get(pid,0)+round(S['points']*r**3)
  for pid,points in share.items():
   q=self.players.get(pid)
   if not q: continue
   self.gain(q,points+S['done']+(S['giantPoints'] if giant else 0)); q.count('snowmen'); q.record('tallest',h)
  self.burst(st['x'],st['z'],t,self.sound('finish',st['x'],st['z'],t,st['balls'][-1][1]))
  if giant:
   names=' & '.join(dict.fromkeys(self.players[pid].name for _,pid in st['balls'] if pid in self.players))
   self.emit(f'⛄ Riesenschneemann ({h:.1f} m) von {names}!'.replace('.',',',1))
 def snowmen_data(self):
  return [[s['id'],s['x'],s['z'],s['a'],[b[0] for b in s['balls']],len(s['deco'])] for s in self.snowmen]
 def move_axis(self,p,x,z):
  x,z=clamp(x,BOUNDS[0],BOUNDS[1]),clamp(z,BOUNDS[2],BOUNDS[3])
  if blocked(x,z,y=p.y) or not clear_line(p.x,p.z,x,z,.45,obstacles=solid(p.y)): return False
  p.x,p.z=x,z; return True
 def tick(self,t,dt):
  self.update_phase(t)
  if self.phase=='final': self.ceremony_tick(t)
  for p in list(self.players.values()):
   if not p.online:
    if self._started_us is None and t>p.offline+90: self.players.pop(p.id,None)
    continue
   if self.paused_at is not None: continue
   if self.on_podium(p,t): p.mx=p.mz=0.; continue  # winners stay on their step
   if p.ride:
    d=self.players.get(p.ride)
    if d is None or not d.online or not d.sled or not self.chaos_allowed() or t<p.knock_until: self.hop_off(p,t)
    else: continue  # placed behind the driver once everyone moved (below)
   if p.seat:
    if abs(p.mx)+abs(p.mz)>.1 or abs(p.kx)+abs(p.kz)>1: self.stand(p)
    else: continue
   if t>p.last_input+0.6: p.mx=p.mz=0; p.run=False
   rolling=p.item=='ball' and self.phase=='contest' and self.game=='snowman'
   speed=(9.0 if p.run else 6.0)*(1.25 if self.modifier=='turbo' else 1)*(COCOA_SPEED if self.buffed(p,'cocoa',t) else 1)*(ball_speed(p.ball) if rolling else 1)
   vx,vz=(0.,0.) if t<p.knock_until else (p.mx*speed,p.mz*speed)
   sleigh=self.sleighing(p)
   # rc.17: a free sled ends with the free phases, a knockdown or a seat.
   if p.sled and (self.phase not in ('lobby','free') or t<p.knock_until or p.seat): p.sled=False
   sled=p.sled
   if sleigh:
    go=t>=self.race_go(); top=(TRACK['sprint'] if p.run else TRACK['speed'])*(1.25 if self.modifier=='turbo' else 1)*(1 if on_track(p.x,p.z) else TRACK['offtrack'])*(TRACK['boost'] if t<p.boost_until else 1)
    a=1-math.exp(-dt*TRACK['grip']); p.slide_x+=(p.mx*top-p.slide_x)*a; p.slide_z+=(p.mz*top-p.slide_z)*a
    if not go: p.slide_x=p.slide_z=0.
    p.kx=p.kz=0.
   ice=self.phase=='contest' and self.game=='ice' and on_ice(p.x,p.z,p.y)
   # rc.18 Glatteis: patches on the paths are slippery for walking elves; running ones may slip.
   patch=not ice and not sleigh and not sled and p.y<.3 and on_patch(p.x,p.z)
   if sleigh: vx,vz=p.slide_x,p.slide_z
   elif sled:
    vx,vz=sled_velocity(p,dt,(1.25 if self.modifier=='turbo' else 1)*(COCOA_SPEED if self.buffed(p,'cocoa',t) else 1))
    p.record('sledspeed',round(math.hypot(vx,vz)*3.6))
   elif ice or patch:
    # Slippery momentum: braking and steering take time; collisions still win.
    a=1-math.exp(-dt*(SLIP['grip'] if patch else 2.7)); p.slide_x+=(vx-p.slide_x)*a; p.slide_z+=(vz-p.slide_z)*a; vx,vz=p.slide_x,p.slide_z
    if patch and t>=p.knock_until and math.hypot(vx,vz)>SLIP['speed'] and random.random()<dt*SLIP['chance']:
     p.knock_until=t+SLIP['knock']; p.kx=clamp(p.kx+vx*.35,-18,18); p.kz=clamp(p.kz+vz*.35,-18,18); p.emote=''; p.count('slips'); self.sound('slip',p.x,p.z,t,p.id)
   else: p.slide_x,p.slide_z=vx,vz
   dx=(vx+p.kx)*dt; dz=(vz+p.kz)*dt; ox,oz=p.x,p.z
   if not self.move_axis(p,p.x+dx,p.z): p.slide_x=0.
   if not self.move_axis(p,p.x,p.z+dz): p.slide_z=0.
   if rolling and p.y<.15 and snowy(p.x,p.z):
    # Rolling through deep snow: the ball's cross-section grows with the distance.
    moved=math.hypot(p.x-ox,p.z-oz)
    if moved>0: p.ball=min(SNOW['max'],math.sqrt(p.ball*p.ball+SNOW['grow']*moved))
   p.trail.append((t,p.x,p.z,p.y))
   while p.trail and t-p.trail[0][0]>TRAIL_SECONDS: p.trail.pop(0)
   if self.phase=='contest' and self.game=='ice' and p.y<1.: self.bollards(p,t)
   if self.phase=='contest' and self.game=='snowballs': self.fort_collide(p)
   if self.phase=='contest' and self.game=='race': self.hurdle_check(p,ox,oz,t); self.race_checkpoint(p,t)
   if sleigh and t>=self.race_go(): self.sleigh_gate(p,t); self.sleigh_boost(p,t)
   self.advance_work(p,dt); self.bounce_tick(p,t)
   decay=math.exp(-dt*5); p.kx*=decay; p.kz*=decay
   ground=ground_height(p.x,p.z,p.y)
   if p.y>ground or p.vy>0:
    p.y=max(ground,p.y+p.vy*dt); p.vy-=(8 if self.modifier=='lowgravity' else 15)*dt
    if p.y==ground: p.vy=0
  # rc.18 Doppelsitzer: passengers follow their driver after every elf moved this tick.
  if self.paused_at is None:
   for p in self.players.values():
    d=self.players.get(p.ride) if p.ride and p.online else None
    if d is not None: self.follow(p,d); p.trail.append((t,p.x,p.z,p.y))
  hp=self.players.get(self.host)
  if not hp or (not hp.online and t>hp.offline+45):
   online=[p for p in self.players.values() if p.online]
   if online: self.host=min(online,key=lambda p:p.joined).id; self.emit('Neuer Gastgeber: '+self.players[self.host].name)
  if any(p.online for p in self.players.values()): self.last_active=t
  if self.paused_at is not None: return
  self.scare_tick(t); self.santa_tick(t); self.gift_rain_tick(t); self.krampus_tick(t,dt); self.effects=[e for e in self.effects if t<e[3]+.8]; self.sfx=[e for e in self.sfx if t<e[6]+SFX_LIFETIME]
  if self.phase=='contest' and self.game=='gifts': self.tick_belts(dt)
  if self.phase=='contest' and self.game in ('cookies','gifts') and self.paused_at is None: self.fill_orders()  # late joiners get more orders
  if self.tosses: self.toss_tick(t)
  # Spatial hash reduces projectile hit checks from all players to nearby cells.
  cells={}
  for p in self.players.values():
   if p.online: cells.setdefault((math.floor(p.x/3),math.floor(p.z/3)),[]).append(p)
  keep=[]; wind=self.wind()
  for s in self.projectiles:
   # Use substeps so shots cannot tunnel through nearby targets.
   hit=False
   for _ in range(2):
    h=dt/2; oldx,oldz=s[2],s[3]; s[2]+=s[5]*h; s[3]+=s[6]*h; s[7]-=h; s[9]+=h; s[4]=max(.3,s[4]-.5*h)
    if wind: s[5]+=wind[0]*h; s[6]+=wind[1]*h  # rc.18 Schneesturm
    if not (BOUNDS[0]<=s[2]<=BOUNDS[1] and BOUNDS[2]<=s[3]<=BOUNDS[3]) or s[7]<=0: hit=True; break
    if not clear_line(oldx,oldz,s[2],s[3]): hit=True; break
    k=self.krampus
    if k and not k['flee'] and t>=k['born']+.6 and (k['x']-s[2])**2+(k['z']-s[3])**2<KRAMPUS_HIT_RADIUS**2 and s[4]<3.4:
     hit=True; self.krampus_hit(k,s,t); break
    if self.phase=='contest' and self.game=='snowballs':
     b=self.block_hit(s)
     if b is not None: hit=True; self.damage_block(b,s,t); break
    if self.targets and self.phase=='contest' and self.game=='snowballs':
     tg=next((q for q in self.targets if not t<q[4] and (q[1]-s[2])**2+(q[2]-s[3])**2<SNOWFIGHT['radius']**2 and s[4]<SNOWFIGHT['height']),None)
     if tg is not None: hit=True; self.target_hit(tg,s,t); break
    cx,cz=math.floor(s[2]/3),math.floor(s[3]/3)
    candidates=(p for dx in (-1,0,1) for dz in (-1,0,1) for p in cells.get((cx+dx,cz+dz),()))
    for p in candidates:
     if p.id==s[1]: continue
     giant=s[8]=='giant'
     if (p.x-s[2])**2+(p.z-s[3])**2<(POWERUPS['giantRadius'] if giant else .85)**2 and abs(p.y+1-s[4])<(1.5 if giant else 1.1):
      hit=True
      # rc.18 Schutzmütze: the hat catches the ball (no push, no points for the thrower).
      if self.use_power(p,'hat',t): self.sound('shield',p.x,p.z,t,s[1],p.id); p.count('blocked'); break
      push=.28*(POWERUPS['giantPush'] if giant else 1)
      if not self.sleighing(p): p.kx=clamp(p.kx+s[5]*push,-18,18); p.kz=clamp(p.kz+s[6]*push,-18,18)
      self.sound('snowhit' if s[8]!='gift' else 'giftpop',s[2],s[3],t,s[1],p.id)
      shooter=self.players.get(s[1]);
      # Team mode: hitting a team mate still pushes but never scores.
      if shooter and self.phase=='contest' and self.game=='snowballs' and not (shooter.team and shooter.team==p.team):
       self.gain(shooter,SNOWFIGHT['hit']+(POWERUPS['giantBonus'] if giant else 0)); shooter.count('hits')
       if p.id==self.snow_king: self.gain(shooter,SNOWFIGHT['kingBonus']); shooter.count('kinghits'); self.sound('crown',p.x,p.z,t,shooter.id,p.id)
      break
    if hit: break
   if not hit: keep.append(s)
   elif s[8]=='gift':
    self.sound('confetti',s[2],s[3],t,s[1])
    if self.phase in ('lobby','free'): self.add_prop(s[2],s[3])
    self.effects.append([s[0],round(s[2],2),round(s[3],2),t]); self.effects=self.effects[-20:]
  self.projectiles=keep
  if self.phase=='contest' and self.game=='snowballs': self.targets_tick(t); self.update_king(t); self.forts_tick(t); self.powerups_tick(t); self.castle_tick(t)
  if self.phase=='contest': self.bonus_tick(t)
  if self.phase=='contest' and self.game=='tree': self.star_tick()
  if self.phase=='contest' and self.game=='ice': self.comets_tick(t,dt)
  if self.phase=='contest' and self.game=='hunt': self.fill_chests(t)  # late joiners get more chests
  if any(p.online for p in self.players.values()): self.last_active=t
 def progress_data(self,t):
  ps=self.players.values()
  # rc.15 race: [checkpoints, seconds into the current lap (-1 before the first full lap), best lap].
  if self.game=='race': return {p.id:[p.checkpoint,round(t-p.run_at,1) if p.run_at is not None and self.phase=='contest' else -1,p.run_best] for p in ps}
  if self.game=='quiz': return {p.id:[p.checkpoint,p.answered,p.answer] for p in ps}
  # rc.15 ice: running star chains [links, seconds left], only for elves with one.
  if self.game=='ice' and self.phase=='contest': return {p.id:[p.chain,round(p.chain_at+ICERINK['chain']-t,1)] for p in ps if p.chain and t<p.chain_at+ICERINK['chain']}
  if self.game=='sleigh' and self.phase in ('contest','results'): return {p.id:[p.checkpoint,p.place,round(max(0.,p.boost_until-t),2)] for p in ps}
  if self.game=='treetoss' and self.phase in ('contest','results'): return {p.id:[p.best,p.throws,int(p.charge_at is not None)] for p in ps}
  if self.game=='cookies' and self.phase=='contest':
   # Own trays: [oven 0..2, dough 0..1, shape 0..2, seconds in the oven]; only bakers with trays.
   trays={}
   for q in self.trays: trays.setdefault(q[1],[]).append([OVENS.index(q[2]),BAKERY['doughs'].index(q[3]),BAKERY['shapes'].index(q[4]),round(max(0.,t-q[5]),1)])
   return trays
  if self.game=='snowman' and self.phase in ('contest','results'):
   built={}
   for s in self.snowmen:
    if len(s['balls'])==3:
     for pid in {b[1] for b in s['balls']}: built[pid]=built.get(pid,0)+1
   return {p.id:[round(p.ball,3) if p.item=='ball' else 0,built.get(p.id,0)] for p in ps}
  return {}
 def snapshot(self,t):
  t=self.paused_at if self.paused_at is not None else t
  t_us=clock_us(t)
  end_us=self._started_us+(self.duration//5)*ROUND_US if self._started_us is not None and self.phase!='final' else t_us
  question=None
  if self.phase=='contest' and self.game=='quiz' and 0<=self.quiz_index<len(self.quiz_order):
   q=self.quiz_order[self.quiz_index]; question={'index':self.quiz_index,'text':QUIZ[q][0],'answers':self.quiz_answers(q)}
   # rc.16: age and length of the question for the speed bonus shown in the client.
   age=self.quiz_age_us(t)
   if age is not None: question['age']=round(max(0,age)/CLOCK_SCALE,2); question['window']=round((CONTEST_END_US-FREE_US)/QUIZ_SLOTS/CLOCK_SCALE,2)
  elif self.phase=='contest' and self.game=='quiz' and self.quiz_index==ESTIMATE_INDEX and self.quiz_estimate is not None:
   e=ESTIMATES[self.quiz_estimate]; question={'index':ESTIMATE_INDEX,'text':e[0],'answers':[],'estimate':[e[2],e[3],e[4],e[5]]}
  reveal=None
  if self.game=='quiz' and self.quiz_order and (self.phase=='contest' and self.quiz_index>0 or self.phase=='results'):
   if self.phase=='results' and self.estimate_result is not None:
    e=ESTIMATES[self.quiz_estimate]; reveal={'index':ESTIMATE_INDEX,'estimate':[e[2],e[3],e[4],e[5]],'answer':self.estimate_result['answer'],'best':self.estimate_result['best']}
   else:
    i=min(4,self.quiz_index-1 if self.phase=='contest' else 4); q=self.quiz_order[i]; c=self.quiz_correct(q); reveal={'index':i,'choice':c,'answer':self.quiz_answers(q)[c]}
  return {'t':'state','room':self.code,'host':self.host,'duration':self.duration,'phase':self.phase,'game':self.game,'round':self.round+1,'rounds':self.duration//5,'remaining':seconds_left(end_us,t_us),'phaseRemaining':seconds_left(self._round_end_us,t_us) if self.phase not in ('lobby','final') else 0,'p':[p.data(t) for p in self.players.values()],'shots':[[s[0],round(s[2],2),round(s[3],2),round(s[4],2),s[8]] for s in self.projectiles],'stars':self.stars,'result':self.last_result,'events':self.events,'eventSeq':self.event_seq,'paused':self.paused_at is not None,'locked':self.locked,'mode':self.mode,'playlist':self.playlist,'weather':self.weather,'modifier':self.modifier,'quiz':question,'quizReveal':reveal,'props':self.props if self.phase in ('lobby','free') else [],'finalResults':self.final_results if self.phase=='final' else [],'ornaments':self.ornaments if self.phase=='contest' and self.game=='tree' else [],'belt':[[q[0],q[1],round(q[2],2),q[3],q[4],q[5]] for q in self.belt_items] if self.phase=='contest' and self.game=='gifts' else [],'treeDecorations':self.tree_decorations if self.game=='tree' and self.phase in ('contest','results') else [],'treeProgress':min(72,self.tree_count) if self.game=='tree' and self.phase in ('contest','results') else 0,'confetti':[[eid,x,z,round(max(0,t-born),2)] for eid,x,z,born in self.effects if t<born+.8],'toyLoot':self.toys if self.toy_allowed() else [],'pads':BOUNCE_PADS if self.chaos_allowed() else [],'sfx':[e[:6] for e in self.sfx if 0<=t<e[6]+SFX_LIFETIME],'chat':self.chat[-60:],'voiceActive':[q.player.id for q in self.voice_peers.values() if q.player.online and now()<q.last+.5],'progress':self.progress_data(t),'go':round(max(0.,self.race_go()-(t if self.paused_at is None else self.paused_at)),2) if self.phase=='contest' and self.game=='sleigh' else 0,'tosses':[[q[0],q[1],q[2],q[3],q[4],q[5],round(max(0.,t-q[6]),2),round(q[7],2),q[8],q[9]] for q in self.tosses] if self.phase=='contest' and self.game=='treetoss' else [],'santa':round(t-self.santa_flight,2) if self.santa_flying(t) else None,'teamMode':self.team_mode,'teams':self.team_rows(),'teamRound':self.team_round if self.phase in ('results','final') else [],'finalTeams':self.final_teams if self.phase=='final' else [],'krampus':self.krampus_data(t),'stretch':self.stretch,'snowmen':self.snowmen_data() if self.game=='snowman' and self.phase in ('contest','results') else [],'ceremony':self.ceremony_data(t),'orders':self.orders if self.game in ('cookies','gifts') and self.phase=='contest' else [],'targets':[[q[0],q[1],q[2],q[3],round(t-q[4],2)] for q in self.targets if not t<q[4]] if self.phase=='contest' and self.game=='snowballs' else [],'snowKing':self.snow_king if self.phase=='contest' and self.game=='snowballs' else None,'treeFest':self.tree_data() if self.game=='tree' and self.phase in ('contest','results') else None,
   'comets':[[q[0],round(q[1],2),round(q[2],2),round(q[3],2),round(q[4],2)] for q in self.comets if not t<q[5]] if self.phase=='contest' and self.game=='ice' else [],
   'chests':[[q[0],q[1],q[2],q[3],q[4],round(t-q[5],1),q[6]] for q in self.chests if not t<q[5]] if self.phase=='contest' and self.game=='hunt' else [],
   'hurdles':[[i,round(t-d,2)] for i,d in sorted(self.hurdles_down.items()) if t<d+HURDLES['reset']] if self.phase=='contest' and self.game=='race' else [],
   'runRecord':self.run_record if self.game=='race' and self.phase in ('contest','results') else None,
   # rc.16: damaged and collapsed snow blocks [index, hp, seconds since collapse or -1].
   'forts':[[i,hp,round(t-self.fort_down[i],2) if hp==0 and i in self.fort_down else -1] for i,hp in enumerate(self.fort_hp) if hp<SNOWFORTS['hp']] if self.phase=='contest' and self.game=='snowballs' else [],
   # rc.17: who sits on a free sled (lobby and preparation).
   'sleds':[q.id for q in self.players.values() if q.sled and q.online] if self.phase in ('lobby','free') else [],
   # rc.18 Schneeballkanone: [aim, seconds since the last shot] (lobby and preparation).
   'cannon':[round(self.cannon_aim,2),round(min(99.,t-self.cannon_at),2)] if self.chaos_allowed() else None,
   # rc.18 Schneeballschlacht 2.0: power-ups on the snow and the castle [holder, seconds held] (teams).
   'powerups':[q[:4] for q in self.powerups] if self.phase=='contest' and self.game=='snowballs' else [],
   'castle':[self.castle_team,round(t-self.castle_since,1)] if self.phase=='contest' and self.game=='snowballs' and self.teams else None,
   'bonus':self.bonus_data(t),'bonusGifts':[[g[0],g[1],g[2],g[3],round(t-g[4],2)] for g in self.bonus_gifts if t>=g[4]] if self.phase=='contest' else []}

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
 ws=web.WebSocketResponse(heartbeat=20,max_msg_size=4096,compress=False,protocols=('nordpol-gzip-v1',))
 await ws.prepare(request); room=p=None; window=now(); count=0
 async def join_timeout():
  await asyncio.sleep(15)
  if p is None and not ws.closed: await ws.close(code=1008,message=b'Join timeout')
 timeout_task=asyncio.create_task(join_timeout())
 try:
  async for msg in ws:
   if msg.type!=WSMsgType.TEXT: continue
   t=now()
   if t>window+1: window=t; count=0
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
     p=Player(m.get('name'),None,ws); room=ROOMS[code]=Room(code,p,d); room.random_player(p)
    else:
     code=str(m.get('room','')).upper()[:5]; room=ROOMS.get(code)
     if not room: await error(ws,'Raum nicht gefunden.'); continue
     if cmd=='resume':
      token=m.get('token'); p=next((x for x in room.players.values() if x.token==token),None)
      if p is None: await error(ws,'Sitzung abgelaufen. Bitte erneut beitreten.'); continue
      old=p.ws; p.ws=ws; p.offline=0; p.mx=p.mz=p.slide_x=p.slide_z=0
      if old and old is not ws and not old.closed: await old.close(code=4000,message=b'Reconnected')
     else:
      if room.locked: await error(ws,'Der Gastgeber hat den Raum gesperrt.'); continue
      if room.phase=='final': await error(ws,'Partie beendet. Warte auf eine neue Runde.'); continue
      if len(room.players)>=MAX_PLAYERS: await error(ws,'Dieser Raum ist voll (100 Plätze).'); continue
      p=Player(m.get('name'),None,ws); room.random_player(p); room.players[p.id]=p; room.join_team(p); room.emit(p.name+' ist dabei!'+(' · Team '+TEAM_NAMES[p.team] if p.team else ''))
    timeout_task.cancel(); room.roster_full=True  # rc.18: the newcomer needs every name and look
    await send(ws,{'t':'welcome','id':p.id,'token':p.token,'room':room.code,'host':room.host,'duration':room.duration,'chat':room.chat[-60:]})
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
     mag=max(1,math.hypot(x,z)); p.mx=x/mag; p.mz=z/mag; p.a=p.a if p.seat or t<p.knock_until or room.on_podium(p,t) else a%math.tau; p.run=m.get('run') is True; p.last_input=t
     if abs(p.mx)+abs(p.mz)>.1: p.emote=''
    except (ValueError,TypeError,OverflowError): pass
   elif cmd=='chat': room.chat_message(p,m.get('text'),t)
   elif cmd=='action': room.action(p,m.get('kind'))
   elif cmd=='emote' and room.paused_at is None: room.emote(p,m.get('kind'),t)
   elif cmd=='rate': room.rate(p,m.get('game'),m.get('stars'),t)
   elif cmd=='ping': await send(ws,{'t':'pong','id':m.get('id')})
   elif cmd=='prefs':
    # Personal Krampus switch: never chased by the roaming Krampus, never jump-scared.
    p.scare_off=m.get('scareOff') is True
    if p.scare_off and room.krampus and room.krampus['target']==p.id: room.krampus['target']=''; room.krampus['path']=[]
   elif cmd=='report' and room.phase=='final' and t>=p.last_report+1:
    p.last_report=t
    await send(ws,{'t':'report','room':room.code,'durationMinutes':room.duration,'rounds':room.history,'results':[{k:v for k,v in q.items() if k!='id'} for q in room.final_results],'teams':room.final_teams,'podium':room.honours,'awards':room.final_awards,'ratings':room.rating_report()})
   elif p.id==room.host:
    if cmd=='duration' and room.phase=='lobby' and type(m.get('value'))==int and m['value'] in DURATIONS: room.duration=m['value']
    elif cmd=='start' and room.phase=='lobby': room.start(room.duration)
    elif cmd=='reset' and room.phase=='final': room.reset()
    elif cmd=='stop': room.stop(t)
    elif cmd=='pause': room.pause(t)
    elif cmd=='unpause': room.resume(t)
    elif cmd=='lock' and type(m.get('value')) is bool: room.locked=m['value']; room.emit('Raum gesperrt.' if room.locked else 'Raum geöffnet.')
    elif cmd=='mode' and room.phase=='lobby' and m.get('value') in ('classic','shuffle','custom'): room.mode=m['value']
    elif cmd=='teams' and room.phase=='lobby' and m.get('value') in TEAM_MODES: room.team_mode=m['value']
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
  if p and p.ws is ws:
   p.ws=None; p.offline=now(); p.mx=p.mz=0; p.work=0.; p.work_station=''; room.stand(p)
   peer=room.voice_peers.pop(p.id,None)
   if peer and not peer.ws.closed: await peer.ws.close()
 return ws

async def broadcast(room,payload):
 # Compress once per room, not once per connected player. Only negotiated
 # clients receive gzip snapshots; control messages remain ordinary JSON.
 compressed=None
 if any(p.online and p.ws.ws_protocol=='nordpol-gzip-v1' for p in room.players.values()):
  compressed=gzip.compress(payload.encode('utf-8'),compresslevel=1,mtime=0)
 async def one(p):
  if not p.online: return
  try:
   transport=p.ws._writer.transport
   if transport.get_write_buffer_size()>256*1024: await p.ws.close(code=1013,message=b'Slow connection'); return
   await asyncio.wait_for(p.ws.send_bytes(compressed) if p.ws.ws_protocol=='nordpol-gzip-v1' and compressed is not None else p.ws.send_str(payload),.25)
   if p.scare_pending:
    p.scare_pending=False; await asyncio.wait_for(send(p.ws,{'t':'scare','kind':'krampus'}),.25)
  except (ConnectionError,asyncio.TimeoutError,AttributeError): pass
 await asyncio.gather(*(one(p) for p in room.players.values()))

async def loop(app):
 last=now(); next_snap=last; next_tick=last
 while True:
  t=now(); dt=min(.12,max(.001,t-last)); last=t
  for code,r in list(ROOMS.items()):
   r.tick(t,dt)
   if not r.players or t>r.last_active+300: ROOMS.pop(code,None)
  if t>=next_snap:
   next_snap=t+SNAP-.005
   for r in list(ROOMS.values()):
    if any(p.online for p in r.players.values()):
     # At most one outstanding broadcast per room. Chat deltas are not repeated at 10 Hz.
     task=getattr(r,'broadcast_task',None)
     if task is None or task.done():
      state=r.snapshot(t); state['chat']=[q for q in r.chat if q[0]>r.last_chat_sent]; r.last_chat_sent=r.chat_seq
      state['sfx']=[e for e in state['sfx'] if e[0]>r.last_sfx_sent]; r.last_sfx_sent=r.sfx_seq
      state['p']=r.compact_rows(state['p'],t)
      payload=json.dumps(state,ensure_ascii=False,separators=(',',':')); r.broadcast_task=asyncio.create_task(broadcast(r,payload))
  next_tick+=TICK
  if next_tick<t-.15: next_tick=t+TICK
  await asyncio.sleep(max(0,next_tick-now()))

async def context(app):
 task=asyncio.create_task(loop(app)); yield; task.cancel(); await asyncio.gather(task,return_exceptions=True)
 for r in ROOMS.values():
  if getattr(r,'broadcast_task',None): r.broadcast_task.cancel()

async def voice_socket(request): return await voice.endpoint(request,ROOMS)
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
 app.router.add_get('/',index); app.router.add_get('/ws',socket); app.router.add_get('/voice',voice_socket); app.router.add_get('/health',health); app.router.add_static('/assets',ROOT,show_index=False)
 return app

if __name__=='__main__':
 logging.basicConfig(level=logging.INFO); web.run_app(create_app(),host='0.0.0.0',port=PORT,access_log=None)
