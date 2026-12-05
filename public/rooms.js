// rc.18: two walkable village houses. The Wichtelstube (lodgeWest) has a fireplace, two benches
// facing the fire, a low table with gingerbread and a small tree; the Café Zuckerstern (lodgeEast)
// has a counter with cakes and cocoa, two benches with tables and pendant lamps.
// Walls, doorway and furniture footprints come from world-layout (scripts/make_world.py). The
// furniture with a footprint is drawn into the world mesh (all renderers, it blocks movement);
// the loose decoration below is a separate mesh that only Babylon draws (roomDecor).
import {WORLD} from './world-layout.js';
import {mix,hash,ROOM_WALL} from './village.js';

export const ROOMS=Object.freeze(WORLD.buildings.filter(b=>b[7]==='room').map(b=>Object.freeze([...b])));
export const roomKind=key=>WORLD.rooms?.kinds?.[key]||'';
const STONE='#8d8f99',STONE2='#a3a6af',DARK='#26201f',WOOD='#6a4430',WOOD2='#8a5a3c',BRASS='#c9a24a',CREAM='#f3ead8';
const FLAME='#ffd56d',WARM='#ffe7a0';
// Fire positions [x, y, z] (Babylon animates flames there and adds a flickering light).
export const FIREPLACES=Object.freeze(WORLD.props.filter(p=>p[6]==='fireplace').map(([x,z,,d])=>Object.freeze([x,.32,z+d/2-.42])));

// --- Furniture with a footprint (drawn by engine.js world(), kinds from make_world.py) ---------
// Stone fireplace against the back wall, opening towards +z, mantel with stockings, a chimney
// breast up to the ceiling. Logs lie in the firebox; the flames are animated by the renderer.
function fireplace(m,x,z,w,d,h,c){
 const front=z+d/2,ow=1.3,oh=1.0,ceiling=5-.05;
 m.box(x,.08,z+.1,w+.3,.16,d+.2,STONE2);
 for(const q of [-1,1])m.box(x+q*(w+ow)/4,h/2,z,(w-ow)/2,h,d,c);
 m.box(x,(oh+h)/2,z,ow,h-oh,d,c);m.box(x,oh/2,z-d/2+.15,ow,oh,.3,DARK);
 for(const q of [-1,1])m.box(x+q*(ow/2-.06),oh/2,z+.1,.12,oh,d-.4,DARK);
 // Stones on the face: lighter blocks in a staggered pattern.
 for(let r=0;r<5;r++)for(let i=0;i<6;i++){const u=-w/2+.25+i*.48+(r%2)*.22,v=.25+r*.32;if(Math.abs(u)<ow/2+.1&&v<oh+.1||Math.abs(u)>w/2-.18)continue;
  m.box(x+u,v,front+.012,.36+hash(i,r)*.08,.22,.03,mix(c,STONE2,.3+hash(r,i)*.5));}
 // Logs and embers.
 for(const [dx,a] of [[-.25,.3],[.22,-.25],[0,1.57]])m.cyl(x+dx,.2,z+.08,.09,.09,.9,'#5a3a26',7,a);
 m.box(x,.12,z+.08,.95,.06,.5,'#a6402a');
 // Mantel, stockings and a garland.
 m.box(x,h+.06,z+.11,w+.24,.12,d+.22,WOOD);
 for(let i=0;i<3;i++){const sx=x-.8+i*.8,col=['#c0313b','#2f7a5c','#c0313b'][i];m.box(sx,h-.32,front+.16,.2,.45,.08,col);m.box(sx+.08,h-.5,front+.16,.28,.14,.08,col);m.box(sx,h-.1,front+.17,.24,.1,.09,CREAM);}
 for(let i=0;i<=12;i++){const f=i/12,gx=x-w/2+f*w,gy=h-.02-.12*Math.sin(f*Math.PI);m.smoothSphere(gx,gy,front+.12,.13,.1,.1,i%2?'#2f6b45':'#3d7d52',5,2);}
 // Chimney breast up to the ceiling with a wreath.
 m.box(x,(h+.12+ceiling)/2,z-.12,w*.72,ceiling-h-.12,d*.62,c);
 for(let k=0;k<12;k++){const a=k*Math.PI/6;m.smoothSphere(x+Math.cos(a)*.34,3.15+Math.sin(a)*.34,z-.12+d*.31+.06,.12,.12,.07,k%2?'#2f6b45':'#3d7d52',5,2);}
 m.box(x,2.82,z-.12+d*.31+.09,.16,.12,.04,'#c0313b');
}
// Bench that the sitters use facing -z (towards a fireplace): backrest on the +z side.
function benchSouth(m,x,z,w,d,h,c){
 m.box(x,.68,z,w,.16,d,c);m.box(x,1.02,z+d*.37,w,.54,.12,c);for(const q of [-1,1])m.box(x+q*w*.35,.34,z,.15,.68,d*.8,mix(c,'#000000',.25));
 for(let i=0;i<2;i++)m.box(x-.5+i,.79,z,.55,.06,.5,['#b8434a','#2f6f57'][i]);
}
// Low wooden table with a plate of gingerbread and two mugs.
function table(m,x,z,w,d,h,c){
 m.box(x,h-.04,z,w,.08,d,c);for(const sx of [-1,1])for(const sz of [-1,1])m.box(x+sx*(w/2-.1),(h-.08)/2,z+sz*(d/2-.1),.08,h-.08,.08,mix(c,'#000000',.25));
 m.cyl(x,h+.01,z,.3,.3,.03,CREAM,12);for(let i=0;i<5;i++){const a=i*1.256;m.cyl(x+Math.cos(a)*.15,h+.04,z+Math.sin(a)*.15,.08,.08,.03,'#a8683a',6);}
 for(const [dx,dz,col] of [[.35,.3,'#c0313b'],[-.32,-.33,'#2f6f57']]){m.cyl(x+dx,h+.08,z+dz,.07,.07,.16,col,8);m.cyl(x+dx,h+.155,z+dz,.055,.055,.01,'#6b3a22',8);}
}
// A small decorated tree in a pot (rooms only).
function roomTree(m,x,z,w,d,h){
 m.cyl(x,.22,z,.32,.26,.44,'#a4473b',8);m.cyl(x,.46,z,.28,.28,.04,'#5a3a26',8);
 for(let i=0;i<3;i++){const y=.7+i*.48,r=.52-i*.13;m.cyl(x,y+.25,z,r,.03,.8,i%2?'#2f6b45':'#2a6f53',8);}
 for(let i=0;i<9;i++){const a=i*2.4,y=.75+(i%3)*.45,r=.42-(i%3)*.12;m.sphere(x+Math.cos(a)*r,y,z+Math.sin(a)*r,.06,.06,.06,['#e14d64','#ffd45b','#49b8ee'][i%3],5,3);}
 m.cyl(x,h-.08,z,.1,0,.18,'#ffd45b',5);m.cyl(x,h+.06,z,0,.1,.12,'#ffd45b',5);
}
// Café counter: panelled front, wooden top, a cake display, a coffee machine and mugs.
function cafeCounter(m,x,z,w,d,h,c){
 const front=z+d/2;
 m.box(x,h/2,z,w,h,d,c);m.box(x,h+.04,z,w+.14,.08,d+.12,'#d9b48a');
 for(let i=0;i<5;i++)m.box(x-w/2+.46+i*(w-.92)/4,h*.5,front+.02,.62,h*.62,.04,mix(c,CREAM,.25));
 // Cake display: a pale glass box on a base with three cakes.
 const cx=x-1.2;m.box(cx,h+.12,z,1.3,.08,.7,'#e8e0cf');
 for(const [dx,col,top] of [[-.4,'#f1d3dc','#e14d64'],[0,'#6b3a22','#f3ead8'],[.4,'#f6e2a8','#e14d64']]){m.cyl(cx+dx,h+.24,z,.16,.16,.16,col,10);m.cyl(cx+dx,h+.33,z,.16,.16,.02,top==='#f3ead8'?top:'#fbfbf7',10);m.sphere(cx+dx,h+.37,z,.04,.04,.04,top,5,3);}
 // A thin brass frame instead of glass, so the cakes stay visible.
 for(const u of [-.64,.64])for(const v of [-.34,.34])m.box(cx+u,h+.4,z+v,.025,.5,.025,BRASS);
 for(const v of [-.34,.34])m.box(cx,h+.64,z+v,1.3,.025,.025,BRASS);for(const u of [-.64,.64])m.box(cx+u,h+.64,z,.025,.025,.7,BRASS);
 // Coffee machine and cocoa pot.
 m.box(x+1.1,h+.36,z-.1,.55,.6,.42,'#9aa3ad');m.box(x+1.1,h+.5,z+.12,.4,.1,.04,'#2b3442');m.cyl(x+1.1,h+.12,z+.14,.06,.06,.12,CREAM,8);
 m.cyl(x+.35,h+.16,z,.13,.11,.24,'#7a4a33',10);m.cyl(x+.35,h+.3,z,.07,.07,.05,BRASS,8);
 for(let i=0;i<4;i++)m.cyl(x-.25+i*.18,h+.07,z+.25,.05,.05,.1,['#c0313b','#f3ead8','#2f6f57','#f3ead8'][i],7);
}
// Café table with a red and white checked cloth, a candle and two cups.
function cafeTable(m,x,z,w,d,h,c){
 m.box(x,h-.03,z,w,.06,d,c);m.box(x,(h-.06)/2,z,.16,h-.06,.16,mix(c,'#000000',.3));m.box(x,.03,z,.6,.06,.5,mix(c,'#000000',.3));
 for(let i=0;i<4;i++)for(let j=0;j<2;j++)m.box(x-w/2+.2+i*.4,h+.005,z-d/2+.225+j*.45,.4,.012,.45,(i+j)%2?'#c0313b':'#f6f1e6');
 m.cyl(x,h+.07,z,.04,.04,.12,CREAM,6);for(const dx of [-.45,.45]){m.cyl(x+dx,h+.05,z,.06,.05,.09,CREAM,8);m.cyl(x+dx,h+.095,z,.05,.05,.01,'#6b3a22',8);}
}
export const ROOM_PROPS=Object.freeze({fireplace,benchSouth,table,roomtree:roomTree,cafecounter:cafeCounter,cafetable:cafeTable});

// --- Loose decoration (Babylon only): floors, panelling, beams, rugs, shelves, lamps ---------
// Returns {decor, lights}: lights are candle flames and bulbs (unlit, warm).
export function roomDecor(Mesh){
 const decor=new Mesh(),lights=new Mesh();
 for(const b of ROOMS){const [key,x,z,w,d,h,c]=b,kind=roomKind(key),t=ROOM_WALL,x0=x-w/2+t,x1=x+w/2-t,z0=z-d/2+t,z1=z+d/2-t;
  // Floor: planks in the Stube, checked tiles in the café (top faces only, just above the snow).
  if(kind==='cafe')for(let i=0;i*.8<x1-x0-1e-6;i++)for(let j=0;j*.8<z1-z0-1e-6;j++){const a=x0+i*.8,bz=z0+j*.8,e=Math.min(a+.8,x1),f=Math.min(bz+.8,z1);decor.quad([a,.03,bz],[a,.03,f],[e,.03,f],[e,.03,bz],(i+j)%2?'#7a3436':'#efe3cc',[0,1,0]);}
  else for(let i=0;i*.42<x1-x0-1e-6;i++){const a=x0+i*.42,e=Math.min(a+.4,x1);decor.quad([a,.03,z0],[a,.03,z1],[e,.03,z1],[e,.03,z0],mix('#8a5a3c','#a8774f',hash(i,3)),[0,1,0]);decor.quad([e,.029,z0],[e,.029,z1],[Math.min(a+.42,x1),.029,z1],[Math.min(a+.42,x1),.029,z0],'#4a2f20',[0,1,0]);}
  // Wainscot to 1.1 m and a rail on every inner wall (beside the doorway on the front wall).
  const panel=kind==='cafe'?'#5f8f7d':'#7a4f35',rail=kind==='cafe'?CREAM:'#a8774f';
  const runs=[[[x0,z0],[x1,z0],[0,0,1]],[[x0,z1],[x0,z0],[1,0,0]],[[x1,z0],[x1,z1],[-1,0,0]],[[x-1.2,z1],[x0,z1],[0,0,-1]],[[x1,z1],[x+1.2,z1],[0,0,-1]]];
  for(const [[ax,az],[bx,bz],n] of runs){const o=.012,p=(px,pz,y)=>[px+n[0]*o,y,pz+n[2]*o];decor.quad(p(ax,az,.03),p(bx,bz,.03),p(bx,bz,1.1),p(ax,az,1.1),panel,n);
   const len=Math.hypot(bx-ax,bz-az),ux=(bx-ax)/len,uz=(bz-az)/len;decor.box((ax+bx)/2+n[0]*.03,1.12,(az+bz)/2+n[2]*.03,Math.abs(ux)*len+Math.abs(n[0])*.06,.06,Math.abs(uz)*len+Math.abs(n[2])*.06,rail);
   for(let s=.6;s<len-.3;s+=1.2)decor.quad(p(ax+ux*s,az+uz*s,.25),p(ax+ux*(s+.8),az+uz*(s+.8),.25),p(ax+ux*(s+.8),az+uz*(s+.8),.95),p(ax+ux*s,az+uz*s,.95),mix(panel,'#ffffff',.12),[n[0],0,n[2]]);}
  // Ceiling beams.
  for(let k=0;k<3;k++)decor.box(x,h-.2,z0+(k+.5)*(z1-z0)/3,x1-x0,.24,.26,'#5a3a26');
  // Doorway frame and a doormat.
  for(const q of [-1,1])decor.box(x+q*1.26,1.38,z+d/2-t/2,.12,2.76,t,'#5e3a32');decor.box(x,2.74,z+d/2-t/2,2.64,.12,t,'#5e3a32');
  decor.box(x,.04,z1-.5,1.6,.02,.8,'#5e4530');
  // A garland with bulbs along the ceiling beams.
  for(let k=0;k<3;k++){const bz=z0+(k+.5)*(z1-z0)/3;for(let i=0;i<=16;i++){const f=i/16,gx=x0+.3+f*(x1-x0-.6),gy=h-.42-.18*Math.sin(f*Math.PI);decor.smoothSphere(gx,gy,bz,.1,.08,.1,i%2?'#2f6b45':'#3d7d52',5,2);if(i%2===0)lights.sphere(gx,gy-.12,bz,.05,.06,.05,['#ffe2a1','#f57b84','#7be5bc','#91c9ff'][(i/2+k)%4],5,3);}}
  if(kind==='stube'){
   // Rug in front of the fire, a shelf with toys on each side wall, pictures, candles in the windows.
   const [fx,,fz]=FIREPLACES.find(f=>Math.abs(f[0]-x)<w/2&&Math.abs(f[2]-z)<d/2)||[x,0,z0+1.4];
   decor.disk(fx,.04,fz+1.05,1.5,.55,'#9e3b3b',20);decor.disk(fx,.045,fz+1.05,1.25,.42,'#c8a24a',20);decor.disk(fx,.05,fz+1.05,1.08,.34,'#7a2c2f',20);
   for(const [sx,n] of [[x0,1],[x1,-1]]){const sz=z-2.6;decor.box(sx+n*.18,1.85,sz,.36,.05,1.6,WOOD2);decor.box(sx+n*.18,2.45,sz,.36,.05,1.6,WOOD2);
    for(let i=0;i<4;i++){const tz=sz-.6+i*.4;decor.box(sx+n*.2,1.98+(i%2)*.04,tz,.2,.22+(i%2)*.08,.22,['#c0313b','#49b8ee','#ffd45b','#2f7a5c'][i]);decor.smoothSphere(sx+n*.2,2.6,tz,.1,.12,.1,i%2?'#a8683a':'#e8dcc8',6,3);}}
   // Pictures on the side walls, between the window and the front corner.
   for(const [px,n,col] of [[x0,1,'#2f6f57'],[x1,-1,'#8a4a7a']]){const pz=z+2.6;decor.box(px+n*.03,2.6,pz,.04,.75,1.0,BRASS);decor.box(px+n*.06,2.6,pz,.02,.61,.86,col);decor.box(px+n*.075,2.5,pz,.01,.25,.5,CREAM);}
  } else {
   // Menu board above the counter, pendant lamps, plants in the corners.
   decor.box(x,2.9,z0+.04,2.4,1.1,.06,'#5a3a26');decor.box(x,2.9,z0+.08,2.2,.92,.02,'#2a2f2c');
   for(let i=0;i<4;i++)decor.box(x-.55+(i%2)*.4,3.18-i*.18,z0+.095,.7-(i%2)*.25,.04,.005,CREAM);decor.box(x+.6,2.75,z0+.095,.4,.4,.005,'#e14d64');
   for(let i=0;i<3;i++){const lx=x-2+i*2,lz=z0+1.6;decor.box(lx,(h-.1+3.05)/2,lz,.02,h-.1-3.05,.02,'#2b3442');decor.cyl(lx,3.0,lz,.06,.32,.22,'#2f6f57',10,0,1);lights.sphere(lx,2.88,lz,.09,.08,.09,WARM,6,3);}
   for(const [px,pz] of [[x0+.45,z1-.45]]){decor.cyl(px,.25,pz,.25,.2,.5,'#a4473b',8);for(let i=0;i<7;i++){const a=i*.9;decor.smoothSphere(px+Math.cos(a)*.18,.75+(i%3)*.15,pz+Math.sin(a)*.18,.18,.12,.18,'#3d7d52',5,3);}}
  }
  // A candle on every inner window sill.
  for(const [cx,cz] of [[x-w*.31,z0+.08],[x+w*.31,z0+.08],[x-w*.31,z1-.08],[x+w*.31,z1-.08],[x0+.08,z],[x1-.08,z]]){decor.cyl(cx,1.62,cz,.05,.05,.2,CREAM,6);lights.cyl(cx,1.77,cz,.025,0,.09,FLAME,5);}
 }
 return {decor,lights};
}
