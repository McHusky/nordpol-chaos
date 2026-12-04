// rc.14 Lichterbaum & Schneeballkönig: panels, hints, light-stage garlands, targets, crown and
// top star, checked against the rules in server.py (tests/test_rc14.py).
import {test} from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {TREEFEST,SNOWFIGHT,ORNAMENT_POINTS,BULB_COLORS,STAR_TOP,GARLAND,treeLegend,treePanel,treeHint,snowPanel,snowHint,targetsNow,plazaItemName,
 plazaMeshes,plazaItems,bulbPositions,beadPositions,targetPitch,targetMatrix,plazaParts} from '../public/plaza.js';
import {WORLD,STATIONS} from '../public/world-layout.js';
import {Mesh,treeRadius} from '../public/engine.js';
import {capacity} from '../public/babylon-renderer.js';
import {SFX_PRESETS} from '../public/sfx.js';

const server=readFileSync(new URL('../server.py',import.meta.url),'utf8');
const game=readFileSync(new URL('../public/game.js',import.meta.url),'utf8');
const engine=readFileSync(new URL('../public/engine.js',import.meta.url),'utf8');
const go=(x,z,n)=>`→ ${n} @ ${x},${z}`;
const [TX,TZ,TR]=STATIONS.tree;

test('numbers come from the world layout and match server.py',()=>{
 assert.deepEqual(TREEFEST,WORLD.treefest);assert.deepEqual(SNOWFIGHT,WORLD.snowfight);
 assert.ok(server.includes("TREEFEST=WORLD['treefest']")&&server.includes("SNOWFIGHT=WORLD['snowfight']"));
 const m=server.match(/ORNAMENT_VALUES=\{'red':(\d+),'blue':(\d+),'gold':(\d+)\}/);assert.ok(m,'ORNAMENT_VALUES in server.py');
 assert.deepEqual(ORNAMENT_POINTS,{red:+m[1],blue:+m[2],gold:+m[3]});
 assert.equal(STAR_TOP,11.85);});

test('the tree panel keeps the legend and explains stage and star',()=>{
 assert.equal(treeLegend(),'● Rot 10 (ab 17 m)   ● Blau 20 (ab 25 m)   ★ Gold 35 (ab 40 m) · Kugeln auf der Karte');
 assert.match(treePanel(null),/Gold 35/);
 const fest={stage:1,stages:3,count:15,need:12,helpers:2,star:null,carrier:null,placed:null};
 const p=treePanel(fest).split('\n');
 assert.equal(p[0],`✨ Lichterstufe 1/3 · noch 9 Kugeln bis Stufe 2 · alle Helfer je +${TREEFEST.stageBonus}`);
 assert.match(p[1],/Gold 35/);
 assert.equal(p[2],`🌟 Nach Stufe 3 taucht der Spitzenstern auf (+${TREEFEST.star})`);
 assert.match(treePanel({...fest,stage:3,star:[1,2]}),/✨ Alle 3 Lichterstufen leuchten!\n.*\n🌟 Der Spitzenstern liegt draußen · zum Baum bringen: \+50/);
 assert.match(treePanel({...fest,stage:3,carrier:'id7'},id=>id==='id7'?'Holly':'?'),/🌟 Holly trägt den Spitzenstern zum Baum$/);
 assert.match(treePanel({...fest,stage:3,placed:'Holly'}),/🌟 Holly hat den Spitzenstern aufgesetzt$/);
 assert.ok(game.includes('msg=treePanel(s.treeFest,nameOf)'),'game.js shows the tree panel');});

test('top star hints offer [ E ] only inside the server reach',()=>{
 const put=(item,x,z,fest=null)=>treeHint(item,{x,z,fest},go);
 assert.equal(put('topstar',TX,TZ-(TR-.06)),`[ E ] Spitzenstern aufsetzen · +${TREEFEST.star}`);
 assert.equal(put('topstar',TX,TZ-(TR-.04)),go(TX,TZ,`🌟 Spitzenstern zum Weihnachtsbaum · +${TREEFEST.star}`));
 const fest={star:[20,-30]},reach=TREEFEST.reach;
 assert.equal(put('',20+reach-.06,-30,fest),'[ E ] Spitzenstern nehmen');
 assert.equal(put('',20+reach-.04,-30,fest),go(20,-30,`🌟 Spitzenstern holen · +${TREEFEST.star}`));
 assert.equal(put('ornament-red',20,-30,fest),'','an ornament in hand keeps the ornament hints');
 assert.equal(put('',20,-30,{star:null}),'');
 assert.equal(put('',20,-30,null),'');
 assert.ok(server.includes("TREEFEST['reach']**2"),'server reach for taking the star');
 assert.equal(plazaItemName('topstar'),'Spitzenstern 🌟');assert.equal(plazaItemName('ornament-red'),null);
 assert.ok(game.includes("tree:item.startsWith('ornament-')||item==='topstar'?'tree':null"),'the tree is the target while carrying the star');});

test('snowball panel and target hint',()=>{
 const targets=[[1,10,0,'elf',1],[2,0,12,'gold',2],[3,-20,-20,'elf',3]],name=id=>({k:'Frost'}[id]||id);
 const p=snowPanel(targets,null,'me',name).split('\n');
 assert.equal(p[0],`🎯 Zielscheiben: 3 (1 golden) · Holzwichtel +${SNOWFIGHT.points.elf} · Gold +${SNOWFIGHT.points.gold} · Treffer auf Wichtel +${SNOWFIGHT.hit}`);
 assert.equal(p[1],`👑 Ab ${SNOWFIGHT.king} Punkten trägt der Beste die Krone · Treffer auf die Krone +${SNOWFIGHT.kingBonus}`);
 assert.match(snowPanel(targets,'k','me',name),/👑 Schneeballkönig: Frost · ein Treffer bringt \+25$/);
 assert.match(snowPanel(targets,'me','me',name),/👑 Du bist Schneeballkönig!/);
 assert.equal(snowPanel([],null,'me').split('\n')[0].startsWith('🎯 Zielscheiben: 0 ·'),true);
 assert.equal(snowHint({x:1,z:11,targets},go),go(0,12,`🎯 Goldene Zielscheibe +${SNOWFIGHT.points.gold}`));
 assert.equal(snowHint({x:9,z:0,targets},go),go(10,0,`🎯 Zielscheibe +${SNOWFIGHT.points.elf}`));
 assert.equal(snowHint({x:60,z:40,targets},go),'','no hint for targets farther than 40 m');
 assert.equal(snowHint({x:0,z:0,targets:[]},go),'');
 assert.ok(game.includes("'snowman','snowballs'].includes(s.game)"),'the challenge panel shows during the snowball fight');});

test('targets age on between snapshots and vanish once folded away',()=>{
 const list=[[1,10,0,'elf',2],[2,0,12,'gold',SNOWFIGHT.life-.3]];
 assert.deepEqual(targetsNow(list,0),list);
 assert.deepEqual(targetsNow(list,.5),[[1,10,0,'elf',2.5]]);
 assert.deepEqual(targetsNow(null,1),[]);});

test('targets pop up, stand and fold down',()=>{
 const life=SNOWFIGHT.life;
 assert.equal(targetPitch(0),-Math.PI/2);
 assert.ok(Math.abs(targetPitch(.35))<=.06+1e-9);
 for(let a=.35;a<=life-.4;a+=.05)assert.ok(Math.abs(targetPitch(a))<=.06+1e-9,a);
 assert.ok(Math.abs(targetPitch(life)+Math.PI/2)<1e-9);
 for(let a=0;a<.35;a+=.05)assert.ok(targetPitch(a)<=targetPitch(a+.05)+1e-9,'rising');
 for(let a=life-.4;a<life-.05;a+=.05)assert.ok(targetPitch(a+.05)<=targetPitch(a)+1e-9,'folding');
 // The front faces the tree: model +z turns towards the plaza centre.
 for(const [x,z] of [[10,0],[0,-12],[-8,9]]){const m=targetMatrix(x,z,1);const fx=m[8],fz=m[10],l=Math.hypot(x,z);
  assert.ok(Math.abs(fx+x/l)<1e-3&&Math.abs(fz+z/l)<1e-3,`${x},${z}`);}});

test('garland bulbs hang outside the tree and stages stay capped',()=>{
 assert.equal(bulbPositions(0).length,0);
 assert.equal(bulbPositions(1).length,GARLAND.bulbs);
 assert.equal(bulbPositions(3).length,3*GARLAND.bulbs);
 assert.deepEqual(bulbPositions(5),bulbPositions(3));
 for(const [x,y,z,c] of [...bulbPositions(3),...beadPositions(3).map(p=>[...p,0])]){
  assert.ok(Math.hypot(x,z)>treeRadius(y)+.1,`${x},${y},${z} inside the tree`);
  assert.ok(y>1&&y<STAR_TOP-1);assert.ok(c>=0&&c<BULB_COLORS.length);}
 // Each stage lights a new band above the previous one.
 for(let k=1;k<3;k++){const lo=Math.min(...bulbPositions(k+1).slice(k*GARLAND.bulbs).map(p=>p[1])),hi=Math.max(...bulbPositions(k).map(p=>p[1]));assert.ok(lo>=hi-.3);}});

test('plaza meshes are finite, small and fit their batches',()=>{
 const parts=plazaMeshes();
 for(const key of ['plaza:target:elf','plaza:target:gold','plaza:crown','plaza:topstar','plaza:bead',...BULB_COLORS.map((c,i)=>'plaza:bulb:'+i)]){
  const m=parts.get(key);assert.ok(m,key);assert.ok(m.a.length>0&&m.a.every(Number.isFinite),key);assert.ok(m.a.length/9<3000,`${key}: ${m.a.length/9} vertices`);}
 for(const [key,build] of plazaItems()){const m=new Mesh();build(m);assert.equal(key,'topstar');assert.ok(m.a.length>0&&m.a.every(Number.isFinite));}
 // The busiest frame: all stages, placed star, a star on the ground, every target, a king.
 const counts=new Map(),view={top:true,stage:3,placed:true,star:[20,20],targets:Array.from({length:SNOWFIGHT.maxTargets},(_,i)=>[i,i,10,'elf',1]),king:{x:0,y:0,z:0}};
 plazaParts(view,1.3,(key,mat)=>{assert.ok(parts.has(key),key);assert.equal(mat.length,16);assert.ok(mat.every(Number.isFinite));counts.set(key,(counts.get(key)||0)+1);});
 for(const [key,n] of counts)assert.ok(n<=capacity(key),`${key}: ${n} > ${capacity(key)}`);});

test('the tip star: always up, except in the tree contest until it is placed',()=>{
 const keys=view=>{const out=[];plazaParts(view,0,(key,mat)=>out.push([key,mat[13]]));return out;};
 assert.deepEqual(keys(null),[['plaza:topstar',STAR_TOP]]);
 assert.deepEqual(keys({top:false}),[]);
 const placed=keys({top:true,placed:true,stage:3});
 assert.ok(placed.some(([k,y])=>k==='plaza:topstar'&&y===STAR_TOP));
 assert.equal(placed.filter(([k,y])=>k==='plaza:bulb:1'&&y>STAR_TOP-.5).length,10,'the halo around the placed star');
 const ground=keys({top:false,star:[5,6]});assert.ok(ground.some(([k,y])=>k==='plaza:topstar'&&y<2));
 const crown=keys({top:false,king:{x:1,y:.5,z:2}}).find(([k])=>k==='plaza:crown');assert.ok(crown[1]>2.8&&crown[1]<3.1);
 assert.ok(!engine.includes('treeStar(m,0,11.85,0)'),'the village mesh no longer bakes the tip star');
 assert.ok(game.includes('top:!fest||!!fest.placed'),'game.js leaves the tip empty during the tree contest');});

test('new sounds are short, quiet and used by the server',()=>{
 for(const k of ['targethit','treestage','crown']){assert.ok(SFX_PRESETS[k]?.length>0,k);for(const [,,,d,v,delay] of SFX_PRESETS[k])assert.ok(d<=.5&&v<.2&&delay+d<1,k);
  assert.match(server,new RegExp(`self\\.sound\\('${k}'`));}});
