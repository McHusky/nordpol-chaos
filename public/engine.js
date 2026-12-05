import {WORLD,STATIONS} from './world-layout.js';
import {toy,cookieShape,cookieTray,doughBall,wrappedGift,parseItem,SPRINKLES} from './workshop.js';
import {house,houseRoof,roofColor,openRoof,openFacade,openWindows,shopWindow,marketStall,signpost,signBoards} from './village.js';
import {ROOM_PROPS} from './rooms.js';
import {rodelWorld} from './rodel.js';
import {gaudiWorld} from './gaudi.js';
import {TOSS,TRACK_LENGTH,HALF_WIDTH,GATES,trackPoint,trackOffset,gateS,gridSlot,boostPads} from './nordwiese.js';
export {STATIONS};
// A small dependency-free WebGL renderer; all meshes are procedural.
const PI=Math.PI, TAU=PI*2;
const rgbCache=new Map();
function rgb(c){if(Array.isArray(c))return c;if(!rgbCache.has(c)){let s=c.replace('#','');if(s.length===3)s=s.split('').map(x=>x+x).join('');let n=parseInt(s,16);rgbCache.set(c,[(n>>16&255)/255,(n>>8&255)/255,(n&255)/255]);}return rgbCache.get(c);}
const sub=(a,b)=>a.map((v,i)=>v-b[i]);const dot=(a,b)=>a.reduce((s,v,i)=>s+v*b[i],0);const cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];const unit=a=>{let l=Math.hypot(...a)||1;return a.map(v=>v/l)};
function look(eye,at){let z=unit(sub(eye,at)),x=unit(cross([0,1,0],z)),y=cross(z,x);return new Float32Array([x[0],y[0],z[0],0,x[1],y[1],z[1],0,x[2],y[2],z[2],0,-dot(x,eye),-dot(y,eye),-dot(z,eye),1]);}
function perspective(f,asp,n,f2){let t=1/Math.tan(f/2);return new Float32Array([t/asp,0,0,0,0,t,0,0,0,0,(f2+n)/(n-f2),-1,0,0,2*f2*n/(n-f2),0]);}
function mul(a,b){let o=new Float32Array(16);for(let i=0;i<4;i++)for(let j=0;j<4;j++)for(let k=0;k<4;k++)o[i*4+j]+=a[k*4+j]*b[i*4+k];return o;}
export function project(m,x,y,z,w,h){let a=m[0]*x+m[4]*y+m[8]*z+m[12],b=m[1]*x+m[5]*y+m[9]*z+m[13],d=m[3]*x+m[7]*y+m[11]*z+m[15];if(d<.1)return null;return [(a/d*.5+.5)*w,(-b/d*.5+.5)*h,d];}
export class Mesh{
 constructor(){this.a=[];}
 tri(a,b,c,color,n){n=n||unit(cross(sub(b,a),sub(c,a)));let cc=rgb(color);for(let p of [a,b,c])this.a.push(p[0],p[1],p[2],n[0],n[1],n[2],cc[0],cc[1],cc[2]);}
 quad(a,b,c,d,col,n){this.tri(a,b,c,col,n);this.tri(a,c,d,col,n);}
 box(x,y,z,w,h,d,c,rot=0){let s=Math.sin(rot),co=Math.cos(rot),v=[];for(let yy of [-1,1])for(let zz of [-1,1])for(let xx of [-1,1]){let a=xx*w/2,b=zz*d/2;v.push([x+a*co+b*s,y+yy*h/2,z-a*s+b*co]);}for(let f of [[0,2,3,1],[4,5,7,6],[0,1,5,4],[2,6,7,3],[0,4,6,2],[1,3,7,5]]){let [a,b,d,e]=f.map(i=>v[i]);this.quad(a,e,d,b,c);}}
 // rc.17: caps (bit 1 top, bit 2 bottom) lets hidden end discs be skipped to save triangles.
 cyl(x,y,z,r0,r1,h,c,n=10,rot=0,caps=3){let b=y-h/2,t=y+h/2;for(let i=0;i<n;i++){let a=rot+i*TAU/n,k=rot+(i+1)*TAU/n;let p=[x+r0*Math.cos(a),b,z+r0*Math.sin(a)],q=[x+r0*Math.cos(k),b,z+r0*Math.sin(k)],u=[x+r1*Math.cos(a),t,z+r1*Math.sin(a)],v=[x+r1*Math.cos(k),t,z+r1*Math.sin(k)];this.quad(p,u,v,q,c);if(r1>0&&caps&1)this.tri([x,t,z],v,u,c,[0,1,0]);if(r0>0&&caps&2)this.tri([x,b,z],p,q,c,[0,-1,0]);}}
 sphere(x,y,z,rx,ry,rz,c,n=8,m=5){let pt=(i,j)=>{let a=i*TAU/n,b=-PI/2+j*PI/m;return[x+rx*Math.cos(b)*Math.cos(a),y+ry*Math.sin(b),z+rz*Math.cos(b)*Math.sin(a)]};for(let j=0;j<m;j++)for(let i=0;i<n;i++){let a=pt(i,j),b=pt(i,j+1),d=pt(i+1,j+1),e=pt(i+1,j);this.quad(a,b,d,e,c);}}
 // Smooth vertex normals on rounded character parts, retaining low-poly silhouettes.
 smoothSphere(x,y,z,rx,ry,rz,c,n=8,m=5){let cc=rgb(c);const pt=(i,j)=>{let a=i*TAU/n,b=-PI/2+j*PI/m;let u=[Math.cos(b)*Math.cos(a),Math.sin(b),Math.cos(b)*Math.sin(a)];return [[x+rx*u[0],y+ry*u[1],z+rz*u[2]],unit([u[0]/rx,u[1]/ry,u[2]/rz])];};const add=(...ps)=>{for(const [v,n] of ps)this.a.push(...v,...n,...cc);};for(let j=0;j<m;j++)for(let i=0;i<n;i++){let a=pt(i,j),b=pt(i,j+1),d=pt(i+1,j+1),e=pt(i+1,j);add(a,b,d);add(a,d,e);}}
 disk(x,y,z,rx,rz,c,n=16){for(let i=0;i<n;i++){let a=i*TAU/n,b=(i+1)*TAU/n;this.tri([x,y,z],[x+rx*Math.cos(b),y,z+rz*Math.sin(b)],[x+rx*Math.cos(a),y,z+rz*Math.sin(a)],c,[0,1,0]);}}
 roof(x,y,z,w,d,h,c){let a=[x-w/2,y,z-d/2],b=[x+w/2,y,z-d/2],e=[x-w/2,y,z+d/2],f=[x+w/2,y,z+d/2],u=[x,y+h,z-d/2],v=[x,y+h,z+d/2];this.tri(a,u,b,c);this.tri(e,f,v,c);this.quad(a,e,v,u,c);this.quad(b,u,v,f,c);}
}
export class Renderer{
 constructor(canvas){this.canvas=canvas;let gl=this.gl=canvas.getContext('webgl',{antialias:true,alpha:false,powerPreference:'high-performance'});if(!gl)throw Error('WebGL ist auf diesem Gerät nicht verfügbar.');let shader=(type,source)=>{let s=gl.createShader(type);gl.shaderSource(s,source);gl.compileShader(s);if(!gl.getShaderParameter(s,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(s));return s};let v=shader(gl.VERTEX_SHADER,`attribute vec3 p;attribute vec3 n;attribute vec3 c;uniform mat4 vp;uniform vec3 eye;varying vec3 color;varying float fog;void main(){float lit=.65+.35*max(0.,dot(normalize(n+vec3(.0001)),normalize(vec3(-.5,.9,.45))));color=c*lit;fog=smoothstep(42.,105.,distance(p,eye));gl_Position=vp*vec4(p,1.);}`),f=shader(gl.FRAGMENT_SHADER,`precision mediump float;varying vec3 color;varying float fog;void main(){gl_FragColor=vec4(mix(color,vec3(.57,.72,.83),fog*.83),1.);}`);this.program=gl.createProgram();gl.attachShader(this.program,v);gl.attachShader(this.program,f);gl.linkProgram(this.program);if(!gl.getProgramParameter(this.program,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(this.program));gl.useProgram(this.program);this.attrs=['p','n','c'].map(x=>gl.getAttribLocation(this.program,x));this.vp=gl.getUniformLocation(this.program,'vp');this.eye=gl.getUniformLocation(this.program,'eye');this.static=gl.createBuffer();this.dynamic=gl.createBuffer();gl.enable(gl.DEPTH_TEST);gl.clearColor(.47,.67,.82,1);}
 upload(mesh){let gl=this.gl;gl.bindBuffer(gl.ARRAY_BUFFER,this.static);gl.bufferData(gl.ARRAY_BUFFER,new Float32Array(mesh.a),gl.STATIC_DRAW);this.count=mesh.a.length/9;}
 draw(mesh,eye,at){let gl=this.gl,cv=this.canvas,dpr=Math.min(devicePixelRatio||1,1.5)*({low:.65,medium:.85,high:1}[this.qualityName]||.85);let w=Math.max(1,Math.floor(cv.clientWidth*dpr)),h=Math.max(1,Math.floor(cv.clientHeight*dpr));if(cv.width!==w||cv.height!==h){cv.width=w;cv.height=h;}gl.viewport(0,0,w,h);gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);this.matrix=mul(perspective(PI/3,w/h,.12,160),look(eye,at));gl.uniformMatrix4fv(this.vp,false,this.matrix);gl.uniform3fv(this.eye,eye);let bind=buf=>{gl.bindBuffer(gl.ARRAY_BUFFER,buf);this.attrs.forEach((v,i)=>{gl.enableVertexAttribArray(v);gl.vertexAttribPointer(v,3,gl.FLOAT,false,36,i*12)})};bind(this.static);gl.drawArrays(gl.TRIANGLES,0,this.count);bind(this.dynamic);gl.bufferData(gl.ARRAY_BUFFER,new Float32Array(mesh.a),gl.DYNAMIC_DRAW);gl.drawArrays(gl.TRIANGLES,0,mesh.a.length/9);}
}
export function gift(m,x,y,z,size,c='#c74449',r=0){m.box(x,y+size*.5,z,size,size,size,c,r);m.box(x,y+size*.5+.01,z,size*.21,size*1.02,size*1.02,'#f8d06d',r);m.box(x,y+size*.5+.02,z,size*1.02,size*1.02,size*.21,'#f8d06d',r);m.box(x,y+size*1.08,z,size*.65,size*.14,size*.3,'#f8d06d',r);}
// rc.17: no end discs where nobody sees them (tiny tips, snow caps inside the branches, the
// ground under the trunk, branch undersides of the forest ring outside the fence).
// rc.18: the far forest ring (under=false, 70 m and more away) uses seven sides instead of nine.
function pine(m,x,z,s=1,c='#286a55',under=true){const n=under?9:7;m.cyl(x,.75*s,z,.26*s,.22*s,1.5*s,'#775447',under?7:5,0,1);for(let i=0;i<3;i++){let y=(1.6+i*1.1)*s,r=(1.65-i*.42)*s;m.cyl(x,y,z,r,.07*s,2.1*s,c,n,0,under?2:0);m.cyl(x,y+.34*s,z,r*.84,.03*s,1.6*s,'#e5f1f6',n,0,0);}}
// rc.18: a lantern instead of a glowing cube: iron post with a foot, corner posts, glazing bars
// (two crossed slabs and a band show as bars on all four faces), a pyramid cap and a finial.
const IRON='#2b3442';
function lamp(m,x,z){
 m.cyl(x,.14,z,.24,.15,.28,IRON,6,0,1);m.cyl(x,1.55,z,.1,.09,2.6,IRON,6,0,0);m.cyl(x,2.9,z,.09,.2,.14,IRON,6,0,1);
 m.box(x,3.25,z,.42,.56,.42,'#f9d381');
 for(const sx of [-1,1])for(const sz of [-1,1])m.box(x+sx*.23,3.25,z+sz*.23,.06,.6,.06,IRON);
 m.box(x,3.25,z,.45,.56,.03,IRON);m.box(x,3.25,z,.03,.56,.45,IRON);m.box(x,3.3,z,.45,.03,.45,IRON);
 m.box(x,2.96,z,.56,.05,.56,IRON);m.box(x,3.55,z,.56,.05,.56,IRON);
 m.cyl(x,3.74,z,.43,.05,.34,IRON,4,Math.PI/4,2);m.sphere(x,3.97,z,.06,.07,.06,'#c9a24a',5,3);
 m.disk(x,.025,z,.8,.8,'#d9e3ed');
}
function crate(m,x,z,col){m.box(x,.45,z,1.45,.9,1.45,col);m.box(x,.94,z,1.56,.14,1.56,'#ac7953');for(let a of [-.57,.57])m.box(x+a,.49,z+.74,.12,.87,.07,'#e3b785');}
export function snowman(m,x,z,s=1){m.sphere(x,.65*s,z,.72*s,.7*s,.72*s,'#f6fbff');m.sphere(x,1.6*s,z,.54*s,.53*s,.54*s,'#f6fbff');m.sphere(x,2.37*s,z,.43*s,.43*s,.43*s,'#ffffff');m.cyl(x,2.65*s,z,.56*s,.56*s,.09*s,'#384b64',9);m.cyl(x,2.93*s,z,.34*s,.31*s,.5*s,'#384b64',9);m.cyl(x,1.99*s,z,.48*s,.46*s,.16*s,'#cb4e49',9);for(let a of [-1,1])m.sphere(x+a*.17*s,2.45*s,z+.36*s,.065*s,.07*s,.065*s,'#25354a',5,3);m.sphere(x,2.34*s,z+.46*s,.11*s,.09*s,.21*s,'#ef9542',6,4);}
// Interior roofs are separate meshes in Babylon, so the camera never gets stuck under one.
// rc.17: shingled snowy roofs with icicles and timbered gables (village.js).
// rc.18: a walkable house (flag 'room') keeps its own shingle roof, gables and chimney there.
export function worldRoofs(){return WORLD.buildings.filter(b=>b[7]).map(b=>{const m=new Mesh();if(b[7]==='room'){const [key,x,z,w,d,h,c]=b;houseRoof(m,x,z,w,d,h,c,roofColor(key));}else openRoof(m,b);return [b,m];});}
export function ornament(m,x,y,z,color){const c={red:'#e14d64',blue:'#49b8ee',gold:'#ffd45b'}[color]||'#e14d64';m.sphere(x,y,z,.42,.42,.42,c,10,6);m.cyl(x,y+.43,z,.12,.12,.17,'#ffe7a4',8);}
// rc.13: a toy on the belt or in the hands (teddy, train, robot, rocket), see workshop.js.
export function cargo(m,x,y,z,kind,broken=false){toy(m,x,y,z,kind,broken);}
// rc.10: the plaza is laid in rings of cobbles with snow in the joints and two brick bands,
// instead of large pale slabs. Purely visual: collision on the plaza stays flat.
export function plaza(m,inner=3.1,outer=11.7){
 let seed=5113;const rand=()=>((seed=(seed*1664525+1013904223)>>>0)/4294967296);
 const stone=['#959eb1','#9fa7b9','#a8afbe','#8f97a9','#a6a4aa'],brick=['#a5675f','#985f58','#ad7065'];
 const ring=.68,gap=.075,top=.066,low=.03;
 for(let r0=inner,k=0;r0+ring<=outer;r0+=ring,k++){
  const r1=r0+ring,band=k===3||r1+ring>outer,count=Math.max(8,Math.round(TAU*(r0+r1)/2/(band?.62:.86))),shift=rand()*TAU;
  for(let i=0;i<count;i++){
   const color=rand()<.1&&!band?'#e3ecf5':band?brick[i%3]:stone[Math.floor(rand()*stone.length)];
   const a0=shift+i*TAU/count+gap/2/r0,a1=shift+(i+1)*TAU/count-gap/2/r0,ri=r0+gap/2,ro=r1-gap/2,h=top-rand()*.012;
   const P=(r,a,y)=>[Math.cos(a)*r,y,Math.sin(a)*r],bevel=.06;
   const t=[P(ri+bevel,a0+bevel/ri,h),P(ro-bevel,a0+bevel/ro,h),P(ro-bevel,a1-bevel/ro,h),P(ri+bevel,a1-bevel/ri,h)];
   const b=[P(ri,a0,low),P(ro,a0,low),P(ro,a1,low),P(ri,a1,low)];
   m.quad(t[0],t[3],t[2],t[1],color,[0,1,0]);
   for(let j=0;j<4;j++){const n=(j+1)%4;m.quad(b[j],t[j],t[n],b[n],color);}
  }
 }
}
// rc.10 fir: five scalloped tiers on the old envelope (the ornament slots still sit on it),
// two greens per tier, snow-dusted branch tips and a dark underside.
export const TREE_TIERS=Object.freeze([0,1,2,3,4].map(i=>({base:1.125+i*1.7,height:3.35,radius:5.1-i*.88})));
function tierRadius(t,y){const f=(y-t.base)/t.height;if(f<0||f>1)return 0;return f<.45?t.radius*(1-f/.45*.4):(t.radius*.6)*(1-(f-.45)/.55)+.12*((f-.45)/.55);}
export function treeRadius(y){return Math.max(0,...TREE_TIERS.map(t=>tierRadius(t,y)));}
export function treeTips(){const tips=[];for(const [i,t] of TREE_TIERS.entries()){const n=20;for(let k=0;k<n;k+=2){const a=k*TAU/n+i*.31;tips.push([Math.cos(a)*t.radius*1.04,t.base-.12,Math.sin(a)*t.radius*1.04,i]);}}return tips;}
export function christmasTree(m){
 m.cyl(0,1.5,0,.95,.72,3.0,'#6b4632',12);
 const face=(a,b,c,col,out)=>{const n=unit(cross(sub(b,a),sub(c,a)));if(dot(n,out)<0)m.tri(a,c,b,col);else m.tri(a,b,c,col);};
 for(const [i,t] of TREE_TIERS.entries()){
  const n=20,dark=i%2?'#226f4c':'#1b6544',light=i%2?'#33925f':'#2c8657',under='#13442f',snow='#eef5fb';
  const hem=[],mid=[],apex=[0,t.base+t.height,0];
  for(let k=0;k<n;k++){const a=k*TAU/n+i*.31,tip=k%2===0;
   hem.push([Math.cos(a)*t.radius*(tip?1.04:.88),t.base+(tip?-.12:.24),Math.sin(a)*t.radius*(tip?1.04:.88)]);
   const am=a+(tip?0:.04);mid.push([Math.cos(am)*t.radius*.6,t.base+t.height*.45,Math.sin(am)*t.radius*.6]);}
  for(let k=0;k<n;k++){const q=(k+1)%n,out=[Math.cos(k*TAU/n),.6,Math.sin(k*TAU/n)];
   face(hem[k],mid[k],mid[q],dark,out);face(hem[k],mid[q],hem[q],dark,out);
   face(mid[k],apex,mid[q],light,out);
   face(hem[k],hem[q],[0,t.base+.5,0],under,[0,-1,0]);}
  // Snow on every branch tip: a small cap on the upper surface, lifted off it slightly.
  for(let k=0;k<n;k+=2){const T=hem[k],M=mid[k],N1=hem[(k+n-1)%n],N2=hem[(k+1)%n],a=k*TAU/n+i*.31,lift=[Math.cos(a)*.03,.035,Math.sin(a)*.03];
   const L=(p,q,f)=>[p[0]+(q[0]-p[0])*f+lift[0],p[1]+(q[1]-p[1])*f+lift[1],p[2]+(q[2]-p[2])*f+lift[2]];
   const tip=L(T,T,0),up=L(T,M,.3),s1=L(T,N1,.4),s2=L(T,N2,.4),out=[Math.cos(a),.8,Math.sin(a)];
   face(up,s1,tip,snow,out);face(up,tip,s2,snow,out);}
 }
 // A gold ribbon winds four times around the tree.
 let prev=null;for(let s=0;s<=160;s++){const f=s/160,y=1.5+f*8.6,a=f*TAU*4+.4,r=treeRadius(y)+.06,c=Math.cos(a),sn=Math.sin(a),p=[c*r,y,sn*r];
  if(prev)face(prev[0],p,[p[0],p[1]+.17,p[2]],'#d9a441',[c,0,sn]),face(prev[0],[p[0],p[1]+.17,p[2]],prev[1],'#d9a441',[c,0,sn]);
  prev=[p,[p[0],p[1]+.17,p[2]]];}
}
// A faceted five-pointed star, two crossed copies so it reads from every side.
export function treeStar(m,x,y,z){
 for(const rot of [0,PI/2]){const c=Math.cos(rot),s=Math.sin(rot),P=(u,v,w)=>[x+u*c+w*s,y+v,z-u*s+w*c],rim=[];
  for(let k=0;k<10;k++){const a=PI/2+k*PI/5,r=k%2?.42:.98;rim.push([Math.cos(a)*r,Math.sin(a)*r]);}
  for(let k=0;k<10;k++){const p=rim[k],q=rim[(k+1)%10];for(const w of [.24,-.24]){const f=P(0,0,w),A=P(p[0],p[1],0),Bq=P(q[0],q[1],0);if(w>0)m.tri(f,A,Bq,'#ffd56d');else m.tri(f,Bq,A,'#ffd56d');}}}
 m.sphere(x,y,z,.3,.3,.3,'#fff0a2',8,5);
}
// rc.11 Nordwiese: sleigh track, gates, boost arrows, start grid, tree toss field, fir piles
// and Santa's corner. All of it is flat or thin decoration; nothing here blocks anybody.
const BOUNDS_N=WORLD.bounds[3];
const RIM='#d8323f',CREAM='#f7f4ee',BULBS=['#fff0ab','#f47d8b','#73d8bf','#8abcf5'];
function firPile(m,x,z){
 for(const dz of [-1.1,1.1]){m.box(x,.22,z+dz,1.5,.44,.18,'#6e4b35');m.box(x,.46,z+dz,1.6,.08,.3,'#8b6446');}
 const log=(lx,ly,flip)=>{m.box(x+lx,ly,z,.16,.16,2.9,'#6e4b35');for(let j=0;j<5;j++){const r=.5-j*.085,zz=z+(flip?1:-1)*(-.95+j*.48);m.sphere(x+lx,ly+.06,zz,r,r*.72,.36,j%2?'#2f7a5c':'#2a6f53',8,3);m.sphere(x+lx,ly+.06+r*.55,zz,r*.75,r*.25,.3,'#e8f3f8',7,2);}};
 log(-.42,.62,false);log(.42,.62,true);log(0,1.05,false);
}
function gateArch(m,k){
 const p=trackPoint(gateS(k)),rot=Math.atan2(-p.tx,-p.tz),span=HALF_WIDTH+.75,finish=k===0,top=finish?5:4.3;
 for(const q of [-1,1]){const x=p.x-p.tz*span*q,z=p.z+p.tx*span*q;
  for(let j=0;j<(finish?6:5);j++)m.box(x,.43+j*.86,z,.3,.86,.3,j%2?CREAM:RIM,rot);
  m.sphere(x,top+.3,z,.26,.26,.26,'#ffd56d',8,5);}
 m.box(p.x,top,p.z,span*2+.3,.34,.42,'#2f7a5c',rot);m.box(p.x,top+.2,p.z,span*2+.2,.08,.36,'#eef6fb',rot);
 for(let j=0;j<=12;j++){const f=j/12-.5,x=p.x-p.tz*span*2*f,z=p.z+p.tx*span*2*f;m.sphere(x,top-.28-Math.sin((j/12)*Math.PI)*.18,z,.13,.16,.13,BULBS[j%4],5,3);}
 if(finish){// checkered banner under the beam and a checkered line on the snow
  const cells=16,h=.55;for(let j=0;j<cells;j++)for(let r=0;r<2;r++){const f0=j/cells-.5,f1=(j+1)/cells-.5,y0=top-.45-r*h,c=(j+r)%2?'#1c1c22':CREAM;
   const P=(f,y)=>[p.x-p.tz*span*2*f*.96,y,p.z+p.tx*span*2*f*.96];m.quad(P(f0,y0),P(f1,y0),P(f1,y0-h),P(f0,y0-h),c,[p.tx,0,p.tz]);m.quad(P(f0,y0),P(f0,y0-h),P(f1,y0-h),P(f1,y0),c,[-p.tx,0,-p.tz]);}
  for(let j=0;j<14;j++)for(let r=0;r<2;r++){const d=(j-6.5)*HALF_WIDTH*2/14,[x,z]=trackOffset(gateS(0)+(r-.5)*.9,d);m.box(x,.045,z,HALF_WIDTH*2/14,.02,.9,(j+r)%2?'#1c1c22':CREAM,rot);}
 }
}
// rc.12 award podium: coloured steps with a snowy rim and the place number on the side facing
// the audience (south, -z). Seen from there +x is on the left, so the digit is mirrored in x.
const DIGITS={1:'bc',2:'abged',3:'abgcd'};
function podiumStep(m,x,z,w,d,h,c){
 const place=WORLD.podium.steps.find(s=>Math.abs(s[1]-x)<1e-6&&Math.abs(s[2]-z)<1e-6)?.[0]||1;
 m.box(x,h/2,z,w,h,d,c);m.box(x,h+.03,z,w+.06,.06,d+.06,'#f4f8fb');m.box(x,.045,z,w+.1,.09,d+.1,'#7a5a43');
 const fz=z-d/2-.012,cy=h/2+.03,dh=Math.min(.34,h*.62),dw=dh*.56,t=dh*.17,right=-dw/2,left=dw/2;
 const seg={a:[0,dh/2,dw,t],g:[0,0,dw,t],d:[0,-dh/2,dw,t],b:[right,dh/4,t,dh/2],c:[right,-dh/4,t,dh/2],e:[left,-dh/4,t,dh/2],f:[left,dh/4,t,dh/2]};
 for(const k of DIGITS[place])m.box(x+seg[k][0],cy+seg[k][1],fz,seg[k][2],seg[k][3],.02,'#fffaf0');
}
// Red carpet between the podium and the audience (above the cobbles, which stay below 7 cm).
function podiumCarpet(m){const z=Math.min(...WORLD.podium.steps.map(s=>s[2]))-WORLD.podium.size/2-1.35;
 m.box(0,.08,z,5.4,.02,2.6,'#a3212c');m.box(0,.084,z,5,.02,2.3,'#c4252f');for(const q of [-1,1])m.box(q*2.52,.088,z,.08,.02,2.5,'#f2c14e');}
function nordwiese(m){
 // Packed snow of the track, two runner grooves and the coloured edge posts.
 const step=TRACK_LENGTH/180;
 for(let i=0;i<180;i++){const s0=i*step,s1=s0+step,[ax,az]=trackOffset(s0,HALF_WIDTH),[bx,bz]=trackOffset(s1,HALF_WIDTH),[cx,cz]=trackOffset(s1,-HALF_WIDTH),[dx,dz]=trackOffset(s0,-HALF_WIDTH);
  m.quad([ax,.03,az],[bx,.03,bz],[cx,.03,cz],[dx,.03,dz],i%2?'#c6d7e7':'#c1d3e4',[0,1,0]);
  const strip=(d0,d1,y,col)=>{const [ux,uz]=trackOffset(s0,d0),[vx,vz]=trackOffset(s1,d0),[wx,wz]=trackOffset(s1,d1),[yx,yz]=trackOffset(s0,d1);m.quad([ux,y,uz],[vx,y,vz],[wx,y,wz],[yx,y,yz],col,[0,1,0]);};
  for(const g of [-3.2,-1.4,1.4,3.2])strip(g-.12,g+.12,.036,'#afc5d9');
  // Red and white curbs along both edges.
  strip(HALF_WIDTH-.5,HALF_WIDTH,.04,i%2?RIM:CREAM);strip(-HALF_WIDTH,-HALF_WIDTH+.5,.04,i%2?RIM:CREAM);
  // A packed snow wall on the outside of both curves (the village side stays open).
  if(s0>=2*WORLD.track.half-.01){const prof=[[0,0],[.5,.32],[1.3,.62],[2.3,.58],[3.1,.28],[3.7,0]];for(let j=0;j<prof.length-1;j++){const P=(ss,k)=>{const [x,z]=trackOffset(ss,-HALF_WIDTH-.5-prof[k][0]);return [x,prof[k][1],z];};m.quad(P(s0,j),P(s1,j),P(s1,j+1),P(s0,j+1),j<2?'#e4eef6':'#f2f8fc');}}
  if(i%4===0)for(const q of [-1,1]){const [x,z]=trackOffset(s0,q*(HALF_WIDTH+.35));m.cyl(x,.45,z,.08,.08,.9,RIM,7,0,1);for(const y of [.2,.5,.8])m.cyl(x,y,z,.085,.085,.1,CREAM,7,0,0);m.sphere(x,.94,z,.1,.07,.1,'#f8fcff',6,3);}
 }
 for(let k=0;k<GATES;k++)gateArch(m,k);
 // Boost pads: a gold disc with three glowing arrows along the direction of travel.
 for(const [s,d] of WORLD.track.boosts){const p=trackPoint(s),[x,z]=trackOffset(s,d),rot=Math.atan2(p.tx,p.tz);m.disk(x,.05,z,1.7,1.7,'#f2c14e',20);m.disk(x,.055,z,1.35,1.35,'#c9861f',20);
  for(let j=-1;j<=1;j++){const cx=x+p.tx*j*.75,cz=z+p.tz*j*.75;for(const q of [-1,1])m.box(cx-p.tz*q*.34-p.tx*.22,.07,cz+p.tx*q*.34-p.tz*.22,.2,.03,.9,'#ffd56d',rot+q*.85);}}
 // Start grid boxes for the first three rows.
 for(let i=0;i<21;i++){const [x,z]=gridSlot(i);m.box(x+.75,.04,z,.08,.015,1.2,CREAM);for(const q of [-1,1])m.box(x+.3,.04,z+q*.6,.9,.015,.08,CREAM);}
 // Tree toss: throwing area, the red foul line, field side lines and distance markers.
 const [f0,f1]=TOSS.field,line=TOSS.line,far=line+TOSS.markers.at(-1)+3;
 m.box(line-6,.032,(f0+f1)/2,12,.02,f1-f0,'#d9e6f0');m.box(line,.05,(f0+f1)/2,.28,.03,f1-f0,RIM);
 for(const z of [f0,f1]){m.box((line+far)/2,.045,z,far-line,.02,.12,'#8fb3d1');for(const q of [line,far]){m.cyl(q,.6,z,.06,.06,1.2,'#6b4a33',6);m.tri([q,1.18,z],[q+.7,1.0,z],[q,.82,z],RIM);}}
 for(const d of TOSS.markers){const x=line+d;m.box(x,.045,(f0+f1)/2,.12,.02,f1-f0,'#9bbad6');for(const z of [f0-.5,f1+.5]){m.cyl(x,.6,z,.06,.06,1.2,'#6b4a33',6);m.box(x,1.18,z,.9,.42,.06,d%20?'#2f7fd1':'#3aa572');m.box(x,1.18,z,.75,.28,.08,CREAM);}}
 // Santa's corner: a red carpet, a gift pile and a signpost from the village path.
 const [sx,sz]=WORLD.santa;m.box(sx,.03,sz,3.2,.02,2.2,'#a3212c');m.box(sx,.035,sz,2.8,.02,1.8,'#c4252f');
 for(const [dx,dz,c,s,r] of [[-2.1,.6,'#3aa572',.6,.3],[-2.6,-.3,'#2f7fd1',.5,.8],[2.1,.5,'#e04a5b',.55,.2],[2.5,-.4,'#f2c14e',.45,1],[-2.2,-.1,'#c4252f',.35,.5]])gift(m,sx+dx,.02,sz+dz,s,c,r);
 for(const q of [-1,1]){m.cyl(q*4.2,2.2,50.5,.16,.14,4.4,'#7a5a43',8);m.sphere(q*4.2,4.5,50.5,.22,.22,.22,'#ffd56d',8,5);}
 m.box(0,4.05,50.5,8.6,.9,.2,'#2f7a5c');m.box(0,4.05,50.5,7.6,.6,.24,'#b8333d');for(let j=0;j<=14;j++)m.sphere(-4.2+j*.6,3.55,50.62,.09,.11,.09,BULBS[j%4],6,4);
}
export function world(){let m=new Mesh();
 m.box(0,-.52,32.5,142,1,179,'#e3eff7');m.disk(0,.01,0,13,12,'#dde8f2',40);
 // Paths connect the plaza to each district. Snow remains on the verges. Since rc.12 the same
 // list (WORLD.paths) tells the snowman game where there is no deep snow.
 for(const [x,z,w,d] of WORLD.paths)m.box(x,.02,z,w,.035,d,'#c7dce9');
 plaza(m);
 m.disk(36,.045,34,12,12,'#77bddb',48);m.disk(36,.054,34,10.8,10.8,'#a7dce9',48);
 for(let i=0;i<22;i++){let a=i*TAU/22;m.box(36+Math.cos(a)*7,.06,34+Math.sin(a)*7,2.4,.01,.07,'#d7f0f9',a);}
 for(const b of WORLD.buildings){const [key,x,z,w,d,h,c,open]=b;
  if(open!==true){house(m,x,z,w,d,h,c,roofColor(key),key,open==='room');continue;}
  // Small parquet strips avoid large near-plane triangles in the compatibility renderer.
  for(let ix=0;ix<12;ix++)for(let iz=0;iz<8;iz++){let xx=x-11+(ix*2),zz=z-10.5+(iz*3);m.box(xx,.035,zz,1.96,.07,2.96,((ix+iz)%3===0?'#ac8866':(ix+iz)%3===1?'#977556':'#a17e5c'));}
  // Interior skirting and timber wall panels (attached to the collision walls).
  for(let q of [-1,1]){m.box(x+q*11.58,1.05,z,.12,2.1,d-.7,'#765744');m.box(x+q*11.47,2.05,z,.19,.15,d-.7,'#b88d65');for(let j=0;j<6;j++)m.box(x+q*11.45,3.8,z-10+j*4,.20,3.8,.22,'#745340');}
  m.box(x,1.05,z-11.58,w-.8,2.1,.12,'#765744');m.box(x,2.07,z-11.47,w-.8,.13,.2,'#b88d65');
  for(let j=0;j<5;j++)m.box(x-9+j*4.5,3.65,z-11.45,2.15,1.65,.14,'#5f493e');
  // rc.18: real panes with muntins instead of glowing boxes (they stay crisp, see babylon-renderer.js).
  for(const win of openWindows(b))shopWindow(m,...win);
  // Interior holiday pennants and colored lights above the workspace.
  for(let j=0;j<17;j++){let xx=x-10+j*1.25,yy=4.8-.5*Math.sin(j/16*Math.PI);m.sphere(xx,yy,z-8,.13,.16,.13,['#f8e6ab','#e46872','#6dd9af'][j%3],6,4);m.tri([xx-.22,yy-.19,z-8],[xx+.22,yy-.19,z-8],[xx,yy-.65,z-8],j%2?'#be5261':'#65a68a');}
  // Painted travel lanes; these are markings, not obstacles.
  if(key==='factory'){for(let j=0;j<8;j++){let xx=x-8+j*2.2;for(let zz of [-32,-24,-18]){m.box(xx,.105,zz,.92,.012,.09,'#f1cb75',-.55);m.box(xx,.105,zz+.42,.92,.012,.09,'#f1cb75',.55);}}}

  // Wall geometry is exactly the server footprint; an actual open doorway, not a painted door.
  for(const [wx,wz,ww,dd,hh,col] of WORLD.walls)if(Math.abs(wx-x)<=w/2+.1&&Math.abs(wz-z)<=d/2+.1)m.box(wx,hh/2,wz,ww,hh,dd,col);
  for(let q of [-1,1]){m.box(x+q*2.7,2.3,z+d/2+.05,.45,4.6,.8,'#69473b');for(let j=0;j<12;j++)m.box(x+q*2.7,.2+j*.37,z+d/2+.48,.24,.28,.13,j%2?'#f7e5d6':'#b6444b');
  }
  m.box(x,5.25,z+d/2+.17,5.8,.6,.7,'#67463e');openFacade(m,b);m.box(x,5.64,z+d/2+.20,w+.2,.22,.52,'#f1f7fc');
  for(let j=0;j<23;j++)m.sphere(x-w/2+.5+j,5.1,z+d/2+.5,.10,.13,.1,['#ffe7a0','#ed777d','#80dab5'][j%3],6,3);
  for(let q of [-1,1]){m.box(x+q*(w/2-.65),4.4,z,w*.02,.25,d-.8,'#654738');}
  // Ceiling beams sit above the walkable camera height and do not block players.
  for(let j=0;j<5;j++)m.box(x,5.45,z-10+j*5,w-.5,.32,.28,'#705044');
 }
 // Static props and collision footprints are generated from the same layout.
 for(const [x,z,w,d,h,c,kind] of WORLD.props){
  if(kind==='treebase'||kind==='pine'||kind==='lamp'||kind==='sleigh'||kind==='reindeer'||kind==='cannon')continue;
  if(ROOM_PROPS[kind]){ROOM_PROPS[kind](m,x,z,w,d,h,c);continue;}
  if(kind==='stall'){marketStall(m,x,z,w,d,h,c);continue;}
  if(kind==='signpost'){signpost(m,x,z,signBoards(WORLD.signs).filter(b=>b.post[0]===x&&b.post[1]===z));continue;}
  if(kind==='firpile'){firPile(m,x,z);continue;}
  if(kind==='podium'){podiumStep(m,x,z,w,d,h,c);continue;}
  if(kind==='snowman'){snowman(m,x,z,1.2);continue;}
  if(kind==='belt'){m.box(x,.5,z,w,.9,d,c);m.box(x,1.02,z,w,.15,d,'#283d49');for(let q of [-1,1])m.box(x,1.14,z+q*d/2,w,.19,.12,'#8ba4ad');for(let j=-w/2+.3;j<w/2;j+=.65)m.box(x+j,1.115,z,.12,.04,d-.15,'#53717d');for(let j=-w/2+.8;j<w/2;j+=2.6)m.box(x+j,.27,z,.34,.54,d,'#526776');continue;}
  if(kind==='fence'){m.box(x,.66,z,w,.19,d,c);m.box(x,1.03,z,w,.15,d,c);for(let i=0;i<=Math.ceil(Math.max(w,d)/2);i++){let f=i/Math.ceil(Math.max(w,d)/2)-.5;m.box(x+(w>d?f*w:0),.58,z+(d>w?f*d:0),.22,1.16,.22,'#745643');}continue;}
  if(kind==='wrapper'){m.box(x,h*.5,z,w,h,d,'#b77a48');m.box(x,h+.04,z,w+.12,.14,d+.12,'#dfba8a');m.box(x,h+.38,z,w*.8,.7,d*.72,'#536b74');m.cyl(x,h+.84,z,.48,.48,w*.7,c,12);m.cyl(x,h+.84,z,.12,.12,w*.74,'#e8e0cf',8);m.box(x,h+.5,z+d*.36,.95,.45,.12,'#1f3a47');for(let j=0;j<3;j++)m.box(x-.35+j*.35,h+.08,z+d*.42,.3,.12,.22,c);continue;}
  if(kind==='bench'){m.box(x,.68,z,w,.16,d,c);m.box(x,1.02,z-d*.37,w,.54,.12,c);for(let q of [-1,1])m.box(x+q*w*.35,.34,z,.15,.68,d*.8,'#644c40');continue;}
  m.box(x,h*.5,z,w,h,d,c);m.box(x,h+.04,z,w+.12,.14,d+.12,'#dfba8a');
  if(kind==='oven'){m.box(x,h*.55,z+d/2+.07,w*.67,h*.56,.13,'#392c30');m.box(x,h*.55,z+d/2+.15,w*.45,h*.25,.08,'#f5a751');m.box(x+.9,h+.45,z-.5,.6,.9,.55,'#725650');}
  else if(kind==='wrapper'){m.box(x,h+.38,z,w*.8,.7,d*.72,'#536b74');m.cyl(x,h+.84,z,.48,.48,.3,'#d64c55',10);m.box(x,h+.5,z+d*.36,.95,.45,.12,'#1f3a47');for(let j=0;j<3;j++)m.sphere(x-.28+j*.28,h+.5,z+d*.44,.075,.075,.075,['#f3c75e','#83d5a4','#e36668'][j],7,4);}
  else if(kind==='ingredients'){for(const [dz,dough] of [[-2.6,'butter'],[2.6,'ginger']]){m.cyl(x+.2,h+.18,z+dz,.62,.5,.36,'#e9e2d2',14);doughBall(m,x+.2,h+.2,z+dz,dough);for(let j=0;j<2;j++)m.cyl(x-.45,h+.3,z+dz+(j?.75:-.75),.24,.24,.6,dough==='butter'?'#f4ecd8':'#b9805a',9);}m.box(x+.2,h+.02,z,1.2,.04,.9,'#e8d6b3');m.box(x+.2,h+.11,z,.14,.14,.95,'#c99a68');for(const q of [-1,1])m.box(x+.2,h+.11,z+q*.6,.07,.07,.25,'#a87b52');}
  else if(kind==='cutter'){m.box(x,h+.02,z,w-.3,.03,d-.3,'#ead9b8');const sides=[[-w/2+.35,0,'star'],[0,d/2-.32,'heart'],[w/2-.35,0,'tree']];for(const [dx,dz,shape] of sides){cookieShape(m,shape,x+dx,h+.09,z+dz,.2,.12,'#aeb7c2');cookieShape(m,shape,x+dx,h+.1,z+dz,.15,.13,'#ead9b8');}m.box(x,h+.11,z-.3,1.1,.15,.15,'#c99a68');for(const q of [-1,1])m.box(x+q*.7,h+.11,z-.3,.3,.07,.07,'#a87b52');}
  else if(kind==='decor'){for(const [dz,top] of [[-2.6,'icing'],[2.6,'sprinkles']]){m.cyl(x+.2,h+.16,z+dz,.55,.45,.32,'#f4f1ea',14);if(top==='icing')m.cyl(x+.2,h+.3,z+dz,.47,.47,.04,'#fbfbf7',14);else for(let j=0;j<12;j++){const a=j*2.399,r=.12+(j%4)*.08;m.box(x+.2+Math.cos(a)*r,h+.32,z+dz+Math.sin(a)*r,.07,.04,.03,SPRINKLES[j%4],a);}}for(const [dz,c] of [[-.8,'#ff9fb2'],[0,'#fff4c9'],[.8,'#a6e3d0']])m.cyl(x-.45,h+.28,z+dz,.13,.1,.55,c,9);}
  else if(kind==='workbench'){m.box(x-.95,h+.06,z,.6,.12,.5,'#5a6170');m.box(x-.95,h+.2,z,.5,.18,.18,'#7d8590');m.box(x+.2,h+.05,z-.2,.5,.06,.08,'#7a5a43',.3);m.box(x+.42,h+.06,z-.15,.16,.1,.1,'#5a6170',.3);m.box(x+.9,h+.04,z+.25,.5,.03,.04,'#d84c52',1.2);for(let j=0;j<4;j++)m.sphere(x+.6+j*.12,h+.05,z+.3,.04,.03,.04,'#c9b26a',5,3);m.box(x,h+.6,z,.08,1.2,.08,'#5a6170');m.cyl(x,h+1.25,z,.35,.12,.25,'#e8e0cf',10);}
  else if(kind==='counter'){for(let j=0;j<5;j++)m.cyl(x-1.35+j*.66,h+.13,z,.25,.25,.1,'#c4884e',9);}
  else gift(m,x,h+.13,z,.52,'#b74755');
 }
 // Giant fir: fewer preinstalled ornaments, so collecting them visibly changes the tree.
 christmasTree(m);podiumCarpet(m);
 for(let i=0;i<12;i++){let a=i*TAU/12,r=2.9;gift(m,Math.cos(a)*r,.02,Math.sin(a)*r,.65,['#bc4e56','#52977d','#528bc4'][i%3],a);}
 // rc.14: the star on the tip is drawn by plaza.js, so the tree contest can leave it empty.
 for(let [key,[x,z,r]] of Object.entries(STATIONS)){if(['tree','ice','snowman','chaos'].includes(key))continue;let c='#d5b888';if(key.startsWith('answer'))c=['#d96f68','#67a685','#6c9cd7']['ABC'.indexOf(key.at(-1))];if(key.startsWith('delivery_'))c={red:'#d75b65',green:'#56a582',blue:'#548ed6'}[key.split('_')[1]];m.disk(x,.14,z,r*.84,r*.84,c,24);m.disk(x,.15,z,r*.47,r*.47,'#e8e4d6',20);if(key==='snowpile')for(let i=0;i<5;i++)m.sphere(x+Math.sin(i*2)*1.3,.35,z+Math.cos(i*2)*1.3,.65,.45,.65,'#f9fcff',7,4);}
 for(const [x,z,s] of WORLD.trees)pine(m,x,z,s,'#2c745e');for(const [x,z] of WORLD.lamps)lamp(m,x,z);
 for(const [x1,z1,x2,z2] of [[-15,-8,15,-8],[-15,8,15,8],[-15,-8,-15,8],[15,-8,15,8]]){let prev=null;for(let i=0;i<=18;i++){let f=i/18,x=x1+(x2-x1)*f,z=z1+(z2-z1)*f,y=5.8-.8*Math.sin(f*Math.PI);if(prev){let [px,py,pz]=prev;m.quad([px,py,pz],[x,y,z],[x,y+.045,z],[px,py+.045,pz],'#6b8c80');}prev=[x,y,z];m.sphere(x,y-.13,z,.12,.15,.12,['#fff0ab','#f47d8b','#73d8bf','#8abcf5'][i%4],6,3);}}
 let rand=(()=>{let n=74291;return()=>{n=(n*1664525+1013904223)>>>0;return n/4294967296}})();
 for(let i=0;i<56;i++){let x,z;if(i<20){x=-72-rand()*12;z=-56+rand()*112}else if(i<40){x=72+rand()*12;z=-56+rand()*112}else{x=-68+rand()*136;z=-56-rand()*10}pine(m,x,z,.7+rand()*.9,i%2?'#2d705d':'#3e806e',false);}
 // rc.18: the snow cap is a little wider than the rock cone; with the same slope they flickered in stripes.
 for(let i=0;i<19;i++){let x=-108+i*12,z=-85-rand()*25,h=14+rand()*23,r=12+rand()*10;m.cyl(x,h*.5-1,z,r,0,h,'#8aacc5',6);m.cyl(x,h*.77-1,z,r*.49,0,h*.46,'#e4f0f8',6);}
 // rc.11: the forest ring and the mountains continue around the Nordwiese.
 for(let i=0;i<44;i++){let x,z;if(i<14){x=-72-rand()*12;z=56+rand()*66}else if(i<28){x=72+rand()*12;z=56+rand()*66}else{x=-68+rand()*136;z=BOUNDS_N+3+rand()*10}pine(m,x,z,.7+rand()*.9,i%2?'#2d705d':'#3e806e',false);}
 for(let i=0;i<19;i++){let x=-108+i*12,z=BOUNDS_N+32+rand()*25,h=14+rand()*23,r=12+rand()*10;m.cyl(x,h*.5-1,z,r,0,h,'#8aacc5',6);m.cyl(x,h*.77-1,z,r*.49,0,h*.46,'#e4f0f8',6);}
 for(let z=-53;z<=BOUNDS_N;z+=4)for(let x of [-68.7,68.7]){m.box(x,.65,z,.24,1.3,.28,'#a47c60');if(z+4<=BOUNDS_N+.1)m.box(x,.7,z+2,.15,.25,4.1,'#a47c60');}
 for(let x=-68;x<=68;x+=4)for(let z of [-53.7,BOUNDS_N+.7]){m.box(x,.65,z,.28,1.3,.24,'#a47c60');if(x<68)m.box(x+2,.7,z,4.1,.25,.15,'#a47c60');}
 nordwiese(m);rodelWorld(m);gaudiWorld(m);
 return m;
}
export function elf(m,p,t,low=false){let {x,y,z,a,color,item,moving}=p;let sin=Math.sin(a),cos=Math.cos(a),at=(dx,dz)=>[x+dx*cos+dz*sin,z-dx*sin+dz*cos],body=color,skin='#f5c6a1';let v=(dx,dy,dz,w,h,d,col)=>{let [xx,zz]=at(dx,dz);m.box(xx,y+dy,zz,w,h,d,col,a)};let b=(dx,dy,dz,rx,ry,rz,col,n=8,segments=5)=>{let [xx,zz]=at(dx,dz);m.sphere(xx,y+dy,zz,rx,ry,rz,col,low?5:n,low?3:segments)};let walk=moving?Math.sin(t*12+(x+z))*.16:0;m.disk(x,.018,z,.56,.47,'#9cb6c9',10);v(-.22,.19,.09+walk,.31,.38,.55,'#493f4a');v(.22,.19,.09-walk,.31,.38,.55,'#493f4a');v(-.21,.47,0,.28,.37,.31,'#695665');v(.21,.47,0,.28,.37,.31,'#695665');b(0,.88,0,.51,.57,.35,body,8,4);v(0,.72,0,.84,.13,.61,'#443e4a');v(0,.72,.34,.19,.17,.055,'#f5cb6a');v(0,1.2,0,.68,.17,.53,'#f7f3e7');b(0,1.49,.03,.43,.42,.39,skin,8,5);b(-.43,1.47,.02,.15,.16,.12,skin,6,3);b(.43,1.47,.02,.15,.16,.12,skin,6,3);m.cyl(x,y+1.82,z,.47,.47,.14,'#f6f2e7',8);m.cyl(x,y+2.12,z,.43,.035,.61,body,8,a);b(0,2.45,0,.14,.14,.14,'#fff8e9',6,4);if(!low){for(let q of [-1,1])b(q*.16,1.53,.37,.045,.064,.04,'#27354a',5,3);b(0,1.44,.42,.085,.075,.09,'#e9aa86',5,3);}b(-.53,.91,.03-walk,.19,.24,.18,body,6,4);b(.53,.91,.03+walk,.19,.24,.18,body,6,4);b(-.55,.76,.06-walk,.16,.14,.16,'#f0e9df',6,3);b(.55,.76,.06+walk,.16,.14,.16,'#f0e9df',6,3);if(item){let [xx,zz]=at(.65,.39);const w=parseItem(item);if(w?.kind==='gift')wrappedGift(m,xx,y+.8,zz,w.paper,.52);else if(w?.kind==='toy')toy(m,xx,y+.8,zz,w.toy,w.broken);else if(w?.kind==='cookie'||w?.kind==='dough'&&w.shape)cookieTray(m,xx,y+.86,zz,w.dough,w.shape,w.quality||'',w.topping||'');else if(w?.kind==='dough')doughBall(m,xx,y+.8,zz,w.dough);else if(item==='gift'||item==='toy')gift(m,xx,y+.8,zz,.52,'#cb5157',a);else b(.65,1.05,.39,.25,.25,.25,item==='ornament'?'#e69b45':item==='cookie'?'#b77a43':item==='dough'?'#e4c08a':'#fbfdff',7,4);}}
export function star(m,x,z,t){let y=.55+Math.sin(t*3+x)*.13,c='#ffdf74';m.cyl(x,y,z,.30,0,.45,c,5,t);m.cyl(x,y-.22,z,0,.30,.45,c,5,t);}
// Fallback for devices where WebGL is disabled. Still projects the same 3D scene,
// with reduced resolution and painter-sorted visible triangles.
export class SoftwareRenderer{
 constructor(canvas){this.canvas=canvas;this.g=canvas.getContext('2d',{alpha:false});if(!this.g)throw Error('Keine Grafikschnittstelle verfügbar.');this.software=true;this.last=0;}
 upload(mesh){this.static=new Float32Array(mesh.a);}
 draw(mesh,eye,at){let cv=this.canvas,w=Math.min(this.qualityName==='low'?640:900,cv.clientWidth),h=Math.round(w*cv.clientHeight/Math.max(1,cv.clientWidth));if(w<1||h<1)return;if(cv.width!==w||cv.height!==h){cv.width=w;cv.height=h;}this.matrix=mul(perspective(PI/3,w/h,.12,160),look(eye,at));let t=performance.now();if(t-this.last<105)return;this.last=t;let g=this.g,M=this.matrix,tri=[],ground=[];
 const add=(a,staticMesh)=>{for(let i=0;i<a.length;i+=27){let x=a[i],y=a[i+1],z=a[i+2];let nx=a[i+3],ny=a[i+4],nz=a[i+5];if(nx*(eye[0]-x)+ny*(eye[1]-y)+nz*(eye[2]-z)<-.01)continue;let pts=[],d=0,skip=false;for(let j=0;j<3;j++){let k=i+j*9;let px=a[k],py=a[k+1],pz=a[k+2];let v=M[3]*px+M[7]*py+M[11]*pz+M[15];if(v<.12){skip=true;break;}d+=v;pts.push((M[0]*px+M[4]*py+M[8]*pz+M[12])/v*w*.5+w*.5,-(M[1]*px+M[5]*py+M[9]*pz+M[13])/v*h*.5+h*.5);}if(skip)continue;if(Math.max(pts[0],pts[2],pts[4])<0||Math.min(pts[0],pts[2],pts[4])>w||Math.max(pts[1],pts[3],pts[5])<0||Math.min(pts[1],pts[3],pts[5])>h)continue;let area=Math.abs((pts[2]-pts[0])*(pts[5]-pts[1])-(pts[4]-pts[0])*(pts[3]-pts[1]));if(area<.35)continue;let lit=.65+.35*Math.max(0,-nx*.44+ny*.79+nz*.40),fog=Math.max(0,Math.min(.83,(d/3-42)/63));let col=[0,1,2].map((c)=>Math.round(255*(a[i+6+c]*lit*(1-fog)+[.57,.72,.83][c]*fog)));let rec=[d,pts,'rgb('+col.join(',')+')'];if(a[i+1]<.08&&a[i+10]<.08&&a[i+19]<.08){rec[0]=(a[i+1]+a[i+10]+a[i+19])/3;ground.push(rec)}else tri.push(rec);}};
 add(this.static,true);add(mesh.a,false);tri.sort((a,b)=>b[0]-a[0]);g.fillStyle='#78abc8';g.fillRect(0,0,w,h);g.fillStyle='#e3eff7';g.fillRect(0,h*.36,w,h*.64);ground.sort((a,b)=>a[0]-b[0]);for(let [,p,c] of [...ground,...tri]){g.fillStyle=c;g.strokeStyle=c;g.lineWidth=.55;g.beginPath();g.moveTo(p[0],p[1]);g.lineTo(p[2],p[3]);g.lineTo(p[4],p[5]);g.closePath();g.fill();g.stroke();}}
}

// Festive fantasy toy props, no realistic weapon geometry.
export function toyMesh(m,x,y,z,kind,a=0){
 const c=Math.cos(a),s=Math.sin(a),at=(dx,dz)=>[x+dx*c+dz*s,z-dx*s+dz*c];
 const b=(dx,dy,dz,w,h,d,col)=>{const [xx,zz]=at(dx,dz);m.box(xx,y+dy,zz,w,h,d,col,a);};
 const ball=(dx,dy,dz,r,col)=>{const [xx,zz]=at(dx,dz);m.sphere(xx,y+dy,zz,r,r,r,col,8,4);};
 if(kind==='snowstorm'){b(0,0,0,.42,.42,.75,'#38a3ca');b(0,-.17,-.18,.24,.25,.22,'#245d90');for(let i=0;i<5;i++){const t=i*6.283/5;b(Math.cos(t)*.18,Math.sin(t)*.18,.48,.10,.10,.70,'#e4f6ff');}b(0,0,.55,.46,.46,.14,'#5d85b0');ball(0,.31,-.13,.19,'#fffaff');}
 else if(kind==='giftlauncher'){b(0,0,0,.54,.50,1.05,'#ca4f5c');b(0,0,.08,.60,.56,.14,'#f5d166');b(0,0,.50,.61,.60,.18,'#f5d166');b(0,-.28,-.20,.20,.25,.23,'#378961');ball(-.19,.25,-.27,.13,'#fff4cb');}
 else {b(0,0,0,.65,.36,.63,'#39ad87');for(const dx of [-.22,0,.22])b(dx,.03,.4,.14,.15,.61,'#f8f2cb');b(0,-.21,-.19,.22,.21,.23,'#d0784b');}
}

// Playful, non-solid springboard with a high-contrast target.
export function bouncePad(m,x,z){m.cyl(x,.13,z,1.35,1.22,.25,'#b63c56',20);m.cyl(x,.29,z,1.17,1.17,.09,'#f5cb6a',20);m.disk(x,.345,z,.89,.89,'#45b9c9',20);m.disk(x,.35,z,.51,.51,'#f8f2d4',16);for(let i=0;i<4;i++){const a=i*Math.PI/2;m.box(x+Math.sin(a)*.95,.36,z+Math.cos(a)*.95,.23,.05,.29,'#fff0c8',a);}}
