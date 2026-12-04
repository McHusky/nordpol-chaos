// rc.13 Backstube & Werkstatt: names, next steps and models for the bakery and the factory.
// Everything here only explains or draws. The server (server.py) decides with the same
// numbers from world-layout.json (scripts/make_world.py).
import {WORLD,STATIONS} from './world-layout.js';

export const BAKERY=WORLD.bakery,FACTORY=WORLD.factory;
export const OVENS=Object.freeze(['oven','oven2','oven3']);
export const DOUGHS=Object.freeze({flour:'butter',spice:'ginger'});
export const CUTTERS=Object.freeze({cut_star:'star',cut_heart:'heart',cut_tree:'tree'});
export const TOPPINGS=Object.freeze(['icing','sprinkles']);
export const COUNTERS=Object.freeze(['cookies','cookies2']);
export const REPAIRS=Object.freeze(['repair','repair2']);
export const PAPERS=Object.freeze({...FACTORY.papers});
export const BAKERY_STATIONS=Object.freeze([...Object.keys(DOUGHS),...Object.keys(CUTTERS),...OVENS,...TOPPINGS,...COUNTERS]);
export const FACTORY_STATIONS=Object.freeze([...Object.keys(PAPERS),...REPAIRS,'delivery_red','delivery_green','delivery_blue']);
const NAMES=Object.freeze({butter:'Butter',ginger:'Lebkuchen',star:'Stern',heart:'Herz',tree:'Tanne',teddy:'Teddy',train:'Eisenbahn',robot:'Roboter',rocket:'Rakete',
 red:'Rot',green:'Grün',blue:'Blau',pale:'hell',golden:'goldbraun',burnt:'verbrannt'});
export const ICONS=Object.freeze({star:'⭐',heart:'❤️',tree:'🎄',teddy:'🧸',train:'🚂',robot:'🤖',rocket:'🚀',red:'🟥',green:'🟩',blue:'🟦'});
const TOPPING_NAMES=Object.freeze({icing:'Zuckerguss',sprinkles:'Streusel'});
const PAPER_NAMES=Object.freeze({red:'rotes',green:'grünes',blue:'blaues'});
const fmt=s=>s.toFixed(1).replace('.',',');

// Items are plain strings on the wire: dough-<dough>[-<shape>], cookie-<dough>-<shape>-<quality>[-<topping>],
// toy-<kind>[-broken], gift-<paper>-<kind>.
export function parseItem(item){const p=String(item||'').split('-');
 if(p[0]==='dough'&&BAKERY.doughs.includes(p[1])&&p.length<=3)return {kind:'dough',dough:p[1],shape:p[2]||''};
 if(p[0]==='cookie'&&p.length>=4&&p.length<=5)return {kind:'cookie',dough:p[1],shape:p[2],quality:p[3],topping:p[4]||''};
 if(p[0]==='toy'&&FACTORY.kinds.includes(p[1]))return {kind:'toy',toy:p[1],broken:p[2]==='broken'};
 if(p[0]==='gift'&&p.length===3&&FACTORY.kinds.includes(p[2]))return {kind:'gift',paper:p[1],toy:p[2]};
 return null;}
export function recipeName(dough,shape,topping=''){return `${NAMES[dough]}-${NAMES[shape]}`+(topping?` mit ${topping==='icing'?'Zuckerguss':'Streuseln'}`:'');}
export function wishName(kind,paper){return `${NAMES[kind]} in ${NAMES[paper]}`;}
export function orderName(order){const o=order.slice(1);return o.length===3?`${ICONS[o[1]]} ${recipeName(...o)}`:`${ICONS[o[0]]} ${wishName(...o)}`;}
export function workshopItemName(item){const q=parseItem(item);if(!q)return null;
 if(q.kind==='dough')return NAMES[q.dough]+'teig'+(q.shape?' · '+NAMES[q.shape]+' ausgestochen':'');
 if(q.kind==='cookie')return `Plätzchen · ${recipeName(q.dough,q.shape,q.topping)} · ${NAMES[q.quality]}`;
 if(q.kind==='toy')return `${ICONS[q.toy]} ${NAMES[q.toy]}`+(q.broken?' · kaputt':'');
 return `Geschenk · ${NAMES[q.toy]} in ${NAMES[q.paper]}`;}

// Bake deadlines from the moment the tray went in (same comparisons as Room.tray_quality).
export function trayQuality(age){return age<BAKERY.pale?'':age<BAKERY.golden?'pale':age<BAKERY.burnt?'golden':'burnt';}
export function trayNext(age){return age<BAKERY.pale?BAKERY.pale-age:age<BAKERY.golden?BAKERY.golden-age:age<BAKERY.burnt?BAKERY.burnt-age:0;}
// Own trays from the snapshot's progress: [oven index, dough index, shape index, seconds].
export function ownTrays(progress){return (Array.isArray(progress)?progress:[]).filter(Array.isArray).map(([o,d,s,age])=>({oven:OVENS[o],dough:BAKERY.doughs[d],shape:BAKERY.shapes[s],age,quality:trayQuality(age)}));}
export function cookiePoints(q,orders=[]){const base=BAKERY.points[q.quality]+(q.topping?BAKERY.decorated:0),o=matchingOrder(q,orders);return base+(o?(q.quality==='golden'?BAKERY.order:BAKERY.orderPale):0);}
// The open order a held cookie or gift would fulfil (oldest first, as on the server).
export function matchingOrder(q,orders=[]){if(!q)return null;
 if(q.kind==='cookie'&&q.quality!=='burnt')return orders.find(o=>o.length===4&&o[1]===q.dough&&o[2]===q.shape&&o[3]===q.topping)||null;
 if(q.kind==='gift')return orders.find(o=>o.length===3&&o[1]===q.toy&&o[2]===q.paper)||null;
 return null;}
// The open order a half-finished item is heading for: same dough (and shape, if cut).
function plannedOrder(q,orders){return orders.find(o=>o.length===4&&o[1]===q.dough&&(!q.shape||o[2]===q.shape)&&(q.kind!=='cookie'||o[3]===q.topping||!q.topping))||null;}
const nearest=(keys,x,z)=>keys.reduce((b,k)=>!b||Math.hypot(STATIONS[k][0]-x,STATIONS[k][1]-z)<Math.hypot(STATIONS[b][0]-x,STATIONS[b][1]-z)?k:b,null);
const inReach=(k,x,z)=>Math.hypot(STATIONS[k][0]-x,STATIONS[k][1]-z)<STATIONS[k][2]-.05;
export const reachable=(keys,x,z)=>keys.find(k=>inReach(k,x,z))||null;

// Next station for the bakery: the step that moves the held item (or a ready tray) on.
export function bakeryTarget(item,trays,orders,x,z){const q=parseItem(item);
 if(!q){const ready=trays.find(t=>t.quality==='golden'||t.quality==='burnt')||(trays.length>=BAKERY.trays?[...trays].sort((a,b)=>b.age-a.age)[0]:null);if(ready)return ready.oven;
  const o=orders.find(o=>o.length===4);return o?Object.keys(DOUGHS).find(k=>DOUGHS[k]===o[1]):nearest(Object.keys(DOUGHS),x,z);}
 if(q.kind==='dough'){if(q.shape)return nearest(OVENS,x,z);const o=plannedOrder(q,orders);return Object.keys(CUTTERS).find(k=>CUTTERS[k]===(o?o[2]:'star'));}
 if(q.kind==='cookie'){const o=!q.topping&&q.quality!=='burnt'&&!matchingOrder(q,orders)?orders.find(o=>o.length===4&&o[1]===q.dough&&o[2]===q.shape&&o[3]):null;return o?o[3]:nearest(COUNTERS,x,z);}
 return null;}
// Next station for the factory (null: go to the belt).
export function factoryTarget(item,orders,x,z){const q=parseItem(item);if(!q)return null;
 if(q.kind==='toy'){if(q.broken)return nearest(REPAIRS,x,z);const w=orders.find(o=>o.length===3&&o[1]===q.toy);return w?Object.keys(PAPERS).find(k=>PAPERS[k]===w[2]):nearest(Object.keys(PAPERS),x,z);}
 if(q.kind==='gift')return 'delivery_'+q.paper;
 return null;}

// Step-by-step hints (the short tutorial). go(key) gives "direction name · distance".
export function bakeryHint(item,ctx,go){const {x,z,trays=[],orders=[]}=ctx,q=parseItem(item),at=k=>inReach(k,x,z),here=reachable(BAKERY_STATIONS,x,z);
 if(!q){const oven=OVENS.includes(here)?here:null,mine=oven?trays.filter(t=>t.oven===oven).sort((a,b)=>b.age-a.age)[0]:null;
  if(mine){if(!mine.quality)return `🔥 Backt noch … ${fmt(trayNext(mine.age))} s bis hell`;if(mine.quality==='pale')return `[ E ] Herausnehmen (noch hell) · in ${fmt(trayNext(mine.age))} s goldbraun`;return mine.quality==='golden'?'[ E ] Blech herausnehmen · goldbraun! 🔔':'[ E ] Herausnehmen · leider verbrannt';}
  if(DOUGHS[here])return `[ E ] ${NAMES[DOUGHS[here]]}teig nehmen`;
  const ready=trays.find(t=>t.quality==='golden'||t.quality==='burnt');if(ready)return `🔔 Dein Blech ist ${ready.quality==='golden'?'goldbraun':'verbrannt'} · `+go(ready.oven);
  if(trays.length>=BAKERY.trays){const t=[...trays].sort((a,b)=>b.age-a.age)[0];return `Zwei Bleche im Ofen · ${t.quality?'jetzt herausnehmen':'noch '+fmt(trayNext(t.age))+' s'} · `+go(t.oven);}
  return 'Schritt 1 · Teig holen · '+go(bakeryTarget('',trays,orders,x,z));}
 if(q.kind==='dough'&&!q.shape){if(CUTTERS[here])return `[ E ] ${NAMES[CUTTERS[here]]} ausstechen (${fmt(BAKERY.cut)} s)`;return (OVENS.includes(here)?'Erst ausstechen! · ':'Schritt 2 · Ausstechen · ')+go(bakeryTarget(item,trays,orders,x,z));}
 if(q.kind==='dough'){if(OVENS.includes(here))return trays.length<BAKERY.trays?'[ E ] Blech in den Ofen':'Höchstens zwei Bleche gleichzeitig · erst eins herausnehmen';return 'Schritt 3 · Ab in den Ofen · '+go(bakeryTarget(item,trays,orders,x,z));}
 if(q.kind==='cookie'){const order=matchingOrder(q,orders),pts=cookiePoints(q,orders);
  if(COUNTERS.includes(here))return `[ E ] Abgeben · ${pts} P.`+(order?' · erfüllt eine Bestellung! 🧾':'');
  if(TOPPINGS.includes(here)){if(q.quality==='burnt')return 'Verbrannt · trotzdem abgeben ('+pts+' P.) · '+go(nearest(COUNTERS,x,z));if(!q.topping)return `[ E ] Verzieren · ${TOPPING_NAMES[here]} (${fmt(BAKERY.decorate)} s, +${BAKERY.decorated})`;}
  const target=bakeryTarget(item,trays,orders,x,z);return (TOPPINGS.includes(target)?`Schritt 4 · ${TOPPING_NAMES[target]} für die Bestellung · `:'Schritt 4 · Abgeben'+(order?' · passt zur Bestellung':'')+' · ')+go(target);}
 return '';}
export function factoryHint(item,ctx,go){const {x,z,orders=[]}=ctx,q=parseItem(item),here=reachable(FACTORY_STATIONS,x,z);if(!q)return '';
 if(q.kind==='toy'&&q.broken){if(REPAIRS.includes(here))return `[ E ] Reparieren (${fmt(FACTORY.repair)} s, +${FACTORY.fixed} P.)`;return (PAPERS[here]?'Kaputt! Erst zur Werkbank · ':'🔧 Kaputt · zur Werkbank · ')+go(factoryTarget(item,orders,x,z));}
 if(q.kind==='toy'){const wish=orders.find(o=>o.length===3&&o[1]===q.toy);if(PAPERS[here])return `[ E ] In ${PAPER_NAMES[PAPERS[here]]} Papier packen (${fmt(FACTORY.wrap)} s)`+(wish&&wish[2]===PAPERS[here]?' · passt zum Wunsch! 📜':'');
  return (wish?`Wunsch: ${wishName(wish[1],wish[2])} · `:'Verpacken · ')+go(factoryTarget(item,orders,x,z));}
 if(q.kind==='gift'){const right='delivery_'+q.paper,wish=matchingOrder(q,orders);if(here===right)return `[ E ] Abliefern · ${FACTORY.points+(wish?FACTORY.wish:0)} P.`+(wish?' · Wunsch erfüllt! 📜':'');return (here&&here.startsWith('delivery_')?'Falsche Farbe · ':'Abliefern · ')+go(right);}
 return '';}
// HUD lines: open orders (✓ = the held item fits) and own trays.
export function bakeryPanel(orders,trays,item){const q=parseItem(item),fit=matchingOrder(q,orders);
 const lines=['🧾 Bestellungen: '+(orders.filter(o=>o.length===4).map(o=>(o===fit?'✓ ':'')+orderName(o)).join(' · ')||'–')];
 if(trays.length)lines.push('🔥 '+trays.map(t=>`Ofen ${OVENS.indexOf(t.oven)+1}: ${recipeName(t.dough,t.shape)} · `+(t.quality==='golden'?'goldbraun! 🔔':t.quality==='burnt'?'verbrannt':t.quality==='pale'?`hell (${fmt(trayNext(t.age))} s)`:`${fmt(trayNext(t.age))} s`)).join(' · '));
 else lines.push(`Teig → Ausstechen → Ofen (goldbraun ab ${fmt(BAKERY.golden)} s, verbrannt ab ${fmt(BAKERY.burnt)} s) → Verzieren → Abgabe`);
 return lines.join('\n');}
export function factoryPanel(orders,item){const q=parseItem(item),fit=matchingOrder(q,orders);
 return ['📜 Wunschzettel: '+(orders.filter(o=>o.length===3).map(o=>(o===fit?'✓ ':'')+orderName(o)).join(' · ')||'–'),
  `Fließband → (kaputt? Werkbank +${FACTORY.fixed}) → Papier wählen → Lieferung in Papierfarbe · ${FACTORY.points} P., Wunsch +${FACTORY.wish}`].join('\n');}

// ---------------------------------------------------------------- models
const DOUGH_COLORS=Object.freeze({butter:{raw:'#f2dcae',pale:'#efcf8f',golden:'#d9a053',burnt:'#4e3324'},ginger:{raw:'#b98256',pale:'#a8714a',golden:'#7f4c2a',burnt:'#33221a'}});
export const PAPER_COLORS=Object.freeze({red:'#d84c52',green:'#399d73',blue:'#438bd5'});
export const SPRINKLES=Object.freeze(['#ff5d73','#5fd3a4','#ffd65a','#6fb6ff']);
// One flat cookie shape lying in the xz plane, the point/top towards +z.
export function cookieShape(m,shape,x,y,z,r,h,c){
 if(shape==='star'){m.cyl(x,y,z,r,r,h,c,3,Math.PI/2);m.cyl(x,y,z,r,r,h,c,3,-Math.PI/2);}
 else if(shape==='heart'){const k=r*.55;for(const q of [-1,1])m.cyl(x+q*k*.62,y,z-k*.35,k,k,h,c,10);m.box(x,y,z+k*.28,k*1.42,h,k*1.42,c,Math.PI/4);}
 else{m.cyl(x,y,z+r*.1,r,r,h,c,3,Math.PI/2);m.box(x,y,z-r*.62,r*.34,h,r*.4,c);}}
// A cookie (or a raw cut-out) with its topping.
export function cookie(m,x,y,z,dough,shape,quality,topping='',r=.085){const c=DOUGH_COLORS[dough]?.[quality||'raw']||'#d9a053',h=.035;
 cookieShape(m,shape,x,y+h/2,z,r,h,c);
 if(topping==='icing')cookieShape(m,shape,x,y+h+.008,z,r*.78,.016,'#fbfbf7');
 else if(topping==='sprinkles')for(let i=0;i<6;i++){const a=i*2.399,d=r*.42*(i%3?.9:.35);m.box(x+Math.cos(a)*d,y+h+.008,z+Math.sin(a)*d,.024,.014,.012,SPRINKLES[i%4],a);}}
// The baking sheet with three cookies, as carried and as it sits in the oven.
export function cookieTray(m,x,y,z,dough,shape,quality,topping=''){m.box(x,y+.015,z,.5,.03,.34,'#7d8590');m.box(x,y+.03,z,.46,.01,.3,'#9aa3ad');
 for(const dx of [-.15,0,.15])cookie(m,x+dx,y+.035,z,dough,shape,quality,topping,.07);}
export function doughBall(m,x,y,z,dough){const c=DOUGH_COLORS[dough]?.raw||'#f2dcae';m.smoothSphere(x,y+.16,z,.2,.15,.18,c,10,6);m.smoothSphere(x+.07,y+.25,z-.03,.08,.06,.07,c,6,4);}
// Four toys with distinct silhouettes; `broken` adds a loose spring and a crooked part.
export function toy(m,x,y,z,kind,broken=false){
 if(kind==='teddy'){const c='#b97a4e';m.sphere(x,y+.28,z,.25,.29,.21,c,8,5);m.sphere(x,y+.64,z,.24,.22,.21,c,8,5);for(const q of [-1,1]){m.sphere(x+q*.17,y+.8,z,.105,.105,.095,c,7,4);m.sphere(x+q*.26,y+.32,z,.1,.17,.1,'#e6b68b',7,4);m.sphere(x+q*.12,y+.65,z+.19,.04,.04,.025,'#302b35',5,3);}m.sphere(x,y+.58,z+.19,.09,.07,.07,'#e6b68b',7,4);m.box(x,y+.47,z+.17,.3,.07,.05,'#d84c52');}
 else if(kind==='train'){const c='#399d73';m.box(x,y+.2,z,.79,.25,.46,c);m.box(x+.2,y+.46,z,.27,.39,.39,'#d84c52');m.box(x-.18,y+.4,z,.47,.29,.39,c);m.cyl(x-.34,y+.64,z,.07,.08,.23,'#d5af63',8);for(const q of [-1,1])for(const t of [-1,1])m.sphere(x+q*.25,y+.11,z+t*.24,.12,.12,.055,'#384a53',7,4);}
 else if(kind==='robot'){const c='#438bd5';m.box(x,y+.3,z,.47,.4,.32,c);m.box(x,y+.64,z,.47,.3,.34,'#b1d3e2');m.box(x,y+.85,z,.06,.17,.06,'#d6b66e');m.sphere(x,y+.95,z,.075,.075,.075,'#ff5d73',7,4);for(const q of [-1,1]){m.box(x+q*.3,y+.31,z,.1,.27,.15,c);m.box(x+q*.12,y+.1,z,.12,.19,.19,'#384a53');m.box(x+q*.11,y+.65,z+.18,.08,.07,.025,'#263944');}}
 else{m.cyl(x,y+.42,z,.17,.17,.56,'#f3f0ea',10);m.cyl(x,y+.86,z,.17,0,.32,'#d84c52',10);m.cyl(x,y+.55,z+.17,.07,.07,.02,'#6fb6ff',8);for(let i=0;i<3;i++){const a=i*Math.PI*2/3;m.box(x+Math.cos(a)*.2,y+.2,z+Math.sin(a)*.2,.05,.3,.16,'#d84c52',-a);}m.cyl(x,y+.1,z,.1,.14,.08,'#5a6170',8);}
 if(broken){for(let i=0;i<4;i++)m.box(x+.18+(i%2)*.06,y+.75+i*.07,z+.05,.1,.022,.022,'#9aa3ad',i*.8);m.sphere(x-.16,y+.12,z+.2,.06,.06,.06,'#2b2b30',5,3);}}
export function wrappedGift(m,x,y,z,paper,size=.58){const c=PAPER_COLORS[paper]||PAPER_COLORS.red,r=0;
 m.box(x,y+size*.5,z,size,size,size,c,r);m.box(x,y+size*.5+.01,z,size*.21,size*1.02,size*1.02,'#f8d06d',r);m.box(x,y+size*.5+.02,z,size*1.02,size*1.02,size*.21,'#f8d06d',r);m.box(x,y+size*1.08,z,size*.65,size*.14,size*.3,'#f8d06d',r);}
// Every carried workshop item as [key, build(mesh)]: the renderer builds one batch per key.
export function heldItemKey(item){const q=parseItem(item);if(!q)return null;
 if(q.kind==='gift')return 'gift-'+q.paper;
 if(q.kind==='cookie')return ['cookie',q.dough,q.shape,q.quality,q.topping].filter(Boolean).join('-');
 return item;}
export function workshopItems(){const out=[];
 for(const d of BAKERY.doughs){out.push(['dough-'+d,m=>doughBall(m,0,0,0,d)]);for(const s of BAKERY.shapes){out.push([`dough-${d}-${s}`,m=>cookieTray(m,0,.02,0,d,s,'')]);
  for(const q of ['pale','golden','burnt'])for(const top of ['',...BAKERY.toppings]){if(top&&q==='burnt')continue;out.push([['cookie',d,s,q,top].filter(Boolean).join('-'),m=>cookieTray(m,0,.02,0,d,s,q,top)]);}}}
 for(const k of FACTORY.kinds){out.push(['toy-'+k,m=>toy(m,0,0,0,k)]);out.push([`toy-${k}-broken`,m=>toy(m,0,0,0,k,true)]);}
 for(const c of Object.keys(PAPER_COLORS))out.push(['gift-'+c,m=>wrappedGift(m,0,0,0,c,.52)]);
 return out;}

// Oven glow and smoke from all trays in the snapshot: per oven [trays, burnt trays].
export function ovenLoad(progress){const load=OVENS.map(()=>[0,0]);for(const trays of Object.values(progress||{}))for(const t of ownTrays(trays)){const i=OVENS.indexOf(t.oven);if(i>=0){load[i][0]++;if(t.quality==='burnt')load[i][1]++;}}return load;}
export const OVEN_PROPS=Object.freeze(WORLD.props.filter(p=>p[6]==='oven').map(p=>[p[0],p[1],p[2],p[3],p[4]]));

// Decorative factory crew (no collision, no points): a loader at the start of each belt
// puts the next toy on, a catcher at the end takes the toys that ran off.
export class WorkerCrew{
 constructor(skins=[]){const lanes=WORLD.belts;this.lanes=lanes.map(([lane,x,z,w])=>({lane,start:x-w/2,end:x+w/2,z,last:null,caught:null,caughtAt:-9}));
  this.crew=this.lanes.flatMap((l,i)=>[{lane:i,role:'load',x:l.start-.75,z:l.z,a:Math.PI/2,color:['#3da66d','#4d91db'][i],skin:skins[i*2]},{lane:i,role:'catch',x:l.end+.8,z:l.z,a:-Math.PI/2,color:['#d44e47','#f0af41'][i],skin:skins[i*2+1]}].map(p=>({...p,y:0,hat:'elf',moving:false,emote:'',emoteAge:0,item:''})));}
 update(belt,t){for(const l of this.lanes){const items=belt.filter(q=>q[1]===l.lane);const lead=items.reduce((b,q)=>!b||q[2]>b[2]?q:b,null);
   if(l.last&&(!lead||lead[0]!==l.last[0])&&l.last[2]>l.end-1.6){l.caught=l.last[4];l.caughtAt=t;}l.last=lead;
   l.newest=items.reduce((b,q)=>!b||q[0]>b[0]?q:b,null);}
  for(const p of this.crew){const l=this.lanes[p.lane];
   if(p.role==='load'){const n=l.newest,placing=n&&n[2]-l.start<.9;p.item=placing?'':'toy-'+FACTORY.kinds[((n?n[0]:0)+1)%FACTORY.kinds.length];p.emote='';}
   else p.item=l.caught&&t-l.caughtAt<1.3?'toy-'+l.caught:'';}
  return this.crew;}
}
