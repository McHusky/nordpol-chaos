// Atmosphere for the Babylon renderer (rc.7): sky gradient, lighting palettes,
// glowing light/window split, a softly shaded snow field and footprints.
// Everything here is decorative; collision and gameplay data stay untouched.
import {Mesh} from './engine.js';
import {WORLD,BOUNDS,inside} from './world-layout.js';

const hex=c=>{const n=parseInt(c.replace('#',''),16);return [(n>>16&255)/255,(n>>8&255)/255,(n&255)/255];};
const mix=(a,b,t)=>a.map((v,i)=>v+(b[i]-v)*t);
const clamp=(v,a,b)=>Math.max(a,Math.min(b,v));

// Window panes, lamp heads, tree star and every festive light bulb of the static
// village. They are rendered unlit (and glowing at night) instead of shaded.
export const GLOW_COLORS=Object.freeze(['#f9d783','#ffe1a1','#ffe2a0','#ffe0a0','#f9d381','#ffd56d','#fff0a2','#ffe8a0','#fff0ab','#f47d8b','#73d8bf','#8abcf5','#fce096','#e76c58','#80d7bd','#f8e6ab','#e46872','#6dd9af','#ffe7a0','#ed777d','#80dab5','#f5a751']);

// Splits a procedural mesh into the regular part and the triangles whose color is
// listed. Positions, normals and colors are copied unchanged, so both halves
// still line up exactly with the collision geometry.
export function splitByColors(geometry,colors){
 const wanted=colors.map(hex),rest=new Mesh(),glow=new Mesh(),a=geometry.a;
 const match=(r,g,b)=>wanted.some(c=>Math.abs(c[0]-r)<.002&&Math.abs(c[1]-g)<.002&&Math.abs(c[2]-b)<.002);
 for(let i=0;i<a.length;i+=27){
  const target=match(a[i+6],a[i+7],a[i+8])?glow:rest;
  for(let j=0;j<27;j++)target.a.push(a[i+j]);
 }
 return {rest,glow};
}

// Weather palettes. Sky: zenith, upper, horizon, below-horizon colors.
// Lighting budget: lit snow should land near 1.0 (hemi + sun * cos), shadowed snow
// near 0.7, otherwise the sum saturates and real-time shadows become invisible.
export const SKY=Object.freeze({
 day:{zenith:'#3f7fd0',upper:'#86b6ea',horizon:'#dcecf6',fog:'#c6dbee',fogStart:55,fogEnd:150,hemi:.56,hemiColor:'#ffffff',ground:'#9fb3cc',sun:[-.45,-1,.35],sunColor:'#fff1d6',sunPower:.62,shadow:.32,glow:.15,halo:0,stars:0,aurora:0,exposure:1.2},
 // rc.10: a saturated "blue hour" instead of pale lavender: cool sky light, warm low sun,
 // a deep blue-violet fog. The complementary warm/cool split carries most of the depth.
 twilight:{zenith:'#121a4a',upper:'#38408e',horizon:'#ff8f6a',fog:'#55639f',fogStart:42,fogEnd:135,hemi:.6,hemiColor:'#b3c3ff',ground:'#4b4f8c',sun:[-.8,-.5,.3],sunColor:'#ffab73',sunPower:.85,shadow:.3,glow:.8,halo:.7,stars:.45,aurora:.55,exposure:1.3},
 night:{zenith:'#030820',upper:'#0c1d4a',horizon:'#24508f',fog:'#1f3566',fogStart:40,fogEnd:125,hemi:.46,hemiColor:'#a9bfff',ground:'#2f3f73',sun:[.35,-.9,-.45],sunColor:'#a9c0ff',sunPower:.45,shadow:.35,glow:1,halo:1,stars:1,aurora:1,exposure:1.3},
});
export function palette(weather){return SKY[weather]||SKY.twilight;}

// rc.10: festive bulbs read as pastel once they glow. Strongly coloured triangles get
// more saturation (luminance kept), warm-white windows and bulbs stay as they are.
export function vivid(geometry,boost=1.7){
 const a=geometry.a;
 for(let i=0;i<a.length;i+=9){
  const r=a[i+6],g=a[i+7],b=a[i+8],max=Math.max(r,g,b),min=Math.min(r,g,b);
  if(max<=0||(max-min)/max<.4)continue;
  const l=r*.299+g*.587+b*.114;
  a[i+6]=clamp(l+(r-l)*boost,0,1);a[i+7]=clamp(l+(g-l)*boost,0,1);a[i+8]=clamp(l+(b-l)*boost,0,1);
 }
 return geometry;
}

// A unit dome; colors are recomputed per weather from the vertex height.
export function skyDome(radius=180,segments=36,rings=18){
 const m=new Mesh();
 const pt=(i,j)=>{const a=i/segments*Math.PI*2,b=-Math.PI*.18+j/rings*Math.PI*.68;return [Math.cos(b)*Math.cos(a)*radius,Math.sin(b)*radius,Math.cos(b)*Math.sin(a)*radius];};
 for(let j=0;j<rings;j++)for(let i=0;i<segments;i++){const a=pt(i,j),b=pt(i+1,j),c=pt(i+1,j+1),d=pt(i,j+1);m.quad(a,d,c,b,'#ffffff');}
 return m;
}
export function skyColor(weather,y,radius=180){
 // Below the horizon the dome matches the fog, so distant terrain melts into it.
 const p=palette(weather),h=y/radius;
 if(h<=0)return hex(p.fog);
 if(h<.07)return mix(hex(p.fog),hex(p.horizon),h/.07);
 if(h<.3)return mix(hex(p.horizon),hex(p.upper),Math.pow((h-.07)/.23,.8));
 return mix(hex(p.upper),hex(p.zenith),clamp((h-.3)/.45,0,1));
}

// Deterministic value noise, used for snow shading only.
function hash(x,z){const s=Math.sin(x*127.1+z*311.7)*43758.5453;return s-Math.floor(s);}
function noise(x,z){const ix=Math.floor(x),iz=Math.floor(z),fx=x-ix,fz=z-iz,u=fx*fx*(3-2*fx),v=fz*fz*(3-2*fz);
 const a=hash(ix,iz),b=hash(ix+1,iz),c=hash(ix,iz+1),d=hash(ix+1,iz+1);return a+(b-a)*u+(c-a)*v+(a-b-c+d)*u*v;}
export function snowShade(x,z){return noise(x*.07,z*.07)*.6+noise(x*.23+40,z*.23)*.3+noise(x*.9,z*.9)*.1;}

// A gently shaded snow cover above the flat base box. Inside the fence it stays
// perfectly flat (y=0, collision is 2D); outside the fence it rises into drifts.
export function snowField(step=2){
 const m=new Mesh(),[x0,x1,z0,z1]=[BOUNDS[0]-3,BOUNDS[1]+3,BOUNDS[2]-3,BOUNDS[3]+3],light=hex('#f4f9fd'),cool=hex('#cddff0'),warm=hex('#fbf7f2');
 // rc.11: the bounds are no longer symmetric (the Nordwiese lies north of the village).
 const outside=(x,z)=>Math.max(BOUNDS[0]-x,x-BOUNDS[1],BOUNDS[2]-z,z-BOUNDS[3])-1.5;
 const height=(x,z)=>{const o=outside(x,z);return o<=0?0:Math.min(1.6,o*.45)*(.55+snowShade(x+9,z-4)*.9);};
 const color=(x,z)=>{const s=snowShade(x,z),c=mix(cool,light,clamp(s*1.35-.1,0,1));return mix(c,warm,clamp((s-.62)*2.5,0,.35));};
 const v=(x,z)=>[x,height(x,z),z];
 for(let x=x0;x<x1;x+=step)for(let z=z0;z<z1;z+=step){
  const a=v(x,z),b=v(x+step,z),c=v(x+step,z+step),d=v(x,z+step),cc=color(x+step/2,z+step/2);
  m.tri(a,d,c,cc);m.tri(a,c,b,cc);
 }
 return m;
}

// Footprints: a small client-side ring buffer. Prints shrink away over time.
export class Footprints{
 constructor(limit=420,lifetime=14){this.limit=limit;this.lifetime=lifetime;this.prints=[];this.last=new Map();}
 update(actors,t,eye,iceActive=false){
  for(const p of actors){
   if(!p||p.y>.08||p.seat||p.knock||p.sledding||(p.ground||0)>.03||Math.hypot(p.x-eye[0],p.z-eye[2])>32)continue;
   if(iceActive&&Math.hypot(p.x-36,p.z-34)<12)continue;
   if(WORLD.buildings.some(b=>b[7]&&inside(p.x,p.z,b,.2)))continue;
   const key=p.id??p,prev=this.last.get(key);
   if(!prev){this.last.set(key,{x:p.x,z:p.z,side:1});continue;}
   const d=Math.hypot(p.x-prev.x,p.z-prev.z);
   if(d>4){this.last.set(key,{x:p.x,z:p.z,side:prev.side});continue;}
   if(d<.62)continue;
   const a=Math.atan2(p.x-prev.x,p.z-prev.z),side=-prev.side;
   this.prints.push({x:p.x+Math.cos(a)*.16*side,z:p.z-Math.sin(a)*.16*side,a,t});
   this.last.set(key,{x:p.x,z:p.z,side});
  }
  while(this.prints.length>this.limit)this.prints.shift();
  while(this.prints.length&&t-this.prints[0].t>this.lifetime)this.prints.shift();
  if(this.last.size>400)this.last.clear();
 }
 each(t,fn){for(const f of this.prints){const k=1-clamp((t-f.t)/this.lifetime,0,1);fn(f.x,f.z,f.a,.35+.65*k);}}
 clear(){this.prints=[];this.last.clear();}
}

// Breath clouds (rc.8): every elf near the camera exhales a small puff now and then,
// faster while running. Purely visual; returns at most `limit` puffs.
export const BREATH_PERIOD=2.8, BREATH_RUN_PERIOD=1.5, BREATH_LIFE=1.1, BREATH_RANGE=18;
const offset=id=>{let h=0;for(const c of String(id??''))h=(h*31+c.charCodeAt(0))>>>0;return (h%997)/997*BREATH_PERIOD;};
export function breathPuffs(actors,t,eye,limit=60){
 const out=[];
 for(const p of actors){
  if(!p||p.knock||p.seat||out.length>=limit||!(Math.hypot(p.x-eye[0],p.z-eye[2])<=BREATH_RANGE))continue;
  const period=p.running&&p.moving?BREATH_RUN_PERIOD:BREATH_PERIOD,phase=(t+offset(p.id))%period;
  if(phase>BREATH_LIFE)continue;
  const k=phase/BREATH_LIFE,fx=Math.sin(p.a||0),fz=Math.cos(p.a||0),mouth=(p.y||0)+(p.ground||0)+1.42;
  for(let i=0;i<3&&out.length<limit;i++){
   const q=k-i*.13;if(q<0)continue;const d=.45+q*.6+i*.04;
   out.push({x:p.x+fx*d,y:mouth+q*.2+i*.02,z:p.z+fz*d,scale:(.3+q*.95)*(1-q*.6)});
  }
 }
 return out;
}

// Gift rain (rc.8): props that appear several at once fall from the sky for a moment.
// Single gifts (dropped by a player) and the props present when joining appear instantly.
export const GIFT_FALL_SECONDS=.9, GIFT_FALL_HEIGHT=9;
export class FallingGifts{
 constructor(){this.seen=new Map();this.maxSeq=-1;}
 update(props,t){
  const fresh=props.filter(([seq])=>seq>this.maxSeq);
  const animate=this.maxSeq>=0&&fresh.length>=3;
  for(const [seq] of props)if(!this.seen.has(seq))this.seen.set(seq,animate?t:-1e9);
  for(const [seq] of props)this.maxSeq=Math.max(this.maxSeq,seq);
  if(this.maxSeq<0)this.maxSeq=0;
  if(this.seen.size>props.length+64){const keep=new Set(props.map(p=>p[0]));for(const k of this.seen.keys())if(!keep.has(k))this.seen.delete(k);}
 }
 // Height above the resting position and a spin angle while falling.
 offset(seq,t){const age=t-(this.seen.get(seq)??-1e9);if(!(age<GIFT_FALL_SECONDS))return [0,0];const k=1-Math.max(0,age)/GIFT_FALL_SECONDS;return [GIFT_FALL_HEIGHT*k*k,k*6+seq*1.7];}
 clear(){this.seen.clear();this.maxSeq=-1;}
}
