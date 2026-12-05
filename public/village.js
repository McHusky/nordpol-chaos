// rc.17: the village houses get half-timbering on a stone plinth, shingled roofs under snow
// with icicles, shutters, window boxes, door wreaths, garlands and hanging signs. Everything is
// static geometry in the village mesh of both renderers; collision stays the plain wall
// footprint from world-layout.json. Lit panes keep the window colour '#f9d783', so the Babylon
// renderer still makes them glow (atmosphere.js GLOW_COLORS).
const hex=c=>{const n=parseInt(c.slice(1),16);return [(n>>16)&255,(n>>8)&255,n&255];};
export const mix=(a,b,k)=>{const x=hex(a),y=hex(b);return '#'+x.map((v,i)=>Math.round(v+(y[i]-v)*k).toString(16).padStart(2,'0')).join('');};
const add=(a,b,k=1)=>[a[0]+b[0]*k,a[1]+b[1]*k,a[2]+b[2]*k];
const cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];
const unit=a=>{const l=Math.hypot(a[0],a[1],a[2])||1;return [a[0]/l,a[1]/l,a[2]/l];};
// Deterministic 0..1 noise, so every house looks the same on every client.
export const hash=(a,b=0)=>{const s=Math.sin(a*127.1+b*311.7)*43758.5453;return s-Math.floor(s);};
const WOOD='#4f3426',PANE='#f9d783',PANE_HI='#e2ad66',PANE_LO='#cf8f48',FLAME='#ffd56d',STAR='#fff0a2',BAR='#835443',SNOW='#eef6fb',ICE='#dff3ff',FIR='#2f6b45',FIR2='#3d7d52',BERRY='#c8323f',RIBBON='#c22f3a',GOLD='#ffd46a',IRON='#2d2f36';
// A beam from a to b lying on a surface with outward normal n: front face and both sides.
export function beam(m,a,b,width,depth,n,col){
 const p=unit(cross(n,unit([b[0]-a[0],b[1]-a[1],b[2]-a[2]]))),h=width/2,f=v=>add(v,n,depth);
 const a0=add(a,p,-h),a1=add(a,p,h),b0=add(b,p,-h),b1=add(b,p,h);
 m.quad(f(a0),f(b0),f(b1),f(a1),col,n);m.quad(a1,f(a1),f(b1),b1,col,p);m.quad(a0,b0,f(b0),f(a0),col,[-p[0],-p[1],-p[2]]);
}
// Half-timbering on one wall: o is the start corner on the ground, s runs along the wall, n
// points out. Openings [u0,u1,y0,y1] get posts beside them; rails stop at openings they cross;
// open bays get St Andrew's crosses above and single braces below the window rail.
export function timber(m,o,s,n,len,top,openings,col=WOOD){
 const T=.17,D=.07,at=(u,y)=>add(add(o,s,u),[0,y,0]),B=(u0,y0,u1,y1)=>beam(m,add(at(u0,y0),n,.005),add(at(u1,y1),n,.005),T,D,n,col);
 const sill=.68,low=1.45,high=3.62,tall=top>4.05;
 const posts=[T/2,len-T/2,...openings.flatMap(([u0,u1])=>[u0-T/2,u1+T/2])].sort((a,b)=>a-b).filter((v,i,arr)=>i===0||v-arr[i-1]>.3);
 for(const u of posts)B(u,sill,u,top);
 const rail=y=>{let parts=[[0,len]];for(const [u0,u1,y0,y1] of openings)if(y>y0-.05&&y<y1+.05)parts=parts.flatMap(([a,b])=>[[a,Math.min(b,u0)],[Math.max(a,u1),b]].filter(([p,q])=>q-p>.05));for(const [a,b] of parts)B(a,y,b,y);};
 rail(sill);rail(top-.09);rail(low);if(tall)rail(high);
 for(let i=0;i<posts.length-1;i++){const u0=posts[i]+T/2,u1=posts[i+1]-T/2;if(u1-u0<.8||openings.some(([a,b])=>a<u1&&b>u0))continue;
  if(tall){B(u0,low,u1,high);B(u1,low,u0,high);}else B(u0,low,u1,top-.09);
  if(i%2)B(u0,sill,u1,low);else B(u1,sill,u0,low);}
}
// Shingled gable roof: slopes towards ±x from the eaves (x ± (w+1)/2, y=h) to the ridge
// (y=h+H), overhang .5 m all round. Shingle rows only below the snow line; above it a snow
// layer with a wavy lower edge, a snow roll on the ridge, icicles along both eaves.
export function shingleRoof(m,x,h,z,w,d,H,col,seed=0,{row=.46,tab=.6,gap=.45}={}){
 const half=(w+1)/2,zl=d+1,z0=z-zl/2,len=Math.hypot(half,H),dr=row/len,tw=tab,snowLine=.5;
 for(const k of [-1,1]){
  const n=unit([k*H,half,0]),down=unit([k*half,-H,0]),P=(r,zz,lift=0)=>[x+k*half*(1-r)+n[0]*lift,h+H*r+n[1]*lift,zz];
  m.quad(P(0,z0),P(0,z0+zl),P(1,z0+zl),P(1,z0),mix(col,'#000000',.35),n);
  const rows=Math.ceil((snowLine+.08)/dr);
  for(let i=0;i<rows;i++){const r0=i*dr,r1=Math.min(1,r0+dr*1.3);
   m.quad(P(r0,z0),P(r0,z0+zl),P(r0,z0+zl,.075),P(r0,z0,.075),mix(col,'#000000',.45),down);
   for(let zz=z0-(i%2)*tw/2;zz<z0+zl;zz+=tw){const a=Math.max(z0,zz),b=Math.min(z0+zl,zz+tw-.035);if(b-a<.05)continue;
    m.quad(P(r0,a,.075),P(r0,b,.075),P(r1,b,.02),P(r1,a,.02),mix(col,hash(i+seed,zz)>.5?'#000000':'#ffffff',.05+.12*hash(zz,i+seed)),n);}}
  const edge=zz=>snowLine+.045*Math.sin(zz*1.7+k*2+seed)+.03*Math.sin(zz*4.3+seed*3);
  for(let zz=z0;zz<z0+zl-1e-6;zz+=.5){const zb=Math.min(z0+zl,zz+.5),ea=edge(zz),eb=edge(zb);
   m.quad(P(ea,zz,.16),P(eb,zb,.16),P(1,zb,.2),P(1,zz,.2),SNOW,n);m.quad(P(ea,zz),P(eb,zb),P(eb,zb,.16),P(ea,zz,.16),'#d9e7f0',down);}
  for(const zz of [z0,z0+zl]){const e=edge(zz);m.quad(P(e,zz),P(1,zz),P(1,zz,.2),P(e,zz,.16),'#e2edf4',[0,0,zz>z?1:-1]);
   beam(m,add(P(0,zz),[0,0,zz>z?.01:-.01]),add(P(1,zz),[0,0,zz>z?.01:-.01]),.24,.1,[0,0,zz>z?1:-1],WOOD);}
  for(let zz=z0+.25;zz<z0+zl-.1;zz+=gap){if(hash(zz*3,k+seed)<.22)continue;const L=.18+.55*hash(zz,k+seed);m.cyl(x+k*half,h-L/2-.01,zz,0,.05,L,ICE,4,0,0);}
 }
 // Snow roll on the ridge: a few long, overlapping drifts.
 const drifts=Math.max(2,Math.round(zl/3));for(let i=0;i<drifts;i++)m.smoothSphere(x,h+H+.12,z0+zl*(i+.5)/drifts,.34,.2,zl/drifts*.62,'#f3f8fc',8,2);
}
// Plaster gable with a king post, a collar and two braces, in the wall plane at zf.
export function gable(m,x,h,zf,w,H,plaster,side){
 const n=[0,0,side];m.tri([x-w/2,h,zf],[x+w/2,h,zf],[x,h+H-.02,zf],plaster,n);
 const c=h+H*.42,cw=w/2*(1-.42)-.1,B=(a,b)=>beam(m,[a[0],a[1],zf],[b[0],b[1],zf],.16,.06,n,WOOD);
 B([x,h],[x,h+H*.86]);B([x-cw,c],[x+cw,c]);B([x-w*.29,h],[x,c]);B([x+w*.29,h],[x,c]);
}
export function chimney(m,x,y,z,w,height,d){
 m.box(x,y+height/2,z,w,height,d,'#9b6155');for(let yy=y+.3;yy<y+height-.2;yy+=.45)m.box(x,yy,z,w+.02,.04,d+.02,'#7f4c43');
 m.box(x,y+height+.06,z,w+.3,.24,d+.3,'#6f4a40');m.smoothSphere(x,y+height+.24,z,(w+.3)/2,.16,(d+.3)/2,SNOW,6,2);
}
// A door wreath in the x-y plane (front facing +z or -z): fir ring, berries and a red bow.
export function wreath(m,x,y,z,r=.33,side=1){
 const f=z+side*.02;for(let i=0;i<14;i++){const a=i*Math.PI*2/14;m.smoothSphere(x+Math.cos(a)*r,y+Math.sin(a)*r,f,r*.34,r*.34,r*.22,i%2?FIR:FIR2,5,2);}
 for(let i=0;i<5;i++){const a=.5+i*1.25;m.smoothSphere(x+Math.cos(a)*r*.95,y+Math.sin(a)*r*.95,f+side*r*.2,.045,.045,.045,BERRY,4,2);}
 for(const q of [-1,1]){m.smoothSphere(x+q*r*.32,y-r+.02,f+side*r*.22,r*.26,r*.17,r*.08,RIBBON,5,2);m.box(x+q*r*.15,y-r-.16,f+side*r*.22,.05,.26,.02,RIBBON);}
 m.smoothSphere(x,y-r+.02,f+side*r*.25,r*.11,r*.11,r*.09,RIBBON,4,2);
}
// Flat icons for the hanging signs, drawn on a board face at depth zf (facing side).
export function icon(m,kind,x,y,zf,side){
 const z=zf+side*.012,dot=(dx,dy,r,c)=>m.smoothSphere(x+dx,y+dy,z+side*.006,r,r,.012,c,8,2),slab=(dx,dy,w,h,c)=>m.box(x+dx,y+dy,z,w,h,.02,c);
 if(kind==='cookie'){dot(0,0,.2,'#b77a43');for(const [dx,dy] of [[-.07,.06],[.08,.05],[0,-.08],[.1,-.07],[-.1,-.06]])dot(dx,dy,.03,'#fff8e8');}
 else if(kind==='gift'){slab(0,-.03,.34,.28,'#c8323f');slab(0,-.03,.06,.29,GOLD);slab(0,-.03,.35,.05,GOLD);for(const q of [-1,1])dot(q*.06,.14,.05,GOLD);}
 else if(kind==='mug'){slab(0,-.04,.22,.26,'#f5efe2');slab(0,.07,.22,.04,'#7a4a2c');for(const dy of [-.08,.02])slab(.14,dy,.06,.04,'#f5efe2');slab(.17,-.03,.04,.14,'#f5efe2');for(let i=0;i<3;i++)dot(-.05+i*.05,.16+i*.05,.025+.005*i,'#f5efe2');}
 else if(kind==='bell'){dot(0,.04,.12,GOLD);slab(0,-.08,.3,.1,GOLD);dot(0,-.15,.04,'#b88a2a');slab(0,.18,.04,.06,'#b88a2a');}
 else if(kind==='fir'){for(let i=0;i<3;i++)slab(0,-.12+i*.1,.34-i*.1,.1,FIR);slab(0,-.2,.06,.07,'#6a4a35');dot(0,.17,.03,GOLD);}
 else if(kind==='star'||kind==='gear'){const pts=kind==='star'?10:16,c=kind==='star'?GOLD:'#9aa3ad';for(let i=0;i<pts;i++){const a0=i*Math.PI*2/pts,a1=(i+1)*Math.PI*2/pts,r0=i%2?.08:.18,r1=i%2?.18:.08;
   m.tri([x,y,z],[x+Math.sin(a0)*r0,y+Math.cos(a0)*r0,z],[x+Math.sin(a1)*r1,y+Math.cos(a1)*r1,z],c,[0,0,side]);}if(kind==='gear')dot(0,0,.05,'#5f6873');}
 else if(kind==='teddy'){dot(0,-.06,.12,'#a8703f');dot(0,.1,.09,'#a8703f');for(const q of [-1,1])dot(q*.07,.17,.035,'#8c5a30');dot(0,.08,.03,'#3b2a20');}
 else if(kind==='heart'){for(const q of [-1,1])dot(q*.06,.04,.08,'#d0475a');for(let i=0;i<4;i++)slab(0,-.04-i*.04,.24-i*.06,.05,'#d0475a');}
}
// rc.18: Christmas market booth (Marktbude), open towards +z: counter, back wall, side walls with
// gables, a gable roof with its ridge along x and a scalloped valance under the front eave. The
// footprint w x d is the collision box of the stall prop. Snow, lights, planks and the sign on the
// ridge come from stallDecor (Babylon details only, the fallback renderers keep the plain booth).
export const STALL_ROOF=Object.freeze({eave:3.0,ridge:3.85,over:.5,side:.22,thick:.08});
const STALL_ROOFS=['#9c3b3f','#2f6b52','#a5672e'],STALL_ICONS={cocoa:'mug',gingerbread:'cookie',gift:'gift'};
// Height of the roof's top surface above a point dz from the ridge (|dz| up to d/2 + over).
export const stallRoofY=(d,dz)=>{const {eave,ridge,over}=STALL_ROOF,D=d/2+over;return eave+(D-Math.min(D,Math.abs(dz)))/D*(ridge-eave);};
const stallFrame=(x,z,w,d)=>{const {eave:E,ridge:R,over,side,thick:T}=STALL_ROOF,D=d/2+over;return {E,R,T,D,W:w/2+side,f:z+d/2,b:z-d/2,top:stallRoofY(d,d/2)-T,n:s=>unit([0,D,s*(R-E)])};};
export function marketStall(m,x,z,w,d,h,c){
 const {E,R,T,D,W,f,b,top,n}=stallFrame(x,z,w,d),dark=mix(c,'#2a1a12',.45),roofc=STALL_ROOFS[Math.round(Math.abs(x+z))%3];
 m.box(x,h/2,z,w-.2,h,d-.2,c);m.box(x,h+.05,z+.06,w-.16,.12,d-.06,'#dfba8a');
 m.box(x,top/2,b+.05,w-.2,top,.1,dark);
 for(const q of [-1,1]){const sx=x+q*(w/2-.05);m.box(sx,top/2,z,.1,top,d,c);
  for(const o of [-1,1]){const gx=sx+o*.05;m.tri([gx,top,b],[gx,top,f],[gx,R-T,z],c,[o*q>0?q:-q,0,0]);}}
 for(const q of [-1,1])m.box(x+q*(w/2-.18),(h+.11+2.96)/2,f-.08,.16,2.96-h-.11,.16,dark);
 m.box(x,(2.96+top)/2,f-.06,w-.2,top-2.96,.12,dark);
 for(const s of [-1,1]){const zz=z+s*D,N=n(s),A=[x-W,R,z],B=[x+W,R,z],C=[x+W,E,zz],Q=[x-W,E,zz],dn=p=>[p[0],p[1]-T,p[2]];
  m.quad(A,Q,C,B,roofc,N);m.quad(dn(A),dn(B),dn(C),dn(Q),'#6e4630',N.map(v=>-v));
  for(const q of [-1,1]){const sx=x+q*W;m.quad([sx,R,z],[sx,E,zz],[sx,E-T,zz],[sx,R-T,z],dark,[q,0,0]);}
  m.quad([x-W,E,zz],[x+W,E,zz],[x+W,E-T,zz],[x-W,E-T,zz],dark,[0,0,s]);}
 m.box(x,R+.03,z,2*W+.04,.1,.18,dark);
 const N=8,step=2*W/N,zv=z+D-.04;
 for(let i=0;i<N;i++){const x0=x-W+i*step;m.tri([x0,E-.07,zv],[x0+step,E-.07,zv],[x0+step/2,E-.36,zv],i%2?'#e7e8d5':'#b64f58',[0,0,1]);}
}
// Black glow occluders inside the booth's walls, counter and roof (see glowOccluders): lights
// behind a stall stop blooming through it. They sit within the wall thickness, so the normal
// render never shows them.
export function stallOccluders(m,x,z,w,d,h){
 const {E,R,T,D,W,f,b,top}=stallFrame(x,z,w,d),K='#000000';
 m.box(x,h/2,z,w-.3,h-.05,d-.3,K);m.box(x,top/2,b+.05,w-.24,top-.04,.04,K);m.box(x,(2.96+top)/2,f-.06,w-.24,top-2.98,.06,K);
 for(const q of [-1,1]){const sx=x+q*(w/2-.05);m.box(sx,top/2,z,.04,top-.04,d-.04,K);m.tri([sx,top-.02,b+.03],[sx,top-.02,f-.03],[sx,R-T-.03,z],K,[q,0,0]);}
 for(const s of [-1,1]){const zz=z+s*(D-.02),y=-T/2;m.quad([x-W+.02,R+y,z],[x-W+.02,E+y,zz],[x+W-.02,E+y,zz],[x+W-.02,R+y,z],K,[0,1,0]);}
}
export function stallDecor(wood,snow,lights,x,z,w,d,h,treat,palette){
 const {E,R,T,D,W,f,b,top,n}=stallFrame(x,z,w,d),dark=mix('#a36b4d','#2a1a12',.55);
 // Planks: slats on the counter front, grooves on the side walls and the back wall inside.
 for(let i=0;i<6;i++)wood.box(x-w/2+.35+i*(w-.7)/5,h/2,f-.1+.012,.07,h-.12,.025,dark);
 for(const q of [-1,1])for(let j=1;j<4;j++)wood.box(x+q*(w/2+.008),top/2,b+j*d/4,.02,top-.06,.04,dark);
 for(let j=1;j<5;j++)wood.box(x-w/2+.1+j*(w-.2)/5,(h+.12+top)/2,b+.1+.008,.04,top-h-.12,.02,dark);
 // Snow on both roof planes and the ridge, a bulb under every valance tip.
 for(const s of [-1,1]){const zz=z+s*(D+.02),y=.06;snow.quad([x-W-.03,R+y,z],[x-W-.03,E+y,zz],[x+W+.03,E+y,zz],[x+W+.03,R+y,z],SNOW,n(s));}
 snow.box(x,R+.11,z,2*W+.08,.07,.26,SNOW);
 const N=8,step=2*W/N,zv=z+D-.04;
 for(let i=0;i<N;i++)lights.sphere(x-W+(i+.5)*step,E-.43,zv,.07,.09,.07,palette[i%palette.length],6,4);
 // The sign on the ridge shows what the stall serves, on both faces.
 const sy=R+.42;wood.box(x,sy,z,.86,.56,.06,'#efe0c0');wood.box(x,sy,z,.94,.64,.04,'#6a4632');snow.box(x,sy+.33,z,.9,.06,.12,SNOW);
 for(const s of [-1,1])icon(wood,STALL_ICONS[treat]||'star',x,sy,z+s*.03,s);
}
// rc.18 Wegweiser (WORLD.signs: [x, z, [[label, dx, dz], ...]]): a post with arrow boards from the
// top down. Each board starts at the post and points along (dx, dz); its pointed end is the arrow
// head. The labels are a texture on both faces (Babylon only, see signLabelQuads).
export const SIGN_BOARD=Object.freeze({length:1.6,height:.3,thick:.05,tip:.24,top:2.92,gap:.36,post:3.2});
export function signBoards(signs){
 const {length:L,top,gap}=SIGN_BOARD,list=[];
 for(const [x,z,boards] of signs||[])boards.forEach(([label,dx,dz],i)=>{const l=Math.hypot(dx,dz)||1,ux=dx/l,uz=dz/l;
  list.push({label,post:[x,z],x:x+ux*(L/2+.06),y:top-i*gap,z:z+uz*(L/2+.06),ux,uz,rot:Math.atan2(-uz,ux)});});
 return list;
}
// Point on a board: u along the arrow, v up, w out of the face (normal (-uz, 0, ux)).
const boardPoint=(b,u,v,w)=>[b.x+b.ux*u-b.uz*w,b.y+v,b.z+b.uz*u+b.ux*w];
export function signpost(m,x,z,boards){
 const {length:L,height:H,thick:T,tip,post}=SIGN_BOARD,wood='#6b4a33',board='#ead7b0',edge='#7a4f33';
 m.box(x,.12,z,.34,.24,.34,'#4f3426');m.box(x,post/2,z,.14,post,.14,wood);m.cyl(x,post+.08,z,.15,.01,.16,'#4f3426',4,Math.PI/4);
 for(const b of boards){
  m.box(b.x-b.ux*tip/2,b.y,b.z-b.uz*tip/2,L-tip,H,T,board,b.rot);
  for(const v of [-1,1])m.box(b.x-b.ux*tip/2,b.y+v*(H/2-.02),b.z-b.uz*tip/2,L-tip+.01,.04,T+.012,edge,b.rot);
  const a=L/2-tip,P=(u,v,w)=>boardPoint(b,u,v,w);
  for(const s of [-1,1])m.tri(P(a,H/2,s*T/2),P(a,-H/2,s*T/2),P(L/2,0,s*T/2),board,[-b.uz*s,0,b.ux*s]);
  for(const v of [-1,1])m.quad(P(a,v*H/2,-T/2),P(L/2,0,-T/2),P(L/2,0,T/2),P(a,v*H/2,T/2),edge,unit([b.ux*H/2,v*tip,b.uz*H/2]));
  m.box(x+b.ux*.1,b.y,z+b.uz*.1,.06,.12,.06,'#2d2f36');
 }
}
// Textured label quads for every board face: {slot, corners:[4 points], n}. The text runs to the
// viewer's right on both faces (right-handed scene: on the +n face that is +u).
export function signLabelQuads(boards){
 const {length:L,height:H,thick:T,tip}=SIGN_BOARD,out=[];
 boards.forEach((b,slot)=>{for(const s of [-1,1]){const w=s*(T/2+.004),u0=-L/2+.03,u1=L/2-tip-.01,v=H/2-.03,P=(u,vv)=>boardPoint(b,u,vv,w);
  const [l,r]=s>0?[u0,u1]:[u1,u0];out.push({slot,corners:[P(l,-v),P(r,-v),P(r,v),P(l,v)],n:[-b.uz*s,0,b.ux*s]});}});
 return out;
}
// Hanging sign on a wrought-iron arm that sticks out sideways from a side wall (x0, pointing
// dir ±1 along x), the board faces the street (±z) and carries an icon on both faces.
export function hangingSign(m,x0,dir,y,z,kind){
 const bx=x0+dir*.68;m.box(x0+dir*.55,y,z,1.1,.06,.06,IRON);beam(m,[x0,y-.55,z],[x0+dir*.75,y,z],.05,.05,[0,0,1],IRON);
 for(const q of [-1,1])m.box(bx+q*.3,y-.12,z,.02,.2,.02,IRON);
 m.box(bx,y-.55,z,.86,.66,.06,'#efe0c0');m.box(bx,y-.55,z,.94,.74,.04,'#6a4632');m.box(bx,y-.19,z,.9,.06,.12,SNOW);
 for(const s of [-1,1])icon(m,kind,bx,y-.56,z+s*.03,s);
}
const SIGNS={marketWest:'cookie',marketEast:'gift',lodgeWest:'mug',lodgeEast:'bell',forestHut:'fir',northHut:'star'};
// rc.18: windows with a frame and a snowy sill, four warm panes (lighter above), muntins and
// curtains tied back at the sides; some windows show a candle arch or a paper star. The panes
// are single quads in front of the wall (the glow occluder in atmosphere.js sits behind them).
// P(u, v, w): u along the wall, v up from the window centre, w out of the wall.
export function wallFrame(x,y,z,alongX,out){
 return alongX?{P:(u,v,w)=>[x+u*out,y+v,z+w*out],n:[0,0,out]}:{P:(u,v,w)=>[x+w*out,y+v,z-u*out],n:[out,0,0]};
}
// rc.18: curtains are lit from inside the room: their colour drifts towards the lamp light.
const CURTAINS=['#b8434a','#2f6f57','#c98a3a','#8a4a7a'],backlit=c=>mix(c,'#f2b56c',.38),valance=c=>mix(backlit(c),'#2a1408',.28);
// Lit window parts (unlit, full brightness at night in Babylon): warm amber panes, brighter in
// the upper half, and the backlit curtains with their valance.
export const PANE_COLORS=Object.freeze([PANE_HI,PANE_LO,...CURTAINS.map(backlit),...CURTAINS.map(valance)]);
export const WINDOW_DECO=['none','arch','star','candle'];
function pane(m,x,y,z,alongX,out,deco='none',fabric=CURTAINS[0],inside=false){
 const curtain=backlit(fabric);
 const {P,n}=wallFrame(x,y,z,alongX,out),W=.925,H=.95,q=(u0,v0,u1,v1,w,c)=>m.quad(P(u0,v0,w),P(u1,v0,w),P(u1,v1,w),P(u0,v1,w),c,n);
 const bar=(u0,v0,u1,v1,width,depth,c=BAR)=>beam(m,P(u0,v0,0),P(u1,v1,0),width,depth,n,c);
 q(-W,0,W,H,.06,PANE_HI);q(-W,-H,W,0,.06,PANE_LO);
 for(const s of [-1,1]){const e=s*W,tie=-.22;
  m.quad(P(e,H,.072),P(e-s*.44,H,.072),P(e-s*.15,tie,.072),P(e,tie,.072),curtain,n);
  m.quad(P(e,tie,.072),P(e-s*.15,tie,.072),P(e-s*.32,-H,.072),P(e,-H,.072),curtain,n);
  q(Math.min(e,e-s*.17),tie-.05,Math.max(e,e-s*.17),tie+.05,.078,GOLD);}
 q(-W,H-.15,W,H,.076,valance(fabric));
 if(deco==='arch'){// Schwibbogen: a dark wooden arch with five candles on the sill.
  const cy=-H+.05,r=.56,seg=8;for(let i=0;i<seg;i++){const a0=Math.PI*i/seg,a1=Math.PI*(i+1)/seg;bar(Math.cos(a0)*r,cy+Math.sin(a0)*r,Math.cos(a1)*r,cy+Math.sin(a1)*r,.07,.085,'#3a2418');}
  bar(-r-.05,cy,r+.05,cy,.08,.085,'#3a2418');
  for(let i=0;i<5;i++){const a=Math.PI*(i+1)/6,u=Math.cos(a)*r*.82,v=cy+Math.sin(a)*r*.82-.12;bar(u,v,u,v+.14,.035,.088,'#f4efe4');q(u-.025,v+.15,u+.025,v+.24,.09,FLAME);}}
 else if(deco==='star'){// A paper star on a string in the upper pane.
  const cv=.48,R=.2,r=.085;bar(0,cv+.18,0,H-.15,.012,.07,'#3a2418');
  for(let i=0;i<8;i++){const a0=i*Math.PI/4,a1=(i+.5)*Math.PI/4,a2=(i+1)*Math.PI/4;
   m.tri(P(0,cv,.085),P(Math.sin(a0)*R,cv+Math.cos(a0)*R,.085),P(Math.sin(a1)*r,cv+Math.cos(a1)*r,.085),STAR,n);
   m.tri(P(0,cv,.085),P(Math.sin(a1)*r,cv+Math.cos(a1)*r,.085),P(Math.sin(a2)*R,cv+Math.cos(a2)*R,.085),STAR,n);}}
 else if(deco==='candle'){bar(0,-H+.05,0,-H+.42,.08,.088,'#f4efe4');q(-.04,-H+.44,.04,-H+.58,.09,FLAME);}
 bar(0,-H,0,H,.07,.1);bar(-W,0,W,0,.07,.1);
 for(const s of [-1,1])bar(s*(W+.06),-H-.06,s*(W+.06),H+.06,.13,.12);
 bar(-W-.14,H+.07,W+.14,H+.07,.14,.13);bar(-W-.16,-H-.07,W+.16,-H-.07,.12,.2,'#6b4532');
 if(!inside){const snow=P(0,-H-.01,.12);m.smoothSphere(snow[0],snow[1],snow[2],alongX?W+.1:.1,.05,alongX?.1:W+.1,SNOW,6,2);}
}
// rc.18: the lit windows of an open building (bakery, factory) as [x, y, z, alongX, out, W, H]:
// three on each side of the doorway outside, five on the back wall and five per side wall inside.
export function openWindows([,x,z,w,d]){
 const list=[];
 for(const q of [-1,1])for(let j=0;j<3;j++)list.push([x+q*(5.2+j*2.55),3.5,z+d/2+.3,true,1,.85,.925]);
 for(let j=0;j<5;j++)list.push([x-9+j*4.5,3.65,z-d/2+.62,true,1,.915,.675]);
 for(const q of [-1,1])for(let j=0;j<5;j++)list.push([x+q*(w/2-.55),3.25,z-9+j*4.5,false,-q,1.05,.85]);
 return list;
}
// A plain lit window: two-tone pane, cross muntins, side posts and a lintel (the sill is the
// snow ledge or the wall panel below it).
export function shopWindow(m,x,y,z,alongX,out,W,H){
 const {P,n}=wallFrame(x,y,z,alongX,out),q=(u0,v0,u1,v1,c)=>m.quad(P(u0,v0,.06),P(u1,v0,.06),P(u1,v1,.06),P(u0,v1,.06),c,n);
 const bar=(u0,v0,u1,v1,width,depth,c=BAR)=>beam(m,P(u0,v0,0),P(u1,v1,0),width,depth,n,c);
 q(-W,0,W,H,PANE_HI);q(-W,-H,W,0,PANE_LO);
 bar(0,-H,0,H,.07,.1);bar(-W,0,W,0,.07,.1);
 for(const s of [-1,1])bar(s*(W+.05),-H-.05,s*(W+.05),H+.05,.11,.12);
 bar(-W-.1,H+.05,W+.1,H+.05,.11,.12);
}
function shutters(m,x,y,z,alongX,out,col){
 for(const q of [-1,1]){if(alongX){m.box(x+q*1.2,y,z+out*.08,.5,1.95,.08,col);m.box(x+q*1.2,y+.45,z+out*.13,.42,.06,.03,mix(col,'#000000',.3));m.box(x+q*1.2,y-.45,z+out*.13,.42,.06,.03,mix(col,'#000000',.3));}
  else{m.box(x+out*.08,y,z+q*1.2,.08,1.95,.5,col);m.box(x+out*.13,y+.45,z+q*1.2,.03,.06,.42,mix(col,'#000000',.3));m.box(x+out*.13,y-.45,z+q*1.2,.03,.06,.42,mix(col,'#000000',.3));}}
}
function windowBox(m,x,y,z,alongX,out){
 const o=out*.24;if(alongX){m.box(x,y,z+o,2,.26,.3,'#7a4f35');for(let i=0;i<5;i++)m.smoothSphere(x-.8+i*.4,y+.17,z+o,.2,.14,.15,i%2?FIR:FIR2,5,2);m.smoothSphere(x,y+.26,z+o,1,.06,.16,SNOW,6,2);}
 else{m.box(x+o,y,z,.3,.26,2,'#7a4f35');for(let i=0;i<5;i++)m.smoothSphere(x+o,y+.17,z-.8+i*.4,.15,.14,.2,i%2?FIR:FIR2,5,2);m.smoothSphere(x+o,y+.26,z,.16,.06,1,SNOW,6,2);}
}
// rc.18: the six lit windows of a closed house as [x, y, z, alongX, out]: two at the front (+z),
// two at the back and one in each gable wall. The renderer puts their light on wall and snow.
export function houseWindows(x,z,w,d){
 const f=z+d/2,b=z-d/2,s=w*.31;
 return [[x-s,2.5,f,true,1],[x+s,2.5,f,true,1],[x-s,2.5,b,true,-1],[x+s,2.5,b,true,-1],[x-w/2,2.5,z,false,-1],[x+w/2,2.5,z,false,1]];
}
// rc.18: walkable houses (flag 'room' in world-layout) have 0.4 m walls and a 2.4 m doorway in
// the middle of the front; the same segments are the collision walls (scripts/make_world.py).
export const ROOM_WALL=.4,ROOM_DOOR=2.4,ROOM_DOOR_HEIGHT=2.7;
export function roomWalls(x,z,w,d){
 const t=ROOM_WALL,side=(w-ROOM_DOOR)/2;
 return [[x,z-d/2+t/2,w,t],[x-w/2+t/2,z,t,d-2*t],[x+w/2-t/2,z,t,d-2*t],[x-w/2+side/2,z+d/2-t/2,side,t],[x+w/2-side/2,z+d/2-t/2,side,t]];
}
// A village house at (x, z), w along x, d along z, wall height h; door towards +z. A room
// (walkable) gets wall segments, a doorway and windows on both sides; its roof is drawn by
// houseRoof into a separate mesh, so the renderer can hide it while someone is inside.
export function house(m,x,z,w,d,h,c,roofc,key='',room=false){
 const plaster=mix(c,'#f6ecdc',.55),seed=x*.37+z*.11,H=h*.52,front=z+d/2,back=z-d/2,shut=hash(seed)>.5?'#3f6e55':'#9a3a3a';
 const curtain=CURTAINS[Math.floor(hash(seed,7)*4)],deco=i=>WINDOW_DECO[Math.floor(hash(seed,i)*4)];
 if(room){
  // Plinth and snow line only on the outside; plaster wall segments and a lintel over the doorway.
  for(const [sx,sz,sw,sd] of roomWalls(x,z,w,d)){
   const alongX=sw>sd,n=alongX?Math.sign(sz-z):Math.sign(sx-x),o=n*.07/2;
   if(alongX){m.box(sx,.3,sz+o,sw+.14,.6,sd+.07,'#8a929c');m.box(sx,.61,sz+o+n*.02,sw+.18,.05,sd+.11,'#e8f1f7');}
   else{m.box(sx+o,.3,sz,sw+.07,.6,d+.14,'#8a929c');m.box(sx+o+n*.02,.61,sz,sw+.11,.05,d+.18,'#e8f1f7');}
   m.box(sx,(h+.6)/2,sz,sw,h-.6,sd,plaster);m.box(sx,.3,sz,sw,.6,sd,plaster);}
  m.box(x,(ROOM_DOOR_HEIGHT+h)/2,front-ROOM_WALL/2,ROOM_DOOR,h-ROOM_DOOR_HEIGHT,ROOM_WALL,plaster);
  m.box(x,.015,front-.1,ROOM_DOOR,.03,.6,'#8a929c');
 }
 else{m.box(x,.3,z,w+.14,.6,d+.14,'#8a929c');m.box(x,.61,z,w+.18,.05,d+.18,'#e8f1f7');m.box(x,(h+.6)/2,z,w,h-.6,d,plaster);}
 const win=[-w*.31,w*.31],door=[w/2-1.2,w/2+1.2,0,2.7],wo=cx=>[w/2+cx-1.025,w/2+cx+1.025,1.55,3.45];
 timber(m,[x-w/2,0,front],[1,0,0],[0,0,1],w,h,[door,...win.map(wo)]);
 timber(m,[x+w/2,0,back],[-1,0,0],[0,0,-1],w,h,win.map(cx=>wo(-cx)));
 timber(m,[x+w/2,0,front],[0,0,-1],[1,0,0],d,h,[[d/2-1.025,d/2+1.025,1.55,3.45]]);
 timber(m,[x-w/2,0,back],[0,0,1],[-1,0,0],d,h,[[d/2-1.025,d/2+1.025,1.55,3.45]]);
 houseWindows(x,z,w,d).forEach(([wx,wy,wz,alongX,out],i)=>{pane(m,wx,wy,wz,alongX,out,deco([0,1,2,3,4,6][i]),curtain);
  if(!alongX||out>0)shutters(m,wx,wy,wz,alongX,out,shut);if(alongX&&out>0)windowBox(m,wx,1.22,wz,true,1);
  // Inside a room the same window shows on the inner face of the wall (no snow on that sill).
  if(room){const [ix,iz]=alongX?[wx,wz-out*ROOM_WALL]:[wx-out*ROOM_WALL,wz];pane(m,ix,wy,iz,alongX,-out,'none',curtain,true);}});
 // Planked door with handle and wreath (a room has an open doorway and the wreath beside it),
 // and a garland with a few bulbs above it.
 if(room)wreath(m,x+1.62,1.95,front+.06,.3);
 else{m.box(x,1.3,front+.04,2.2,2.6,.15,'#5e3a32');for(const dx of [-.55,0,.55])m.box(x+dx,1.3,front+.12,.04,2.5,.02,'#4a2c25');m.smoothSphere(x+.78,1.25,front+.15,.06,.06,.05,GOLD,6,3);
  wreath(m,x,1.95,front+.12);}
 for(let i=0;i<=10;i++){const f=i/10,gx=x-1.3+2.6*f,gy=2.95-.22*Math.sin(f*Math.PI);m.smoothSphere(gx,gy,front+.2,.16,.12,.12,i%2?FIR:FIR2,5,2);if(i%3===1)m.sphere(gx,gy-.14,front+.28,.06,.07,.06,['#fce096','#e76c58','#80d7bd'][(i/3|0)%3],4,2);}
 if(!room)houseRoof(m,x,z,w,d,h,c,roofc);
 for(let i=0;i<Math.floor(w);i++)m.sphere(x-w*.5+.6+i,h-.1,front+.22,.13,.13,.13,['#fce096','#e76c58','#80d7bd'][i%3],5,3);
 if(SIGNS[key])hangingSign(m,x+w/2,1,3.75,front-.7,SIGNS[key]);
}
// Gables, the round gable window, the shingle roof and the chimney of a village house.
export function houseRoof(m,x,z,w,d,h,c,roofc){
 const plaster=mix(c,'#f6ecdc',.55),seed=x*.37+z*.11,H=h*.52,front=z+d/2,back=z-d/2;
 gable(m,x,h,front+.01,w,H,plaster,1);gable(m,x,h,back-.01,w,H,plaster,-1);
 m.smoothSphere(x,h+H*.62,front+.03,.22,.22,.03,PANE,8,2);
 shingleRoof(m,x,h,z,w,d,H,roofc,seed);
 chimney(m,x+w*.28,h+.4,z-d*.22,1,3.4,1.2);
}
export const roofColor=key=>key.includes('East')?'#488174':'#a54e50';
// Roof, gables and chimney of an enterable building (its own mesh, hidden while inside).
export function openRoof(m,b){
 const [key,x,z,w,d,h,c]=b,plaster=mix(c,'#f6ecdc',.55),H=3.8;
 // The open facades are .6 m thick walls centred on the footprint edge: gables sit on their face.
 gable(m,x,h,z+d/2+.31,w,H,plaster,1);gable(m,x,h,z-d/2-.31,w,H,plaster,-1);
 shingleRoof(m,x,h,z,w,d,H,key==='factory'?'#46705f':'#a04f4e',x*.21,{row:.62,tab:.8,gap:.62});
 chimney(m,x+w*.29,h+.8,z-d*.2,1.3,3.8,1.3);
}
// Facade dressing of an enterable building: icons on the name board, wreaths beside the door.
export function openFacade(m,b){
 const [key,x,z,w,d]=b,front=z+d/2+.52;
 const icons=key==='bakery'?['cookie','heart','star']:['gift','teddy','gear'];
 icons.forEach((k,i)=>icon(m,k,x-1.9+i*1.9,5.25,front,1));
 for(const q of [-1,1])wreath(m,x+q*3.95,2,z+d/2+.36,.36);
}
