// rc.13 Backstube & Werkstatt: item strings, bake deadlines, points, hints, panels, models
// and the factory crew, checked against the rules in server.py (tests/test_rc13.py).
import {test} from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {BAKERY,FACTORY,OVENS,DOUGHS,CUTTERS,TOPPINGS,COUNTERS,REPAIRS,PAPERS,BAKERY_STATIONS,FACTORY_STATIONS,parseItem,recipeName,wishName,orderName,workshopItemName,
 trayQuality,trayNext,ownTrays,cookiePoints,matchingOrder,bakeryTarget,factoryTarget,bakeryHint,factoryHint,bakeryPanel,factoryPanel,heldItemKey,workshopItems,ovenLoad,OVEN_PROPS,WorkerCrew} from '../public/workshop.js';
import {WORLD,STATIONS} from '../public/world-layout.js';
import {Mesh} from '../public/engine.js';
import {blocked} from '../public/motion.js';
import {SFX_PRESETS} from '../public/sfx.js';

const server=readFileSync(new URL('../server.py',import.meta.url),'utf8');
const game=readFileSync(new URL('../public/game.js',import.meta.url),'utf8');
const go=k=>'→ '+k;

// Every item string the server can hand out (server.py bakery_interact, work_done, factory_interact).
function serverItems(){const out=[];
 for(const d of BAKERY.doughs){out.push('dough-'+d);for(const s of BAKERY.shapes){out.push(`dough-${d}-${s}`);
  for(const q of ['pale','golden','burnt'])for(const top of ['',...BAKERY.toppings])if(!(top&&q==='burnt'))out.push(['cookie',d,s,q,top].filter(Boolean).join('-'));}}
 for(const k of FACTORY.kinds){out.push('toy-'+k,`toy-${k}-broken`);for(const c of Object.values(PAPERS))out.push(`gift-${c}-${k}`);}
 return out;}
function unparse(q){
 if(q.kind==='dough')return ['dough',q.dough,q.shape].filter(Boolean).join('-');
 if(q.kind==='cookie')return ['cookie',q.dough,q.shape,q.quality,q.topping].filter(Boolean).join('-');
 if(q.kind==='toy')return 'toy-'+q.toy+(q.broken?'-broken':'');
 return `gift-${q.paper}-${q.toy}`;}

test('station names and numbers are the ones server.py uses',()=>{
 assert.deepEqual(OVENS,['oven','oven2','oven3']);
 for(const line of ["OVENS=('oven','oven2','oven3')","DOUGHS={'flour':'butter','spice':'ginger'}","CUTTERS={'cut_star':'star','cut_heart':'heart','cut_tree':'tree'}",
  "TOPPINGS=tuple(BAKERY['toppings'])","COUNTERS=('cookies','cookies2')","REPAIRS=('repair','repair2')"])assert.ok(server.includes(line),line);
 assert.deepEqual(Object.values(DOUGHS),BAKERY.doughs);assert.deepEqual(Object.values(CUTTERS),BAKERY.shapes);assert.deepEqual(TOPPINGS,BAKERY.toppings);
 assert.deepEqual(Object.values(PAPERS).sort(),['blue','green','red']);
 for(const k of [...BAKERY_STATIONS,...FACTORY_STATIONS])assert.ok(STATIONS[k],k);
 assert.ok(BAKERY.pale<BAKERY.golden&&BAKERY.golden<BAKERY.burnt);
});

test('every workshop station sits inside its building, free and apart from the others',()=>{
 for(const [keys,name] of [[BAKERY_STATIONS,'bakery'],[FACTORY_STATIONS,'factory']]){const b=WORLD.buildings.find(b=>b[0]===name);
  for(const k of keys){const [x,z]=STATIONS[k];assert.ok(Math.abs(x-b[1])<b[3]/2&&Math.abs(z-b[2])<b[4]/2,k);assert.equal(blocked(x,z,0),false,`${k} centre is free`);}
  for(let i=0;i<keys.length;i++)for(const c of keys.slice(i+1)){const [x1,z1,r1]=STATIONS[keys[i]],[x2,z2,r2]=STATIONS[c];assert.ok(Math.hypot(x1-x2,z1-z2)>=r1+r2,`${keys[i]} / ${c}`);}}
 assert.equal(OVEN_PROPS.length,3);
 for(const [i,k] of OVENS.entries()){const [x,z]=STATIONS[k],[px,pz,,d]=OVEN_PROPS[i];assert.equal(x,px);assert.ok(z>pz+d/2,'the oven station is in front of its oven');}
});

test('every server item parses, round-trips and has a held model',()=>{
 const items=serverItems(),keys=new Set(workshopItems().map(([k])=>k));
 assert.equal(items.length,2+6+42+8+12);
 for(const item of items){const q=parseItem(item);assert.ok(q,item);assert.equal(unparse(q),item);assert.ok(keys.has(heldItemKey(item)),`model for ${item}`);assert.ok(workshopItemName(item),item);}
 for(const bad of ['','toy','toy-blue','gift-red','dough-rye','cookie-butter','gift-red-ball','fir','snow'])assert.equal(parseItem(bad),null,bad);
 assert.equal(heldItemKey('fir'),null);
 assert.equal(heldItemKey('gift-blue-robot'),'gift-blue');
});

test('item, order and wish names are German',()=>{
 assert.equal(workshopItemName('dough-ginger'),'Lebkuchenteig');
 assert.equal(workshopItemName('dough-butter-heart'),'Butterteig · Herz ausgestochen');
 assert.equal(workshopItemName('cookie-ginger-star-golden-icing'),'Plätzchen · Lebkuchen-Stern mit Zuckerguss · goldbraun');
 assert.equal(workshopItemName('cookie-butter-tree-burnt'),'Plätzchen · Butter-Tanne · verbrannt');
 assert.equal(workshopItemName('toy-rocket-broken'),'🚀 Rakete · kaputt');
 assert.equal(workshopItemName('gift-green-train'),'Geschenk · Eisenbahn in Grün');
 assert.equal(recipeName('butter','heart','sprinkles'),'Butter-Herz mit Streuseln');
 assert.equal(wishName('robot','blue'),'Roboter in Blau');
 assert.equal(orderName([4,'ginger','tree','']),'🎄 Lebkuchen-Tanne');
 assert.equal(orderName([5,'teddy','red']),'🧸 Teddy in Rot');
});

test('bake deadlines match Room.tray_quality exactly',()=>{
 const b=BAKERY;
 for(const [age,q] of [[0,''],[b.pale-1e-6,''],[b.pale,'pale'],[b.golden-1e-6,'pale'],[b.golden,'golden'],[b.burnt-1e-6,'golden'],[b.burnt,'burnt'],[600,'burnt']])assert.equal(trayQuality(age),q,String(age));
 assert.equal(trayNext(0),b.pale);assert.equal(trayNext(b.pale),b.golden-b.pale);assert.equal(trayNext(b.golden),b.burnt-b.golden);assert.equal(trayNext(b.burnt),0);
 // Server rows: [oven index, dough index, shape index, seconds] (tests/test_rc13.py).
 assert.deepEqual(ownTrays([[2,1,2,5],[0,0,0,3]]),[{oven:'oven3',dough:'ginger',shape:'tree',age:5,quality:'pale'},{oven:'oven',dough:'butter',shape:'star',age:3,quality:''}]);
 assert.deepEqual(ownTrays(undefined),[]);assert.deepEqual(ownTrays([7,'x']),[]);
 assert.deepEqual(ovenLoad({a:[[0,0,0,1],[0,1,1,20]],b:[[2,0,2,12],'skip'],c:null}),[[2,1],[0,0],[1,1]]);
 assert.deepEqual(ovenLoad(null),[[0,0],[0,0],[0,0]]);
});

test('cookie points and orders follow server.py deliver_cookie',()=>{
 const order=[[7,'ginger','tree','icing']];
 assert.equal(cookiePoints(parseItem('cookie-ginger-tree-golden-icing'),order),40);
 assert.equal(cookiePoints(parseItem('cookie-butter-star-pale'),[[1,'butter','star','']]),18);
 assert.equal(cookiePoints(parseItem('cookie-butter-star-burnt'),[[1,'butter','star','']]),3,'burnt never fulfils an order');
 assert.equal(cookiePoints(parseItem('cookie-ginger-tree-golden'),order),15,'without the topping it is another recipe');
 assert.equal(cookiePoints(parseItem('cookie-ginger-tree-golden-icing'),[]),20);
 const two=[[1,'teddy','red'],[2,'butter','star',''],[3,'butter','star','']];
 assert.equal(matchingOrder(parseItem('cookie-butter-star-golden'),two),two[1],'the oldest order counts first');
 assert.equal(matchingOrder(parseItem('gift-red-teddy'),two),two[0]);
 assert.equal(matchingOrder(parseItem('gift-blue-teddy'),two),null);
 assert.equal(matchingOrder(parseItem('toy-teddy'),two),null);
 for(const k of ['order','orderPale','decorated'])assert.match(server,new RegExp(`BAKERY\\['${k}'\\]`));
});

test('the next station leads through the recipe of the oldest fitting order',()=>{
 const orders=[[1,'ginger','heart','sprinkles'],[2,'teddy','blue']];
 assert.equal(bakeryTarget('',[],orders,-34,-20),'spice');
 assert.equal(bakeryTarget('',[],[],-41.6,-23),'spice','no order: the nearest dough');
 assert.equal(bakeryTarget('dough-ginger',[],orders,0,0),'cut_heart');
 assert.equal(bakeryTarget('dough-butter',[],orders,0,0),'cut_star','no order for butter: star');
 assert.equal(bakeryTarget('dough-ginger-heart',[],orders,-27,-30),'oven3');
 assert.equal(bakeryTarget('cookie-ginger-heart-golden',[],orders,0,0),'sprinkles');
 assert.equal(bakeryTarget('cookie-ginger-heart-golden-sprinkles',[],orders,-28,-18),'cookies2');
 assert.equal(bakeryTarget('cookie-ginger-heart-burnt',[],orders,-40,-18),'cookies');
 const trays=ownTrays([[1,0,0,7],[2,0,1,1]]);assert.equal(bakeryTarget('',trays,orders,0,0),'oven2','a golden tray first');
 assert.equal(bakeryTarget('',ownTrays([[0,0,0,1],[2,0,1,2]]),orders,0,0),'oven3','two trays: the oldest one');
 assert.equal(factoryTarget('toy-teddy',orders,0,0),'wrap_blue');
 assert.equal(factoryTarget('toy-train',orders,40,-33),'wrap_blue','no wish: the nearest table');
 assert.equal(factoryTarget('toy-train-broken',orders,34,-22),'repair2');
 assert.equal(factoryTarget('gift-green-robot',orders,0,0),'delivery_green');
 assert.equal(factoryTarget('',orders,0,0),null,'empty hands: the belt');
});

// A point at `d` from the station whose surroundings hold no other station in reach.
function probe(key,d,keys){const [x,z]=STATIONS[key];
 for(let a=0;a<Math.PI*2;a+=Math.PI/36){const p=[x+Math.cos(a)*d,z+Math.sin(a)*d];if(keys.every(k=>k===key||Math.hypot(STATIONS[k][0]-p[0],STATIONS[k][1]-p[1])>=STATIONS[k][2]))return p;}
 throw new Error('no free probe point at '+key);}

test('"[ E ]" only shows inside the server reach (r - 0.05)',()=>{
 const cases=[['flour','','[ E ] Butterteig nehmen'],['cut_heart','dough-ginger','[ E ] Herz ausstechen (0,6 s)'],['oven2','dough-butter-star','[ E ] Blech in den Ofen'],
  ['icing','cookie-butter-star-golden','[ E ] Verzieren · Zuckerguss (0,6 s, +5)'],['cookies','cookie-butter-star-golden','[ E ] Abgeben · 15 P.'],
  ['repair','toy-teddy-broken','[ E ] Reparieren (1,5 s, +5 P.)'],['wrap_blue','toy-robot','[ E ] In blaues Papier packen (1,5 s)'],['delivery_green','gift-green-train','[ E ] Abliefern · 25 P.']];
 for(const [key,item,want] of cases){const bakery=BAKERY_STATIONS.includes(key),keys=bakery?BAKERY_STATIONS:FACTORY_STATIONS,r=STATIONS[key][2];
  const hint=(x,z)=>(bakery?bakeryHint:factoryHint)(item,{x,z,trays:[],orders:[]},go);
  const [ix,iz]=probe(key,r-.06,keys),[ox,oz]=probe(key,r-.04,keys);
  assert.equal(hint(ix,iz),want,key);
  assert.ok(!hint(ox,oz).includes('[ E ]'),`${key}: ${hint(ox,oz)}`);}
});

test('bakery hints walk through the recipe and the ovens',()=>{
 const [x,z]=STATIONS.oven2,orders=[[1,'butter','star','icing']];
 assert.equal(bakeryHint('',{x,z,trays:ownTrays([[1,0,0,1]]),orders},go),'🔥 Backt noch … 3,0 s bis hell');
 assert.equal(bakeryHint('',{x,z,trays:ownTrays([[1,0,0,5]]),orders},go),'[ E ] Herausnehmen (noch hell) · in 1,5 s goldbraun');
 assert.equal(bakeryHint('',{x,z,trays:ownTrays([[1,0,0,7]]),orders},go),'[ E ] Blech herausnehmen · goldbraun! 🔔');
 assert.equal(bakeryHint('',{x,z,trays:ownTrays([[1,0,0,12]]),orders},go),'[ E ] Herausnehmen · leider verbrannt');
 assert.equal(bakeryHint('dough-butter-star',{x,z,trays:ownTrays([[0,0,0,1],[2,0,0,1]]),orders},go),'Höchstens zwei Bleche gleichzeitig · erst eins herausnehmen');
 assert.equal(bakeryHint('dough-butter',{x,z,trays:[],orders},go),'Erst ausstechen! · → cut_star');
 assert.equal(bakeryHint('',{x:0,z:-20,trays:ownTrays([[2,0,0,7]]),orders},go),'🔔 Dein Blech ist goldbraun · → oven3');
 assert.equal(bakeryHint('',{x:0,z:-20,trays:[],orders},go),'Schritt 1 · Teig holen · → flour');
 assert.equal(bakeryHint('cookie-butter-star-golden',{x:0,z:-20,trays:[],orders},go),'Schritt 4 · Zuckerguss für die Bestellung · → icing');
 const [ix,iz]=STATIONS.icing;assert.match(bakeryHint('cookie-butter-star-burnt',{x:ix,z:iz,trays:[],orders},go),/^Verbrannt · trotzdem abgeben \(3 P\.\)/);
 const [cx,cz]=STATIONS.cookies;assert.equal(bakeryHint('cookie-butter-star-golden-icing',{x:cx,z:cz,trays:[],orders},go),'[ E ] Abgeben · 40 P. · erfüllt eine Bestellung! 🧾');
});

test('factory hints send broken toys to the bench and gifts to their paper colour',()=>{
 const orders=[[1,'robot','green']],[wx,wz]=STATIONS.wrap_green,[dx,dz]=STATIONS.delivery_red;
 assert.equal(factoryHint('toy-robot-broken',{x:wx,z:wz,orders},go),'Kaputt! Erst zur Werkbank · → repair');
 assert.equal(factoryHint('toy-robot',{x:wx,z:wz,orders},go),'[ E ] In grünes Papier packen (1,5 s) · passt zum Wunsch! 📜');
 assert.equal(factoryHint('toy-robot',{x:30,z:-25,orders},go),'Wunsch: Roboter in Grün · → wrap_green');
 assert.equal(factoryHint('gift-green-robot',{x:dx,z:dz,orders},go),'Falsche Farbe · → delivery_green');
 const [gx,gz]=STATIONS.delivery_green;assert.equal(factoryHint('gift-green-robot',{x:gx,z:gz,orders},go),'[ E ] Abliefern · 40 P. · Wunsch erfüllt! 📜');
 assert.equal(factoryHint('',{x:gx,z:gz,orders},go),'');
});

test('the order panels mark the order the held item fulfils',()=>{
 const orders=[[1,'butter','star',''],[2,'ginger','tree','icing']];
 const panel=bakeryPanel(orders,[],'cookie-ginger-tree-pale-icing').split('\n');
 assert.equal(panel[0],'🧾 Bestellungen: ⭐ Butter-Stern · ✓ 🎄 Lebkuchen-Tanne mit Zuckerguss');
 assert.match(panel[1],/goldbraun ab 6,5 s, verbrannt ab 11,0 s/);
 assert.equal(bakeryPanel(orders,ownTrays([[1,0,0,7],[0,1,2,2]]),'').split('\n')[1],'🔥 Ofen 2: Butter-Stern · goldbraun! 🔔 · Ofen 1: Lebkuchen-Tanne · 2,0 s');
 assert.equal(bakeryPanel([],[],'').split('\n')[0],'🧾 Bestellungen: –');
 const wishes=[[3,'rocket','blue'],[4,'teddy','red']];
 assert.equal(factoryPanel(wishes,'gift-red-teddy').split('\n')[0],'📜 Wunschzettel: 🚀 Rakete in Blau · ✓ 🧸 Teddy in Rot');
 assert.match(factoryPanel([],'').split('\n')[1],/^Fließband → \(kaputt\? Werkbank \+5\).*25 P\., Wunsch \+15$/,'tests/browser_smoke.py looks for "Fließband"');
});

test('workshop models are finite and within their vertex budget',()=>{
 let total=0;
 for(const [key,build] of workshopItems()){const m=new Mesh();build(m);const v=m.a.length/9;total+=v;
  assert.ok(v>0&&v<=2000,`${key}: ${v}`);assert.ok(m.a.every(Number.isFinite),key);}
 assert.ok(total<=50000,String(total));
 assert.equal(new Set(workshopItems().map(([k])=>k)).size,workshopItems().length,'unique keys');
});

test('the factory crew loads and catches toys without touching the game',()=>{
 const crew=new WorkerCrew(['a','b','c','d']),[l0]=WORLD.belts,start=l0[1]-l0[3]/2,end=l0[1]+l0[3]/2;
 const people=crew.update([],0);
 assert.equal(people.length,4);assert.deepEqual(people.map(p=>p.role),['load','catch','load','catch']);assert.deepEqual(people.map(p=>p.skin),['a','b','c','d']);
 assert.ok(people[0].x<start&&people[1].x>end,'outside the belt ends');
 for(const p of people)assert.equal(blocked(p.x,p.z,.3),false,`${p.role} ${p.lane} stands free`);
 assert.equal(crew.update([[5,0,start+.4,l0[2],'robot',0]],1)[0].item,'','placing the toy');
 assert.equal(crew.update([[5,0,start+2,l0[2],'robot',0]],2)[0].item,'toy-'+FACTORY.kinds[6%FACTORY.kinds.length],'holding the next one');
 crew.update([[5,0,end-.5,l0[2],'robot',0]],3);
 assert.equal(crew.update([],3.05)[1].item,'toy-robot','caught at the end');
 assert.equal(crew.update([],4.4)[1].item,'','put away after a moment');
 crew.update([[6,0,start+3,l0[2],'teddy',1]],5);
 assert.equal(crew.update([],5.05)[1].item,'','a toy a player took is not caught');
});

test('new sounds are short and quiet, and game.js uses the workshop module',()=>{
 for(const k of ['clank','order','repair']){assert.ok(SFX_PRESETS[k]?.length>0,k);for(const [,,,d,v,delay] of SFX_PRESETS[k])assert.ok(d<=.5&&v<.2&&delay+d<1,k);}
 for(const k of ['clank','order','repair'])assert.match(server,new RegExp(`self\\.sound\\('${k}'`));
 assert.match(game,/from '\.\/workshop\.js'/);
 assert.match(game,/renderer\.workshop=/);
});

test('VERSION, package.json and the version shown in index.html agree',()=>{
 const version=readFileSync(new URL('../VERSION',import.meta.url),'utf8').trim(),html=readFileSync(new URL('../public/index.html',import.meta.url),'utf8');
 assert.equal(JSON.parse(readFileSync(new URL('../package.json',import.meta.url),'utf8')).version,version);
 assert.ok(html.includes(`v${version}</small>`),'start menu');assert.ok(html.includes(`game.js?v=${version}"`),'cache buster');
});
