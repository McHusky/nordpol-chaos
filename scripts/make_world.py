"""One editable layout generates both the server JSON and browser module."""
import json,math
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
# rc.11: the map reaches north beyond the village to the "Nordwiese" (sleigh track, tree toss
# field and Santa's corner). The village itself keeps its old footprint (z -53..53).
layout={'bounds':[-68,68,-53,118], 'buildings':[], 'walls':[], 'props':[], 'stations':{}, 'belts':[], 'race':[[-18,10],[-52,-3],[-34,-42],[0,-43],[34,-42],[53,0],[36,39],[0,42]], 'trees':[], 'lamps':[]}
def wall(x,z,w,d,h=5.8,col='#b67857'):
 layout['walls'].append([x,z,w,d,h,col])
def prop(x,z,w,d,h,col,kind='crate'):
 layout['props'].append([x,z,w,d,h,col,kind])
def station(k,x,z,r,n): layout['stations'][k]=[x,z,r,n]
for k,x,col in [('bakery',-34,'#b77754'),('factory',34,'#478e82')]:
 z=-25; w=24;d=24;h=5.8
 layout['buildings'].append([k,x,z,w,d,h,col,True]);wall(x,z-12,w,.6,h,col)
 wall(x-12,z,.6,d,h,col);wall(x+12,z,.6,d,h,col)
 # Two front wall segments, central five-metre doorway.
 for q in [-1,1]:wall(x+q*7.25,z+12,9.5,.6,h,col)
# rc.18: two of the village houses are walkable rooms (flag 'room' instead of False): the
# Wichtelstube (lodgeWest) and the Café Zuckerstern (lodgeEast). Their walls are 0.4 m segments
# with a 2.4 m doorway in the middle of the front (+z); public/rooms.js uses the same numbers.
ROOMS={'lodgeWest':'stube','lodgeEast':'cafe'};ROOM_WALL=.4;ROOM_DOOR=2.4
def room_walls(x,z,w,d):
 t=ROOM_WALL;side=(w-ROOM_DOOR)/2
 return [[x,z-d/2+t/2,w,t],[x-w/2+t/2,z,t,d-2*t],[x+w/2-t/2,z,t,d-2*t],[x-w/2+side/2,z+d/2-t/2,side,t],[x+w/2-side/2,z+d/2-t/2,side,t]]
for k,x,z,w,d,h,col in [('marketWest',-42,14,10,7,4.4,'#a86754'),('marketEast',44,11,10,7,4.4,'#a07b8a'),('lodgeWest',-15,-37,10,9,5,'#b68b65'),('lodgeEast',15,-37,10,9,5,'#b4785b'),('forestHut',-52,38,10,9,4.8,'#a67257'),('northHut',55,-42,10,8,4.6,'#557c77')]:
 if k in ROOMS:
  layout['buildings'].append([k,x,z,w,d,h,col,'room'])
  for wx,wz,ww,dd in room_walls(x,z,w,d):wall(round(wx,3),round(wz,3),round(ww,3),round(dd,3),h,col)
 else:layout['buildings'].append([k,x,z,w,d,h,col,False]);wall(x,z,w,d,h,col)
# Factory (rc.13 workshop): two walk-around conveyor lanes bring four kinds of toys, some of
# them broken. A repair bench between the belts, three packing tables with red, green
# and blue paper (the prop colour is the paper), three sorting bays by colour.
for i,z in enumerate([-29,-21]):
 layout['belts'].append([i,34,z,16,1.6]);prop(34,z,16,1.6,1.05,'#344e5b','belt')
for x,z,c in [(25,-34,'#d64c55'),(34,-35.6,'#3f9d6f'),(43,-34,'#4a86d1')]:prop(x,z,2,2,1.5,c,'wrapper')
station('wrap_red',28,-34,2.1,'Rotes Papier');station('wrap_green',34,-33.2,2.1,'Grünes Papier');station('wrap_blue',40,-34,2.1,'Blaues Papier')
for x,c in [(26,'red'),(34,'green'),(42,'blue')]:station('delivery_'+c,x,-16,1.7,{'red':'Rote Lieferung','green':'Grüne Lieferung','blue':'Blaue Lieferung'}[c])
# The repair bench stands between the belts and can be used from both sides.
prop(34,-25,3.2,1.2,1,'#8c6a4f','workbench');station('repair',34,-26.9,1.6,'Werkbank');station('repair2',34,-23.1,1.6,'Werkbank')
# Bakery (rc.13 Backstube): two doughs by the west wall, a cutting table with three cutters
# in the middle, three ovens along the back wall, icing and sprinkles by the east wall and
# two counters beside the door. Recipe numbers live in layout['bakery'].
prop(-44.4,-25,2,7.5,1.1,'#b7814b','ingredients');station('flour',-41.6,-27.6,2.1,'Butterteig');station('spice',-41.6,-22.4,2.1,'Lebkuchenteig')
prop(-34,-26,4.6,1.6,1,'#a77c51','cutter')
station('cut_star',-37.9,-26,1.7,'Stern-Ausstecher');station('cut_heart',-34,-23.4,1.7,'Herz-Ausstecher');station('cut_tree',-30.1,-26,1.7,'Tannen-Ausstecher')
for i,x in enumerate([-42,-34,-26]):prop(x,-35.2,3.8,2,1.5,'#915e4d','oven');station('oven' if i==0 else f'oven{i+1}',x,-32.3,2.1,f'Ofen {i+1}')
prop(-23.6,-25,2,7.5,1.1,'#c98f9b','decor');station('icing',-26.4,-27.6,2.1,'Zuckerguss');station('sprinkles',-26.4,-22.4,2.1,'Streusel')
for k,x,n in [('cookies',-41,'Abgabe West'),('cookies2',-27,'Abgabe Ost')]:prop(x,-14.6,5,1.4,1.1,'#a77c51','counter');station(k,x,-17.2,2.1,n)
# Bake times in seconds after the tray goes in: from `pale` it can come out (light), from
# `golden` it is perfect, from `burnt` it is burnt. Points per cookie by quality, +decorated
# with a topping, + order bonus (golden/pale) for a cookie that matches an open order.
layout['bakery']={'doughs':['butter','ginger'],'shapes':['star','heart','tree'],'toppings':['icing','sprinkles'],
 'cut':.6,'decorate':.6,'pale':4,'golden':6.5,'burnt':11,'trays':2,'orders':3,'perPlayers':12,'maxOrders':8,
 'points':{'pale':8,'golden':15,'burnt':3},'decorated':5,'order':20,'orderPale':10}
# Toys on the belts: kind and a `broken` share. A broken toy is fixed at a bench first
# (`repair` seconds, `fixed` points). Packing takes `wrap` seconds; a gift in the right bay
# brings `points`, a gift that matches an open wish (kind and paper) `wish` more.
layout['factory']={'kinds':['teddy','train','robot','rocket'],'papers':{'wrap_red':'red','wrap_green':'green','wrap_blue':'blue'},
 'broken':.15,'repair':1.5,'wrap':1.5,'points':25,'wish':15,'fixed':5,'wishes':3,'perPlayers':12,'maxWishes':8}
# rc.14 Lichterbaum: the whole room lights the tree in `stages` steps of `stage + perPlayer
# · online` ornaments; everyone who helped gets `stageBonus`. After the last stage a top
# star appears far out (`starRing`); bringing it to the tree is worth `star`. Rarer
# ornaments lie farther out (`ring`: minimum distance from the tree per colour).
layout['treefest']={'stage':6,'perPlayer':2,'stages':3,'stageBonus':15,'ring':{'red':17,'blue':25,'gold':40},'outer':63,
 'star':50,'starRing':[40,63],'reach':2.2}
# rc.14 Schneeballkönig: pop-up targets around the plaza (wooden elves, rarely golden),
# `targets + online // perPlayers` of them (at most `maxTargets`), each standing `life`
# seconds; a hit one comes back after `respawn` seconds elsewhere. The player with the most
# discipline points (at least `king`) wears the crown; a hit on the king brings `kingBonus`.
layout['snowfight']={'hit':10,'targets':4,'perPlayers':4,'maxTargets':16,'life':9,'respawn':1.5,'points':{'elf':5,'gold':15},'gold':.15,
 'radius':.75,'height':1.75,'ring':[8,26],'gap':3,'king':30,'kingBonus':15}
# rc.18 Schneeballschlacht 2.0: power-ups on the snow (Riesenschneeball: two heavy balls that push
# harder and score more; Dreifachwurf: five throws as a fan of three; Schutzmütze: catches two
# hits) and, when teams play, the castle on the plaza (König der Burg): every second the team with
# the most elves inside the ring scores `points` for each of them.
layout['snowfight']['powerups']={'kinds':['giant','triple','hat'],'max':3,'every':6,'life':14,'reach':1.2,'hold':20,
 'charges':{'giant':2,'triple':5,'hat':2},'giantRadius':1.3,'giantBonus':5,'giantPush':2.2,'giantSpeed':18}
layout['snowfight']['castle']={'pos':[0,13],'radius':3.4,'points':3,'every':1}
# rc.18 Bonus-Ereignisse: at most one per discipline, somewhere in its middle. Seconds are for
# 5-minute rounds (the server scales them with ROUND_SECONDS). The gifts fall from Santa's
# flight over the plaza (public/santa.js santaFlight); `flight` mirrors its numbers.
layout['bonus']={'chance':.7,'window':[.15,.55],
 'golden':{'seconds':60,'games':['tree','gifts','snowballs','cookies','snowman','ice','race','hunt','treetoss']},
 'storm':{'seconds':25,'wind':5.5,'games':['tree','snowballs','snowman','ice','race','hunt','sleigh','treetoss']},
 'santa':{'games':['tree','gifts','snowballs','cookies','snowman','ice','hunt'],'gifts':[8,16],'perPlayers':4,'gold':.2,
  'points':{'gift':4,'gold':10},'life':30,'reach':1.3,'scatter':4.5,'drop':[4.4,7.6],'fall':1.6},
 'flight':{'seconds':14,'drop':6,'speed':18,'dir':[.94,.34],'z':4,'height':16}}
# rc.15 Eisbahn: snow bollards on the rink (sliding elves and comets bounce off them with
# `bounce`), `comets + online // perComet` comets (at most `maxComets`) gliding over the ice
# at `cometSpeed`, worth `cometPoints` within `cometReach`, back after `cometRespawn` seconds.
# Each catch within `chain` seconds of the last one raises the chain: +`chainStep` per link
# beyond the first, at most `chainMax` links. Bollards [x, z, radius]; only in the contest.
layout['icerink']={'center':[36,34],'radius':12,'star':5,'bounce':.9,
 'bumpers':[[36,34,.9],[40.6,38.6,.75],[31.4,38.6,.75],[31.4,29.4,.75],[40.6,29.4,.75]],
 'comets':1,'perComet':10,'maxComets':4,'cometSpeed':4.5,'cometPoints':20,'cometReach':2.4,'cometRespawn':3,
 'chain':4,'chainStep':2,'chainMax':5}
# rc.15 Schatzkarte: `chests + online // perChest` treasure chests (at most `maxChests`), each
# hidden within `spread` m of a landmark with a German clue. The search circle on the map
# shrinks from zone[0] to zone[1] m over `reveal` seconds, then a light beam marks the chest.
# Opening one within `reach` brings `points`; gold stars stay worth `star`.
layout['treasure']={'chests':1,'perChest':8,'maxChests':5,'points':40,'reach':1.8,'zone':[16,6],'reveal':45,'spread':4.5,'star':10,
 'spots':[[-20,39,'Wo Herr Frost mit seiner Möhrennase Wache hält'],[-50,20,'Gleich beim großen Schneehaufen im Westen'],
  [-52,46,'Hinter der Waldhütte, wo die Tannen dicht stehen'],[55,-48,'Bei der kleinen Hütte ganz im Südosten'],
  [0,-47,'Am Südende der Dorfstraße zwischen den Holzhütten'],[36,49,'Nördlich der Eisbahn, wo die Schlittschuhläufer kreisen'],
  [-34,-44,'Hinter der Backstube, wo es nach Zimt duftet'],[34,-44,'Hinter der Geschenkefabrik, wo die Kisten warten'],
  [-42,6,'Vor dem Markthaus im Westen'],[44,4,'Vor dem Markthaus im Osten'],[58,24,'Zwischen den Tannen am Ostrand des Dorfes'],
  [-58,-22,'Zwischen den Tannen am Westrand des Dorfes'],[0,47,'Am Nordende der Dorfstraße, Richtung Nordwiese'],
  [-30,30,'Westlich von Herrn Frost auf der verschneiten Wiese'],[-62,-36,'In der Südwestecke bei den hohen Tannen']]}
# rc.15 Hürdenlauf: one wooden hurdle per leg of the run, [x, z, running direction (yaw), leg].
# Crossing it in running direction with the feet at least `clear` m high is a clean jump
# (`points`, once per hurdle and lap); lower knocks it over and you stumble for `stumble` s.
# A knocked hurdle stands up again after `reset` seconds. Not solid; only in the race.
def _hurdle(k,f=None,at=None,yaw=None):
 (ax,az),(bx,bz)=layout['race'][k],layout['race'][(k+1)%len(layout['race'])]
 x,z=at if at else (round(ax+(bx-ax)*f,2),round(az+(bz-az)*f,2))
 return [x,z,round(yaw if yaw is not None else math.atan2(bx-ax,bz-az),4),k]
layout['hurdles']={'height':.5,'clear':.3,'width':5,'points':3,'stumble':.6,'reset':2.5,
 'list':[_hurdle(0,.5),_hurdle(1,at=(-50,-30),yaw=math.pi),_hurdle(2,.24),_hurdle(3,.76),
  _hurdle(4,at=(50,-20),yaw=0.),_hurdle(5,at=(53,8),yaw=0.),_hurdle(6,.5),_hurdle(7,.7)]}
# rc.16 Quizshow & Schneeburg. Quiz: the speed bonus shrinks to 0 at `speedUntil` of a question;
# the last question of every quiz round is an estimate on a number line north of the A/B/C fields
# (players stand on their guess, E locks it). Points from the error relative to the scale.
layout['quizshow']={'points':20,'speed':10,'speedUntil':.8,
 'line':{'from':[-12,19.5],'to':[12,19.5],'width':2.4},
 'estimate':{'points':25,'tolerance':.25,'bullseye':.02,'bullseyeBonus':10,'double':True}}
# Snowball fight: four snow forts of five blocks on an arc facing the tree. A block stops snowballs
# below its height, loses a layer per hit and collapses after `hp` hits; E rebuilds it, otherwise it
# rises again after `rebuild` seconds.
def _forts(r=20,arc=2.6,step=.4):
 out=[]
 for f,ang in enumerate((45,135,225,315)):
  a=math.radians(ang);cx,cz=math.sin(a)*r,math.cos(a)*r;face=math.atan2(-cx,-cz)
  for k in range(-2,3):
   b=face+k*step;out.append([round(cx+math.sin(b)*arc,2),round(cz+math.cos(b)*arc,2),round(b,4),f])
 return out
layout['snowforts']={'height':1.05,'radius':.55,'hp':4,'rebuild':15,'build':3,'reach':1.8,'blocks':_forts()}
station('tree',0,0,6.7,'Weihnachtsbaum');prop(0,0,8.2,8.2,2,'#59775e','treebase')
station('snowpile',-48,25,3,'Schnee');station('snowman',-20,34,3.1,'Herr Frost');prop(-20,34,1.8,1.8,3.4,'#eef5ff','snowman')
station('chaos',10,8,2.5,'Geschenkekiste');prop(10,8,1.5,1.5,.95,'#b77a4b')
station('ice',36,34,12,'Eis-Arena')
for x,key in [(-5,'answerA'),(0,'answerB'),(5,'answerC')]:station(key,x,15,2.2,key[-1])
# Market stalls, benches, forest groves and short fences create actual routes.
for x,z in [(-23,17),(23,11),(-52,-12),(53,18),(-10,30),(10,32)]:prop(x,z,3.2,1.8,1.2,'#a36b4d','stall')
for x,z in [(-15,8),(15,8),(-15,-8),(15,-8),(-54,5),(54,-5),(-8,24),(8,24),(-45,40),(50,39),(-50,-37),(50,-37)]:
 layout['lamps'].append([x,z]);prop(x,z,.55,.55,3.8,'#35445c','lamp')
for x,z,w,d in [(-44,32,12,.36),(-33,42,.36,9),(47,25,.36,8),(-7,-28,7,.36),(7,-28,7,.36),(-59,0,.36,9),(59,0,.36,9)]:prop(x,z,w,d,1.15,'#997454','fence')
for i,(x,z) in enumerate([(-59,-43),(-58,-29),(-59,17),(-62,32),(-61,46),(-38,47),(-28,46),(-14,47),(15,46),(26,48),(54,46),(61,34),(61,14),(61,-15),(59,-30),(48,-48),(25,-48),(-25,-48),(-47,-48),(-49,-21),(-18,24),(18,24),(-49,18),(48,1),(-53,30),(53,29)]):
 size=round(.85+(i%4)*.16,2);layout['trees'].append([x,z,size]);prop(x,z,1.6*size,1.6*size,3.5*size,'#33735b','pine')
# A few low benches, placed away from the doorways and objective pads.
for x,z in [(-10,11),(10,11),(-29,21),(29,13),(-24,-4),(24,-4)]:prop(x,z,2.2,.9,.8,'#9b7355','bench')
# Hidden golden bells (rc.8): small secrets behind houses, by the snowman and one high
# above a bench (jump or stand on the bench). [x, z, height of the bell].
layout['bells']=[[-52,32.2,1.05],[55,-47.3,1.05],[-15,-42.8,1.05],[34,-38.4,1.05],[-20,36.3,1.05],[-42,9.2,1.05],[52,45,1.05],[-24,-4,2.35]]
# rc.11 Nordwiese. Sleigh track: a stadium oval (two straights, two half circles) around
# center, driven counter-clockwise seen from above (south straight towards +x). Distances
# along the centre line start at the west end of the south straight. Gate 0 is the
# start/finish line; the start grid lies behind it. Nothing on the track is solid.
layout['track']={'center':[0,85.5],'half':34,'radius':21,'width':6.5,'gates':16,'finish':44,'laps':8,
 'boosts':[[16,-2.6],[28,2.6],[150,2.6],[162,-2.6]],'grid':{'columns':7,'spacing':1.8,'rows':2.6},
 # Sleigh handling: cruise/sprint speed (m/s), deep snow off the track, boost pads, grip
 # (how fast the velocity follows the input) and the start countdown in seconds.
 'speed':13,'sprint':16,'offtrack':.55,'boost':1.4,'boostSeconds':1.4,'boostRadius':1.7,'grip':1.9,'countdown':3}
# Tree toss: throw from behind the line towards +x across the track's infield; the
# distance counts from the line, landing outside the field band counts nothing.
# Power swings 0..1..0 while the throw button is held (cycle seconds); distance in metres
# = base + reach*power^1.5, times runup when sprinting into the throw.
layout['toss']={'line':-30,'field':[72,99],'markers':[10,20,30,40,50],'cycle':1.6,'base':8,'reach':34,'runup':1.12}
for i,z in enumerate([79,85.5,92]):
 prop(-42.8,z,1.6,3,1,'#7a5a43','firpile');station(f'firpile{i+1}',-40.6,z,2.2,'Tannenstapel')
# Santa's corner beside the start/finish line: he hands out gifts in free phases.
# He is not solid; his parked sleigh and reindeer are.
layout['santa']=[10,55.8,3.1416]
prop(19.5,55.4,3.4,1.9,1.3,'#b8333d','sleigh');prop(25.2,55.4,5,1.6,1.5,'#8b5a3c','reindeer')
# rc.12 award ceremony: a three-step podium south of the tree, the tree as its backdrop.
# Steps [place, x, z, top]; the audience stands further south and looks north, so 2nd place
# (+x) is on their left and 3rd on their right. Santa stands beside 3rd place.
# The steps are low enough to jump onto (like the benches) and stay all game long.
layout['podium']={'steps':[[1,0,-8.6,.9],[2,1.6,-8.6,.65],[3,-1.6,-8.6,.45]],'size':1.6,'santa':[-3.75,-8.9,3.1416],
 'audience':{'z':-12.6,'row':-1.5,'columns':15,'spacing':1.15}}
for place,x,z,top in layout['podium']['steps']:prop(x,z,1.6,1.6,top,{1:'#f2c14e',2:'#c9d3dc',3:'#d08a52'}[place],'podium')
# Cleared paths (no deep snow on them). engine.js draws them, the snowman game checks them.
layout['paths']=[[0,-8,118,6],[0,-25,7,51],[0,26,7,52],[0,23,113,6],[-34,-9,6,12],[34,-9,6,12],[-52,15,5,45],[53,15,5,45],[0,55,7,6]]
# rc.12 snowman: roll a ball through deep snow (r^2 grows linearly with the distance),
# stack three balls (each at least `step` smaller) on a base of at least `base`, decorate
# it at the big snowman (Herr Frost). No growth on the plaza, the paths, the ice or indoors.
layout['snowman']={'start':.3,'pile':.45,'grow':.012,'max':1.1,'min':.4,'base':.7,'step':.1,'reach':1.5,'gap':2.4,
 'limit':80,'slow':.35,'plaza':12.5,'ice':[36,34,12.5],'points':40,'done':15,'giant':.95,'giantPoints':10,'deco':5}
# rc.17 Rodelhang: a snowy hill in the east infield of the sleigh track, for the free phases.
# Height profile (public/rodel.js and server.py use the same formula): a plateau at the top
# (`top` is its west edge), a cosine slope `length` metres down towards -x, a short steep back
# and soft flanks `side` metres wide beside the full `width`. Only drawing and the sleds use the
# height; positions stay ground-relative for everything else. Sleds come from the racks (E):
# `speed`/`sprint` on snow, times `path` on cleared paths; `pull` turns the slope into downhill
# speed; `grip` is how fast the velocity follows the input (like the race sleighs).
# The whole footprint (x 24 to 45.4, z 78.8 to 92.2) stays inside the track's edge posts (radius
# 14.15 around the east curve's centre, 13.3 with a margin) and east of the toss field's end (x 23).
layout['sledding']={'hill':{'top':[40,85.5],'height':3.6,'length':16,'plateau':3,'back':2.4,'width':9,'side':2.2},
 'racks':[[41.7,89],[25.5,77.6],[-7,52.5],[-17,3]],'reach':2.2,'speed':7.5,'sprint':9.5,'path':.6,'pull':30,'grip':1.6}
# Four pines frame the hill; they stand beside the run, off the track and the toss field.
for x,z,size in [(27.5,74.8,1.17),(31,96,1.01),(38,75.8,.85),(24.5,96.2,1.33)]:
 layout['trees'].append([x,z,size]);prop(x,z,1.6*size,1.6*size,3.5*size,'#33735b','pine')
# rc.18 room furniture (appended last, so the older prop indices and bench seats stay the same).
# Wichtelstube: a fireplace on the back wall, two benches facing it ('benchSouth': the sitters look
# towards -z), a low table and a small tree in the front corner.
prop(-15,-40.45,2.8,1.3,1.7,'#8d8f99','fireplace')
for x in (-17,-13):prop(x,-37.6,2.2,.9,.8,'#8a5a3c','benchSouth')
prop(-18.55,-34.6,1.2,1.2,.75,'#8a5a3c','table');prop(-11.5,-34.05,1.1,1.1,2.2,'#2f6b45','roomtree')
# Café Zuckerstern: a counter with a cake display on the back wall, two benches with a table in
# front of each and a small tree. Like a market stall (lobby and preparation), [E] at the counter
# pours a hot cocoa and the Stube's table offers gingerbread (`treats`: footprint and treat).
prop(15,-40.35,4.6,1.1,1.1,'#7a4a33','cafecounter')
for x in (12.2,17.8):prop(x,-37.9,2.2,.9,.8,'#8a5a3c','bench');prop(x,-35.45,1.6,.9,.78,'#a0704c','cafetable')
prop(19.0,-34.05,1.1,1.1,2.2,'#2f6b45','roomtree')
layout['rooms']={'wall':ROOM_WALL,'door':ROOM_DOOR,'kinds':ROOMS,'treats':[[15,-40.35,4.6,1.1,'cocoa'],[-18.55,-34.6,1.2,1.2,'gingerbread']]}
# rc.18 Wegweiser: signposts beside the main crossings, each with arrow boards from the top down:
# [label, dx, dz] (dx, dz: the direction the arrow points; +z is north towards the Nordwiese).
SIGNS=[(4.6,-29,[('Wichtelstube',-1,0),('Café Zuckerstern',1,0),('Dorfplatz',0,1)]),
 (14,-13.5,[('Werkstatt',1,0),('Backstube',-1,0),('Dorfplatz',-.7,.7)]),
 (5.2,29,[('Nordwiese',0,1),('Eisbahn',1,0),('Weihnachtsmarkt',-1,0),('Dorfplatz',0,-1)]),
 (5.2,49,[('Nordwiese',0,1),('Rodelhang',.7,.7),('Dorfplatz',0,-1)])]
for x,z,_ in SIGNS:prop(x,z,.36,.36,3.2,'#6b4a33','signpost')
layout['signs']=[[x,z,[[label,dx,dz] for label,dx,dz in boards]] for x,z,boards in SIGNS]
# rc.18 Party-Gaudi: a snowball cannon on the plaza ([E] fires a volley in lobby and preparation),
# slippery ice patches on the paths ([x, z, rx, rz] ellipses; running elves may slip), the
# Doppelsitzer (hop on behind a sledding elf) and the group dance (same emote close together).
prop(-9,4,1.4,1.4,1.1,'#5a6170','cannon')
layout['gaudi']={'cannon':{'pos':[-9,4],'reach':2.4,'cooldown':6,'balls':7,'spread':.55,'speed':24,'life':2.2,'height':1.45},
 'ice':[[0,-19,1.7,2.4],[-25,-8,2.6,1.6],[25,-8,2.6,1.6],[-52,24,1.6,2.6],[53,26,1.6,2.6]],
 'slip':{'speed':6.5,'chance':.9,'knock':.9,'grip':2.2},
 'ride':{'reach':2.0,'back':.6,'front':.24},'dance':{'radius':5,'min':3,'cooldown':8}}
layout['obstacles']=[[x,z,w/2,d/2] for x,z,w,d,*_ in layout['walls']+layout['props']]
text=json.dumps(layout,ensure_ascii=False,separators=(',',':'))
(ROOT/'public/world-layout.json').write_text(text+'\n',encoding='utf-8')
(ROOT/'public/world-layout.js').write_text('// Generated by scripts/make_world.py; edit that script, not this file.\nexport const WORLD='+text+';\nexport const OBSTACLES=WORLD.obstacles;\nexport const STATIONS=WORLD.stations;\nexport const BOUNDS=WORLD.bounds;\nexport const inside=(x,z,b,margin=0)=>Math.abs(x-b[1])<b[3]/2+margin&&Math.abs(z-b[2])<b[4]/2+margin;\n',encoding='utf-8')
