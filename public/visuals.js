import {Mesh} from './engine.js';
import {WORLD} from './world-layout.js';
// Decorative assets are baked once and do not alter collision footprints.
export function winterDetails(){
 const wood=new Mesh(),snow=new Mesh(),lights=new Mesh(),moon=new Mesh();
 const palette=['#ffe2a1','#f57b84','#7be5bc','#91c9ff'];
 for(const [key,x,z,w,d,h,c,open] of WORLD.buildings){
  const front=z+d/2+.24;
  // Timber trim, carved shutters, snow-capped ledges and window boxes.
  for(const side of [-1,1]){
   wood.box(x+side*(w/2-.16),h*.5,front,.26,h,.22,'#60483e');
   for(let j=0;j<(open?3:1);j++){
    const xx=x+side*(open?5.2+j*2.55:w*.31), yy=open?3.5:2.5;
    for(const q of [-1,1]){wood.box(xx+q*1.03,yy,front+.15,.28,1.9,.13,'#6d4d40');for(let k=0;k<4;k++)wood.box(xx+q*1.03,yy-.6+k*.4,front+.24,.29,.05,.09,'#b38963');}
    snow.box(xx,yy-1.0,front+.22,2.25,.12,.52,'#f4f9ff');
    lights.box(xx,yy+.49,front+(open?.20:.005),1.48,.055,.045,'#ffdea0');
   }
  }
  // Decorative lintel above entrance, not a blocking piece of furniture.
  wood.box(x,h-.55,front+.22,open?5.3:3.0,.22,.38,'#a07049');
  snow.box(x,h-.38,front+.25,open?5.45:3.15,.16,.44,'#eff8ff');
  for(let i=0;i<Math.floor(w);i++)lights.sphere(x-w/2+.5+i,h-.13,front+.40,.095,.135,.095,palette[i%4],7,4);
 }
 for(const [x,z] of WORLD.lamps){lights.box(x,3.26,z,.43,.58,.43,'#ffd382');snow.box(x,3.58,z,.64,.08,.64,'#f2f8ff');}
 for(let tier=0;tier<5;tier++)for(let j=0;j<18;j++){const a=j*Math.PI/9+tier*.55,r=(5.1-tier*.88)*.82;lights.sphere(Math.cos(a)*r,2.8+tier*1.7-.48+Math.sin(j)*.25,Math.sin(a)*r,.12,.12,.12,palette[j%4],6,4);}
 for(const [x,z,w,d,h,c,kind] of WORLD.props){
  if(kind==='bench'){for(let i=0;i<5;i++)wood.box(x-w*.4+i*w*.2,.78,z,.065,.035,d*.91,'#b79573');snow.box(x,.80,z-d*.40,w,.07,.17,'#eaf5fb');}
  if(kind==='fence')snow.box(x,1.15,z,w+.06,.07,d+.06,'#eff7fc');
  if(kind==='stall'){snow.box(x,3.23,z,w+.18,.10,d+.62,'#eef6fb');for(let i=0;i<5;i++)lights.sphere(x-w*.38+i*w*.19,2.94,z+d*.52,.085,.12,.085,palette[i%4],6,4);}
 }
 moon.sphere(-65,58,-85,3.4,3.4,3.4,'#fff0c8',20,10);
 let seed=8123;const rand=()=>((seed=(seed*1664525+1013904223)>>>0)/4294967296);
 // The distant star field is always outside the playable footprint.
 for(let i=0;i<72;i++){const a=rand()*Math.PI*2,r=96+rand()*22,y=29+rand()*56,s=.065+rand()*.10;moon.sphere(Math.cos(a)*r,y,Math.sin(a)*r,s,s,s,'#d7e8ff',5,3);}
 return {wood,snow,lights,moon};
}
export function burstParticles(events,limit=140){
 const result=[];
 for(const e of events){const age=Math.max(0,Math.min(1,e.age));if(age>=1)continue;
  const bright=['giftpop','confetti','surpriseConfetti','bonus','spring','springpad'].includes(e.kind),n=bright?12:8;
  for(let i=0;i<n&&result.length<limit;i++){
   const a=i*2.399+e.seq*.73,dist=.14+age*(1.9+(i%4)*.37),height=(bright?2.8:1.55)*Math.sin(age*Math.PI)+.32;
   result.push({key:bright?'confetti:'+i%3:'powder',x:e.x+Math.cos(a)*dist,y:height,z:e.z+Math.sin(a)*dist,angle:a+age*7,scale:Math.max(.05,1-age)});
  }
 }
 return result;
}
