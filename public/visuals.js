import {Mesh,treeTips,treeRadius} from './engine.js';
import {WORLD} from './world-layout.js';
import {STALLS} from './market.js';
import {stallDecor} from './village.js';
// Decorative assets are baked once and do not alter collision footprints.
export function winterDetails(){
 const wood=new Mesh(),snow=new Mesh(),lights=new Mesh(),moon=new Mesh();
 const palette=['#ffe2a1','#f57b84','#7be5bc','#91c9ff'];
 for(const [key,x,z,w,d,h,c,flag] of WORLD.buildings){
  // rc.18: only the workshops (flag true) are open buildings here; rooms dress like houses.
  const front=z+d/2+.24,open=flag===true;
  // Timber trim, carved shutters, snow-capped ledges and window boxes.
  for(const side of [-1,1]){
   wood.box(x+side*(w/2-.16),h*.5,front,.26,h,.22,'#60483e');
   // rc.18: closed houses dress their own windows in village.js (frame, shutters, sill, box);
   // the old trim here doubled the shutters and put a light strip inside the window opening.
   for(let j=0;j<(open?3:0);j++){
    const xx=x+side*(open?5.2+j*2.55:w*.31), yy=open?3.5:2.5;
    for(const q of [-1,1]){wood.box(xx+q*1.03,yy,front+.15,.28,1.9,.13,'#6d4d40');for(let k=0;k<4;k++)wood.box(xx+q*1.03,yy-.6+k*.4,front+.24,.29,.05,.09,'#b38963');}
    snow.box(xx,yy-1.0,front+.22,2.25,.12,.52,'#f4f9ff');
   }
  }
  // Decorative lintel above entrance, not a blocking piece of furniture.
  wood.box(x,h-.55,front+.22,open?5.3:3.0,.22,.38,'#a07049');
  snow.box(x,h-.38,front+.25,open?5.45:3.15,.16,.44,'#eff8ff');
  // Eave bulbs on the open buildings; closed houses hang their own string under the eaves (village.js).
  if(open)for(let i=0;i<Math.floor(w);i++)lights.sphere(x-w/2+.5+i,h-.13,front+.40,.095,.135,.095,palette[i%4],7,4);
 }
 // rc.18: snow on the lantern cap (the glowing core is part of the lantern in engine.js).
 for(const [x,z] of WORLD.lamps)snow.cyl(x,3.79,z,.33,.04,.2,'#f2f8ff',4,Math.PI/4,0);
 // rc.10: a coloured bulb hangs below every branch tip; small warm bulbs follow the gold ribbon.
 for(const [k,[x,y,z,tier]] of treeTips().entries())lights.sphere(x*.97,y-.17,z*.97,.13,.13,.13,palette[(k+tier)%4],8,5);
 for(let s=0;s<70;s++){const f=(s+.5)/70,y=1.8+f*8.6,a=f*Math.PI*8+.4,r=treeRadius(y)+.12;lights.sphere(Math.cos(a)*r,y,Math.sin(a)*r,.065,.065,.065,'#fff0ab',6,4);}
 for(const [x,z,w,d,h,c,kind] of WORLD.props){
  // Benches outdoors carry snow on the backrest rail; the café benches indoors stay dry.
  if(kind==='bench'){for(let i=0;i<5;i++)wood.box(x-w*.4+i*w*.2,.78,z,.065,.035,d*.91,'#b79573');if(!WORLD.buildings.some(b=>b[7]&&Math.abs(x-b[1])<b[3]/2&&Math.abs(z-b[2])<b[4]/2))snow.box(x,.80,z-d*.40,w,.07,.17,'#eaf5fb');}
  if(kind==='fence')snow.box(x,1.15,z,w+.06,.07,d+.06,'#eff7fc');
  if(kind==='signpost')snow.cyl(x,h+.14,z,.17,.02,.07,'#f2f8ff',4,Math.PI/4);
 }
 // Market wares show what each stall serves (rc.8). Counter top sits at y≈1.31.
 for(const [i,x,z,w,d,treat] of STALLS){stallWares(wood,lights,x,z,w,d,treat);stallDecor(wood,snow,lights,x,z,w,d,WORLD.props.filter(p=>p[6]==='stall')[i][4],treat,palette);}
 // Hidden golden bells (rc.8) on small posts; the gold glints like the other lights.
 for(const [x,z,y] of WORLD.bells||[])bellPost(wood,lights,x,z,y);
 moon.sphere(-65,58,-85,3.4,3.4,3.4,'#fff0c8',20,10);
 let seed=8123;const rand=()=>((seed=(seed*1664525+1013904223)>>>0)/4294967296);
 // The distant star field is always outside the playable footprint.
 for(let i=0;i<72;i++){const a=rand()*Math.PI*2,r=96+rand()*22,y=29+rand()*56,s=.065+rand()*.10;moon.sphere(Math.cos(a)*r,y,Math.sin(a)*r,s,s,s,'#d7e8ff',5,3);}
 return {wood,snow,lights,moon};
}
export function bellPost(wood,lights,x,z,y){
 const px=x,pz=z-.55;
 wood.box(px,(y+.55)/2,pz,.11,y+.55,.11,'#6d4d40');wood.box(px,y+.5,(pz+z)/2+.02,.08,.08,.66,'#6d4d40');wood.box(x,y+.36,z,.012,.24,.012,'#3c2b26');
 lights.cyl(x,y+.1,z,.2,.09,.24,'#ffd45b',10);lights.sphere(x,y+.24,z,.1,.07,.1,'#ffd45b',8,4);lights.sphere(x,y-.04,z,.05,.05,.05,'#e8a93c',6,4);
 wood.box(x,y+.33,z+.08,.16,.06,.04,'#c8414c');for(const q of [-1,1])wood.box(x+q*.06,y+.24,z+.09,.04,.14,.03,'#c8414c');
}
export function stallWares(wood,lights,x,z,w,d,treat){
 const top=1.31,front=z+d*.18;
 if(treat==='cocoa'){
  wood.cyl(x-w*.3,top+.24,z,.3,.26,.48,'#8a969e',12);wood.cyl(x-w*.3,top+.5,z,.31,.31,.05,'#5d686f',12);
  for(let i=0;i<4;i++){const mx=x-.15+i*.36;wood.cyl(mx,top+.1,front,.1,.1,.2,i%2?'#f2ede3':'#c8414c',8);wood.cyl(mx,top+.19,front,.085,.085,.02,'#6b3f2a',8);}
  for(let i=0;i<3;i++)lights.sphere(x-w*.3+(i-1)*.07,top+.7+i*.16,z,.06+i*.02,.05,.06+i*.02,'#f4f1ea',6,4);
 }else if(treat==='gingerbread'){
  for(let i=0;i<5;i++){const hx=x-w*.36+i*w*.18;wood.sphere(hx,2.55,z+d*.5+.06,.17,.15,.035,'#9a5a2e',8,5);wood.box(hx,2.82,z+d*.5+.06,.015,.4,.015,'#e9e2d0');lights.sphere(hx,2.58,z+d*.5+.1,.08,.02,.01,'#fff6e8',6,3);}
  for(let i=0;i<3;i++)wood.cyl(x+w*.2,top+.03+i*.06,z,.42-i*.08,.42-i*.08,.05,i%2?'#b5773f':'#8f5228',12);
 }else if(treat==='gift'){
  const colors=['#c8414c','#3d8f6a','#e3b341','#4f7fcf','#b05fb8'];
  for(let i=0;i<5;i++){const gx=x-w*.36+i*w*.18,size=.26+(i%2)*.08;wood.box(gx,top+size/2,z,size,size,size,colors[i]);wood.box(gx,top+size/2,z,size+.01,size+.01,.05,'#f6e7b8');wood.box(gx,top+size/2,z,.05,size+.01,size+.01,'#f6e7b8');}
  wood.box(x,top+.44,z,.34,.34,.34,'#3d8f6a');wood.box(x,top+.44,z,.35,.35,.05,'#f6e7b8');lights.sphere(x,top+.66,z,.1,.07,.1,'#ffe2a1',6,4);
 }
}
export function burstParticles(events,limit=140){
 const result=[];
 for(const e of events){const age=Math.max(0,Math.min(1,e.age));if(age>=1)continue;
  const bright=['giftpop','confetti','surpriseConfetti','bonus','treat','spring','springpad','groupdance','cannon','powerup','castle','present'].includes(e.kind),n=bright?12:8;
  for(let i=0;i<n&&result.length<limit;i++){
   const a=i*2.399+e.seq*.73,dist=.14+age*(1.9+(i%4)*.37),height=(bright?2.8:1.55)*Math.sin(age*Math.PI)+.32;
   result.push({key:bright?'confetti:'+i%3:'powder',x:e.x+Math.cos(a)*dist,y:height,z:e.z+Math.sin(a)*dist,angle:a+age*7,scale:Math.max(.05,1-age)});
  }
 }
 return result;
}
