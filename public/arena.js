// rc.16 Quizshow & Schneeburg: the speed bonus and the estimate on the number line in the quiz,
// snow forts in the snowball fight. Everything here only explains or draws; server.py decides with
// the same numbers from world-layout.json (scripts/make_world.py) and the same formulas (marked
// "mirrored").
import {Mesh,treeStar} from './engine.js';
import {WORLD} from './world-layout.js';
import {bakePart} from './santa.js';
import {partMatrix} from './avatar.js';

export const QUIZSHOW=WORLD.quizshow,SNOWFORTS=WORLD.snowforts,FORT_BLOCKS=SNOWFORTS.blocks;
export const QUIZ_SLOTS=6,ESTIMATE_INDEX=5;
const LINE=QUIZSHOW.line,[X0,Z0]=LINE.from,[X1]=LINE.to;
const clamp=(v,a,b)=>Math.max(a,Math.min(b,v));

// ---------------------------------------------------------------- rules (mirrored in server.py)
// Full bonus when a question appears, one point less per step, 0 from `speedUntil` of its time on.
export function speedBonus(age,window){const until=window*QUIZSHOW.speedUntil,top=QUIZSHOW.speed;return Math.max(0,top-Math.floor(top*Math.max(0,age)/until));}
export const onLine=(x,z,margin=0)=>x>=X0-.5+margin&&x<=X1+.5-margin&&Math.abs(z-Z0)<=LINE.width/2-margin;
export function estimateValue(x,lo,hi,step){const v=lo+clamp((x-X0)/(X1-X0),0,1)*(hi-lo);return Math.min(hi,lo+Math.floor((v-lo)/step+.5)*step);}
export const estimateX=(v,lo,hi)=>X0+(X1-X0)*clamp((v-lo)/(hi-lo),0,1);
// Points from the error relative to the whole scale: [points, bullseye].
export function estimatePoints(guess,answer,lo,hi){const c=QUIZSHOW.estimate,e=Math.abs(guess-answer)/(hi-lo);
 const pts=Math.floor(c.points*Math.max(0,1-e/c.tolerance)+.5),bull=e<=c.bullseye;return [pts+(bull?c.bullseyeBonus:0),bull];}
export const blockHeight=hp=>hp>0?SNOWFORTS.height*(.45+.55*hp/SNOWFORTS.hp):0;
// Push a body out of the standing snow blocks it is not jumping over. In the seam between two
// blocks it leaves along the normal of the wall on its own side (a straight push would bounce it
// from one block into the other and back).
export function fortPush(x,z,hps,y=0,radius=.45){const lim=SNOWFORTS.radius+radius,inside=lim*lim-1e-9;
 const standing=FORT_BLOCKS.filter((b,i)=>hps[i]>0&&y<blockHeight(hps[i]));
 for(let pass=0;pass<3;pass++){
  const hit=standing.map(([bx,bz])=>[(x-bx)**2+(z-bz)**2,bx,bz]).filter(h=>h[0]<lim*lim+1e-6).sort((a,b)=>a[0]-b[0]||a[1]-b[1]||a[2]-b[2]);
  if(!hit.length||hit[0][0]>=inside)break;
  if(hit.length===1){const [d2,bx,bz]=hit[0];let dx=x-bx,dz=z-bz,d=Math.sqrt(d2);if(d<1e-6){dx=-bx;dz=-bz;d=Math.hypot(bx,bz);}x=bx+dx/d*lim;z=bz+dz/d*lim;continue;}
  const [[,ax,az],[,cx,cz]]=hit,mx=(ax+cx)/2,mz=(az+cz)/2,g=Math.hypot(cx-ax,cz-az);let nx=-(cz-az)/g,nz=(cx-ax)/g,side=(x-mx)*nx+(z-mz)*nz;
  if(Math.abs(side)<1e-6)side=-(mx*nx+mz*nz);if(side<0){nx=-nx;nz=-nz;}
  const out=Math.sqrt(Math.max(0,lim*lim-g*g/4));x=mx+nx*out;z=mz+nz*out;}
 return [x,z];}
export const germanNumber=v=>Number.isInteger(v)?v.toLocaleString('de-DE'):String(v).replace('.',',');
const withUnit=(v,unit)=>germanNumber(v)+(unit?' '+unit:'');

// ---------------------------------------------------------------- state between snapshots
// Snapshot rows [index, hp, seconds since collapse or -1] → per block [hp, seconds since collapse].
export function fortsNow(rows,late=0){const out=FORT_BLOCKS.map(()=>[SNOWFORTS.hp,-1]);
 for(const [i,hp,age] of rows||[])if(out[i])out[i]=[hp,hp===0&&age>=0?age+late:-1];return out;}
export const fortHps=forts=>(forts||FORT_BLOCKS.map(()=>[SNOWFORTS.hp,-1])).map(f=>f[0]);

// ---------------------------------------------------------------- quiz texts
// The task panel for the current question. `late` is the time since the snapshot.
export function quizPanel(q,prog,late=0){if(!q)return '';const n=q.index+1;
 if(q.estimate){const [lo,hi,,unit]=q.estimate,c=QUIZSHOW.estimate,locked=prog?.[1]===ESTIMATE_INDEX;
  return [`Schätzfrage ${n}/${QUIZ_SLOTS}: ${q.text}`,
   `📏 Stell dich auf den Zahlenstrahl hinter A, B und C: links ${withUnit(lo,unit)}, rechts ${withUnit(hi,unit)}`,
   locked?`✓ Dein Tipp steht: ${withUnit(prog[2],unit)}`:'[ E ] legt deinen Tipp fest · eine Antwort',
   `Bis ${c.points} Punkte je nach Abstand, Volltreffer +${c.bullseyeBonus} · zählt doppelt`].join('\n');}
 const lines=[`Frage ${n}/${QUIZ_SLOTS}: ${q.text}`,(q.answers||[]).map((x,i)=>`${'ABC'[i]}: ${x}`).join(' · ')];
 if(prog?.[1]===q.index)lines.push('Antwort abgegeben.');
 else if(Number.isFinite(q.age)&&Number.isFinite(q.window)){const b=speedBonus(q.age+late,q.window);lines.push(b>0?`⚡ Tempo-Bonus jetzt +${b} für eine richtige Antwort`:'⚡ Tempo-Bonus vorbei · richtig gibt es weiter '+QUIZSHOW.points);}
 return lines.join('\n');}
// Hint line for the estimate; [ E ] only well inside the line, like the server's check.
export function estimateHint(ctx,goXZ){const {x,z,q,prog}=ctx;if(!q?.estimate)return '';const [lo,hi,step,unit]=q.estimate;
 if(prog?.[1]===ESTIMATE_INDEX)return `📏 Dein Tipp: ${withUnit(prog[2],unit)} · gleich kommt die Lösung`;
 if(onLine(x,z,.05))return `[ E ] Tipp festlegen: ${withUnit(estimateValue(x,lo,hi,step),unit)}`;
 return goXZ(clamp(x,X0,X1),Z0,'📏 Zum Zahlenstrahl');}
// Toast after the estimate: the answer, the own guess and its points (doubled like the server).
export function estimateReveal(rv,prog){const [lo,hi,,unit]=rv.estimate,best=rv.best?.[0];
 let text=`Schätzfrage: ${withUnit(rv.answer,unit)}`;
 if(prog?.[1]===ESTIMATE_INDEX){const [pts,bull]=estimatePoints(prog[2],rv.answer,lo,hi),f=QUIZSHOW.estimate.double?2:1;
  text+=` · Dein Tipp ${withUnit(prog[2],unit)} · `+(pts>0?`+${pts*f}`:'leider zu weit weg')+(bull?' · 🎯 Volltreffer!':'');}
 else if(best)text+=` · am nächsten: ${best[0]} (${withUnit(best[1],unit)})`;
 return text;}
// Five labelled values along the line: [value, x].
export const lineTicks=(lo,hi,step)=>[0,.25,.5,.75,1].map(f=>{const v=Math.min(hi,lo+Math.floor((hi-lo)*f/step+.5)*step);return [v,estimateX(v,lo,hi)];});

// ---------------------------------------------------------------- snow fort texts
export function fortLine(forts){const down=(forts||[]).filter(f=>f[0]===0).length;
 return `🏰 Schneeburgen geben Deckung · ${down?`${down} ${down===1?'Block':'Blöcke'} eingestürzt · `:''}[ E ] neben einem Block baut ihn auf (eingestürzt +${SNOWFORTS.build})`;}
export function fortHint(x,z,forts){let best=-1,bd=Infinity;
 FORT_BLOCKS.forEach(([bx,bz],i)=>{const f=forts?.[i];if(!f||f[0]>=SNOWFORTS.hp)return;const d=Math.hypot(x-bx,z-bz);if(d<bd){bd=d;best=i;}});
 if(best<0||bd>=SNOWFORTS.reach-.05)return '';
 return forts[best][0]===0?`[ E ] Schneeblock wieder aufbauen · +${SNOWFORTS.build}`:'[ E ] Schneeblock ausbessern';}

// ---------------------------------------------------------------- models
const SNOW=['#f3f7fb','#e3ecf5','#fbfdff'];
// One snow block of the fort at the height of its hit points: bricks in rows, a soft snow cap.
function block(m,hp){const h=blockHeight(hp),rows=Math.max(1,Math.round(h/.35)),rh=h/rows,w=1.12,d=.82;
 // Running bond: two bricks in even rows, a whole brick between two halves in odd rows.
 for(let r=0;r<rows;r++){const y=rh*(r+.5),bricks=r%2?[[-.42,.28],[0,.56],[.42,.28]]:[[-.28,.56],[.28,.56]];
  bricks.forEach(([cx,bw],k)=>m.box(cx,y,0,bw-.03,rh-.03,d-(r%2?.04:0),SNOW[(r+k)%2]));}
 m.sphere(0,h,0,w*.52,.12,d*.5,SNOW[2],10,4);
 if(hp<SNOWFORTS.hp)for(let k=0;k<SNOWFORTS.hp-hp;k++)m.sphere(-.4+k*.3,.08,d*.55,.13,.09,.12,SNOW[1],6,3);}
// A collapsed block: a low heap with loose chunks.
function heap(m){m.sphere(0,.12,0,.68,.26,.52,SNOW[0],10,4);for(let k=0;k<5;k++){const a=k*1.3;m.sphere(Math.cos(a)*.55,.1,Math.sin(a)*.45,.16,.12,.15,SNOW[k%2],6,3);}}
// The number line: a dark wooden walkway with white ticks every tenth and golden quarter marks.
function numberLine(m){const len=X1-X0,w=LINE.width;m.box(0,.03,0,len+.6,.06,w,'#34506f');m.box(0,.065,-w/2+.06,len+.6,.02,.08,'#f3f7fb');m.box(0,.065,w/2-.06,len+.6,.02,.08,'#f3f7fb');
 for(let i=0;i<=40;i++){const x=-len/2+len*i/40,major=i%10===0,mid=i%4===0;m.box(x,.07,0,major?.12:.05,.02,major?w-.2:mid?w*.6:w*.3,major?'#ffd45b':'#e8eef5');}
 for(const s of [-1,1])m.cyl(s*(len/2+.3),.45,0,.08,.08,.9,'#8a5a35',8);}
export function arenaMeshes(){const parts=new Map(),put=(key,f)=>{const m=new Mesh();f(m);parts.set(key,m);};
 for(let hp=1;hp<=SNOWFORTS.hp;hp++)put('arena:block:'+hp,m=>block(m,hp));
 put('arena:heap',heap);put('arena:line',numberLine);
 put('arena:pole',m=>{m.cyl(0,1.6,0,.06,.05,3.2,'#d9b34a',8);m.box(0,.04,0,.5,.08,.5,'#8a5a35');});
 // Glowing: the star over the answer.
 put('arena:star',m=>{const s=new Mesh();treeStar(s,0,0,0);bakePart(m,s,partMatrix(0,0,0,0,0,0,.6));});
 put('arena:flag',m=>{m.cyl(0,.6,0,.03,.03,1.2,'#7a5233',6);m.box(.2,1.05,0,.38,.24,.03,'#d44e47');});
 return parts;}

// ---------------------------------------------------------------- drawing
// view: {line, estimate:[lo,hi,step,unit]|null, mine, answer, forts:[[hp,age]]|null}
export function arenaParts(view,t,add){if(!view)return;
 if(view.line)add('arena:line',partMatrix((X0+X1)/2,0,Z0,0,0,0,1));
 const est=view.estimate;
 if(est&&view.mine!=null)add('arena:flag',partMatrix(estimateX(view.mine,est[0],est[1]),0,Z0-.55,0,0,0,1));
 if(est&&view.answer!=null){const x=estimateX(view.answer,est[0],est[1]);add('arena:pole',partMatrix(x,0,Z0,0,0,0,1));add('arena:star',partMatrix(x,3.45+Math.sin(t*2.4)*.08,Z0,t*1.3,0,0,1));}
 if(view.forts)FORT_BLOCKS.forEach(([x,z,yaw],i)=>{const [hp]=view.forts[i]||[SNOWFORTS.hp];add(hp>0?'arena:block:'+Math.min(hp,SNOWFORTS.hp):'arena:heap',partMatrix(x,0,z,yaw,0,0,1));});}
