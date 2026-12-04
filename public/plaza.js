// rc.14 Lichterbaum & Schneeballkönig: light stages and the top star at the tree, pop-up
// targets and the snow king in the snowball fight. Everything here only explains or draws;
// server.py decides with the same numbers from world-layout.json (scripts/make_world.py).
import {Mesh,treeRadius,treeStar} from './engine.js';
import {WORLD,STATIONS} from './world-layout.js';
import {bakePart} from './santa.js';
import {partMatrix} from './avatar.js';

export const TREEFEST=WORLD.treefest,SNOWFIGHT=WORLD.snowfight;
export const ORNAMENT_POINTS=Object.freeze({red:10,blue:20,gold:35});  // ORNAMENT_VALUES in server.py
export const BULB_COLORS=Object.freeze(['#ff5d73','#ffd65a','#6fb6ff','#7dff9a']);
export const STAR_TOP=11.85;  // height of the star on the tip of the tree
const TAU=Math.PI*2;
const dist=(x,z,a,b)=>Math.hypot(x-a,z-b);

// ---------------------------------------------------------------- texts
export function treeLegend(){const r=TREEFEST.ring;
 return `● Rot ${ORNAMENT_POINTS.red} (ab ${r.red} m)   ● Blau ${ORNAMENT_POINTS.blue} (ab ${r.blue} m)   ★ Gold ${ORNAMENT_POINTS.gold} (ab ${r.gold} m) · Kugeln auf der Karte`;}
// The panel under the discipline title: light stage, ornament legend, top star.
export function treePanel(fest,nameOf=id=>id){const lines=[];
 if(fest){const {stage,stages,count,need}=fest;
  lines.push(stage>=stages?`✨ Alle ${stages} Lichterstufen leuchten!`:`✨ Lichterstufe ${stage}/${stages} · noch ${Math.max(0,(stage+1)*need-count)} Kugeln bis Stufe ${stage+1} · alle Helfer je +${TREEFEST.stageBonus}`);}
 lines.push(treeLegend());
 if(fest?.placed)lines.push(`🌟 ${fest.placed} hat den Spitzenstern aufgesetzt`);
 else if(fest?.carrier)lines.push(`🌟 ${nameOf(fest.carrier)} trägt den Spitzenstern zum Baum`);
 else if(fest?.star)lines.push(`🌟 Der Spitzenstern liegt draußen · zum Baum bringen: +${TREEFEST.star}`);
 else if(fest)lines.push(`🌟 Nach Stufe ${TREEFEST.stages} taucht der Spitzenstern auf (+${TREEFEST.star})`);
 return lines.join('\n');}
// Hint for the top star; '' leaves the ornament hints in game.js in charge.
export function treeHint(item,ctx,goXZ){const {x,z,fest}=ctx,[tx,tz,tr]=STATIONS.tree;
 if(item==='topstar')return dist(x,z,tx,tz)<tr-.05?`[ E ] Spitzenstern aufsetzen · +${TREEFEST.star}`:goXZ(tx,tz,`🌟 Spitzenstern zum Weihnachtsbaum · +${TREEFEST.star}`);
 if(!item&&fest?.star){const [sx,sz]=fest.star;return dist(x,z,sx,sz)<TREEFEST.reach-.05?'[ E ] Spitzenstern nehmen':goXZ(sx,sz,`🌟 Spitzenstern holen · +${TREEFEST.star}`);}
 return '';}
export function snowPanel(targets,king,ownId,nameOf=id=>id){
 const gold=targets.filter(q=>q[3]==='gold').length,p=SNOWFIGHT.points;
 const lines=[`🎯 Zielscheiben: ${targets.length}${gold?` (${gold} golden)`:''} · Holzwichtel +${p.elf} · Gold +${p.gold} · Treffer auf Wichtel +${SNOWFIGHT.hit}`];
 if(king&&king===ownId)lines.push(`👑 Du bist Schneeballkönig! Jeder Treffer auf dich bringt +${SNOWFIGHT.kingBonus} extra.`);
 else if(king)lines.push(`👑 Schneeballkönig: ${nameOf(king)} · ein Treffer bringt +${SNOWFIGHT.hit+SNOWFIGHT.kingBonus}`);
 else lines.push(`👑 Ab ${SNOWFIGHT.king} Punkten trägt der Beste die Krone · Treffer auf die Krone +${SNOWFIGHT.kingBonus}`);
 return lines.join('\n');}
// The nearest standing target as a direction hint.
export function snowHint(ctx,goXZ){const {x,z,targets=[]}=ctx;let best=null,bd=1e9;
 for(const q of targets){const d=dist(x,z,q[1],q[2]);if(d<bd){bd=d;best=q;}}
 if(!best||bd>40)return '';
 return goXZ(best[1],best[2],best[3]==='gold'?`🎯 Goldene Zielscheibe +${SNOWFIGHT.points.gold}`:`🎯 Zielscheibe +${SNOWFIGHT.points.elf}`);}
// Targets between two snapshots: the age runs on with the local clock until the fold-down ends.
export function targetsNow(targets,late){const out=[];for(const q of targets||[]){const age=q[4]+late;if(age<SNOWFIGHT.life)out.push([q[0],q[1],q[2],q[3],age]);}return out;}
export const plazaItemName=item=>item==='topstar'?'Spitzenstern 🌟':null;

// ---------------------------------------------------------------- models
function disc(m,x,y,z,r,c,n=16){const d=new Mesh();d.cyl(0,0,0,r,r,.02,c,n);bakePart(m,d,partMatrix(x,y,z,0,Math.PI/2,0,1));}
// A painted wooden elf on a stand, front towards +z, pivot at its feet.
function woodenElf(m,gold){const body=gold?'#ffd45b':'#3da66d',trim=gold?'#c99a2e':'#2a7a4f',hat=gold?'#ffe9a0':'#d44e47',face=gold?'#fff0b8':'#f5c6a1';
 m.box(0,.03,0,.9,.06,.42,'#7a5a43');m.box(0,.55,-.08,.1,1.0,.08,'#8c6a4f');
 m.box(0,.92,0,.86,.9,.07,trim);m.box(0,.92,.01,.76,.8,.07,body);
 for(const [r,c] of [[.3,'#fbfbf7'],[.21,'#d84c52'],[.12,'#fbfbf7'],[.05,'#d84c52']])disc(m,0,.92,.055+(.3-r)*.06,r,c);
 m.sphere(0,1.55,0,.27,.27,.07,face,12,6);for(const q of [-1,1])m.sphere(q*.09,1.59,.06,.035,.035,.02,'#2b2b30',5,3);m.sphere(0,1.5,.07,.06,.035,.02,'#e98a8a',5,3);
 for(const [y,w] of [[1.82,.5],[1.95,.36],[2.07,.22],[2.17,.1]])m.box(0,y,0,w,.13,.06,hat);
 m.sphere(0,2.27,0,.07,.07,.07,gold?'#fff6d0':'#fbfbf7',6,4);
 for(const q of [-1,1]){m.box(q*.5,1.05,0,.14,.4,.07,body);m.sphere(q*.5,.82,0,.08,.08,.05,face,6,4);}
 if(gold)treeStarSmall(m,0,2.32,.02);}
function treeStarSmall(m,x,y,z){const s=new Mesh();treeStar(s,0,0,0);bakePart(m,s,partMatrix(x,y,z,0,0,0,.14));}
function crown(m){const n=10;for(let i=0;i<n;i++){const a=i*TAU/n;m.box(Math.cos(a)*.25,0,Math.sin(a)*.25,.17,.13,.05,'#f2c14e',-a+Math.PI/2);}
 for(let i=0;i<5;i++){const a=i*TAU/5;m.cyl(Math.cos(a)*.24,.12,Math.sin(a)*.24,.06,0,.16,'#ffd45b',6);m.sphere(Math.cos(a)*.24,.21,Math.sin(a)*.24,.035,.035,.035,'#fff6d0',5,3);
  m.sphere(Math.cos(a+TAU/10)*.26,0,Math.sin(a+TAU/10)*.26,.04,.04,.03,['#d84c52','#438bd5','#3da66d','#d84c52','#438bd5'][i],5,3);}
 m.cyl(0,-.06,0,.25,.25,.03,'#c99a2e',14);}
// Every mesh the plaza adds, keyed like the Babylon batches (also baked by the software path).
export function plazaMeshes(){const parts=new Map(),put=(key,f)=>{const m=new Mesh();f(m);parts.set(key,m);};
 put('plaza:target:elf',m=>woodenElf(m,false));put('plaza:target:gold',m=>woodenElf(m,true));
 put('plaza:crown',crown);put('plaza:topstar',m=>treeStar(m,0,0,0));
 // Big C9 bulbs with a dark socket, so the stage garlands stand out from the tree's own lights.
 for(const [i,c] of BULB_COLORS.entries())put('plaza:bulb:'+i,m=>{m.sphere(0,-.05,0,.16,.23,.16,c,8,5);m.cyl(0,.14,0,.075,.075,.1,'#24452f',6);});
 put('plaza:bead',m=>m.sphere(0,0,0,.075,.075,.075,'#f2c14e',6,4));
 return parts;}
// Held item for the Babylon item batches: the star in both hands.
export function plazaItems(){return [['topstar',m=>{const s=new Mesh();treeStar(s,0,0,0);bakePart(m,s,partMatrix(0,.32,0,0,0,0,.36));}]];}

// Light stage k (1..stages) is a spiral garland band around the tree: bulbs on a gold bead chain.
export const GARLAND=Object.freeze({bulbs:24,beads:2,band:2.8,base:1.7,turns:1.6});
function garlandPoint(k,f){const y=GARLAND.base+k*GARLAND.band+f*GARLAND.band,a=f*TAU*GARLAND.turns+k*.9,r=treeRadius(y)+.2;return [Math.cos(a)*r,y,Math.sin(a)*r];}
export function bulbPositions(stage){const out=[],n=GARLAND.bulbs;
 for(let k=0;k<Math.min(stage,TREEFEST.stages);k++)for(let i=0;i<n;i++)out.push([...garlandPoint(k,(i+.5)/n),(i+k)%BULB_COLORS.length]);
 return out;}
export function beadPositions(stage){const out=[],n=GARLAND.bulbs,b=GARLAND.beads;
 for(let k=0;k<Math.min(stage,TREEFEST.stages);k++)for(let i=0;i<=n;i++)for(let j=1;j<=b;j++){const f=(i+j/(b+1)-.5)/n;if(f>0&&f<1)out.push(garlandPoint(k,f));}
 return out;}
const ease=f=>f<=0?0:f>=1?1:1-(1-f)**3;
// Pop-up and fold-down of a target as a pitch angle (0 = upright, -π/2 = lying back).
export function targetPitch(age){const life=SNOWFIGHT.life;
 if(age<.35)return -Math.PI/2*(1-ease(age/.35));
 if(age>life-.4)return -Math.PI/2*ease((age-(life-.4))/.4);
 return Math.sin(age*7)*.06*Math.exp(-(age-.35)*2);}
export function targetMatrix(x,z,age){return partMatrix(x,0,z,Math.atan2(-x,-z),targetPitch(age),0,1);}
// What both renderers draw this frame: view = {top, stage, placed, star, targets, king:{x,y,z}}.
// top=false leaves the tip of the tree empty (tree contest until the top star is placed).
export function plazaParts(view,t,add){view||={top:true};
 if(view.top!==false)add('plaza:topstar',partMatrix(0,STAR_TOP,0,0,0,0,1));
 for(const [x,y,z,c] of bulbPositions(view.stage||0))add('plaza:bulb:'+c,partMatrix(x,y,z,0,0,0,1+.18*Math.sin(t*3+x*2+y)));
 for(const [x,y,z] of beadPositions(view.stage||0))add('plaza:bead',partMatrix(x,y,z,0,0,0,1));
 if(view.placed)for(let i=0;i<10;i++){const a=i*TAU/10+t*.8;add('plaza:bulb:1',partMatrix(Math.cos(a)*1.45,STAR_TOP+Math.sin(t*2+i)*.12,Math.sin(a)*1.45,0,0,0,1.2));}
 if(view.star){const [x,z]=view.star;add('plaza:topstar',partMatrix(x,1.15+Math.sin(t*2)*.15,z,t*1.5,0,0,.55));
  for(let j=0;j<6;j++){const k=(t*.6+j/6)%1;add('plaza:bulb:1',partMatrix(x+Math.cos(j*2.4+t)*.5*(1-k),.4+k*3.6,z+Math.sin(j*2.4+t)*.5*(1-k),0,0,0,.8*(1-k)+.2));}}
 for(const [,x,z,kind,age] of view.targets||[])add('plaza:target:'+(kind==='gold'?'gold':'elf'),targetMatrix(x,z,age));
 const k=view.king;if(k)add('plaza:crown',partMatrix(k.x,(k.y||0)+2.42+Math.sin(t*2.5)*.05,k.z,t*.9,0,0,1));}
