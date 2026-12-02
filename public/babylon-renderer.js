import {Mesh as Geometry,elf,gift,star} from './engine.js';
const COLORS=['#d44e47','#3da66d','#4d91db','#ad76de','#f0af41','#ea78a7','#34bfc0','#e8e2d4'];
const ITEMS=['gift','toy','ornament','cookie','dough','snow'];
const LIMIT=512;
const QUALITY={low:{scale:1.75,snow:16},medium:{scale:1.2,snow:48},high:{scale:1,snow:90}};
// Babylon owns the persistent GPU buffers. Geometry is generated once per model,
// never once per player per frame. Thin instances batch actors by color and pose.
export class BabylonRenderer {
 constructor(canvas){
  const B=this.B=globalThis.BABYLON;if(!B?.Engine)throw Error('Babylon.js asset missing');
  this.canvas=canvas;this.engine=new B.Engine(canvas,true,{preserveDrawingBuffer:false,stencil:false,powerPreference:'high-performance'},false);
  this.scene=new B.Scene(this.engine);this.scene.useRightHandedSystem=true;
  this.scene.clearColor=new B.Color4(.48,.65,.79,1);this.scene.fogMode=B.Scene.FOGMODE_LINEAR;this.scene.fogColor=new B.Color3(.61,.74,.85);this.scene.fogStart=45;this.scene.fogEnd=115;
  this.scene.skipPointerMovePicking=true;this.scene.autoClear=true;
  this.camera=new B.FreeCamera('third-person',new B.Vector3(18,12,22),this.scene);this.camera.minZ=.12;this.camera.maxZ=160;this.camera.fov=Math.PI/3;this.scene.activeCamera=this.camera;
  const sky=new B.HemisphericLight('winter sky',new B.Vector3(-.4,.85,.35),this.scene);sky.intensity=.9;sky.groundColor=new B.Color3(.42,.52,.65);
  this.material=new B.StandardMaterial('vertex colors',this.scene);this.material.diffuseColor=new B.Color3(1,1,1);this.material.specularColor=B.Color3.Black();this.material.backFaceCulling=false;
  this.groups=new Map();this.mode='Babylon.js';this.setQuality('medium');
  // Five precomputed animation poses per outfit, including idle.
  for(const color of COLORS)for(let pose=0;pose<5;pose++){
   const g=new Geometry();elf(g,{x:0,y:0,z:0,a:0,color,item:'',moving:pose!==0},(pose-1)*Math.PI/24,false);this.batch('elf:'+color+':'+pose,g);
  }
  for(const item of ITEMS){const g=new Geometry();if(item==='gift'||item==='toy')gift(g,0,0,0,.52,'#cb5157');else g.sphere(0,.25,0,.25,.25,.25,({ornament:'#e69b45',cookie:'#b77a43',dough:'#e4c08a',snow:'#fbfdff'})[item],7,4);this.batch('item:'+item,g);}
  const snow=new Geometry();snow.sphere(0,0,0,.19,.19,.19,'#fffaff',7,4);this.batch('shot',snow);
  const present=new Geometry();gift(present,0,-.2,0,.42,'#d25556');this.batch('present',present);
  const gold=new Geometry();star(gold,0,0,0);this.batch('star',gold);
  const flake=new Geometry();flake.box(0,0,0,.055,.055,.055,'#f8fcff');this.batch('flake',flake);
 }
 mesh(name,geometry){
  const B=this.B,m=new B.Mesh(name,this.scene),a=geometry.a,n=a.length/9;
  const positions=new Float32Array(n*3),normals=new Float32Array(n*3),colors=new Float32Array(n*4),indices=n>65535?new Uint32Array(n):new Uint16Array(n);
  for(let i=0;i<n;i++){const j=i*9,k=i*3,l=i*4;positions[k]=a[j];positions[k+1]=a[j+1];positions[k+2]=a[j+2];normals[k]=a[j+3];normals[k+1]=a[j+4];normals[k+2]=a[j+5];colors[l]=a[j+6];colors[l+1]=a[j+7];colors[l+2]=a[j+8];colors[l+3]=1;indices[i]=i;}
  const vd=new B.VertexData();Object.assign(vd,{positions,normals,colors,indices});vd.applyToMesh(m,false);m.material=this.material;m.useVertexColors=true;m.isPickable=false;return m;
 }
 upload(geometry){const m=this.mesh('village',geometry);m.freezeWorldMatrix();}
 batch(name,g){const mesh=this.mesh(name,g),matrices=new Float32Array(LIMIT*16);mesh.alwaysSelectAsActiveMesh=true;mesh.thinInstanceSetBuffer('matrix',matrices,16,false);mesh.thinInstanceCount=0;mesh.isVisible=false;this.groups.set(name,{mesh,matrices,count:0});}
 add(key,x,y,z,a=0){const g=this.groups.get(key);if(!g||g.count>=LIMIT)return;const m=g.matrices,i=g.count++*16,c=Math.cos(a),s=Math.sin(a);m[i]=c;m[i+1]=0;m[i+2]=-s;m[i+3]=0;m[i+4]=0;m[i+5]=1;m[i+6]=0;m[i+7]=0;m[i+8]=s;m[i+9]=0;m[i+10]=c;m[i+11]=0;m[i+12]=x;m[i+13]=y;m[i+14]=z;m[i+15]=1;}
 actor(p,t){const pose=p.moving?1+Math.floor(((t*12+(p.x+p.z))%(2*Math.PI)+2*Math.PI)%(2*Math.PI)/(Math.PI/2)):0;this.add('elf:'+(COLORS.includes(p.color)?p.color:COLORS[0])+':'+pose,p.x,p.y,p.z,p.a);if(ITEMS.includes(p.item))this.add('item:'+p.item,p.x+.65*Math.cos(p.a)+.39*Math.sin(p.a),p.y+.8,p.z-.65*Math.sin(p.a)+.39*Math.cos(p.a),p.a);}
 setQuality(q){this.quality=QUALITY[q]||QUALITY.medium;this.engine.setHardwareScalingLevel(this.quality.scale/Math.min(1.5,globalThis.devicePixelRatio||1));this.engine.resize();this.scene.fogEnd=q==='low'?85:115;}
 drawScene(actors,shots,stars,eye,at,t,menu){
  for(const g of this.groups.values())g.count=0;
  for(const p of actors)if(Math.hypot(p.x-eye[0],p.z-eye[2])<85)this.actor(p,t);
  for(const s of shots)this.add(s[4]==='gift'?'present':'shot',s[1],s[3],s[2],t*6);
  for(const s of stars)this.add('star',s[1],Math.sin(t*3+s[1])*.13,s[2],t);
  if(menu)for(let i=0;i<8;i++){const a=i*Math.PI/4+t*.12;this.actor({x:Math.cos(a)*8,z:Math.sin(a)*8,y:0,a:-a,color:COLORS[i],item:i%3===0?'gift':'',moving:true},t);}
  for(let i=0;i<this.quality.snow;i++)this.add('flake',eye[0]+Math.sin(i*53.14)*22,((i*3.13-t*(.5+i%3*.2))%18+18)%18,eye[2]+Math.cos(i*31.21)*22);
  for(const g of this.groups.values()){g.mesh.isVisible=g.count>0;g.mesh.thinInstanceCount=g.count;if(g.count)g.mesh.thinInstanceBufferUpdated('matrix');}
  if(this.w!==this.canvas.clientWidth||this.h!==this.canvas.clientHeight){this.w=this.canvas.clientWidth;this.h=this.canvas.clientHeight;this.engine.resize();}
  this.camera.position.set(...eye);this.camera.setTarget(new this.B.Vector3(...at));this.scene.render();this.matrix=this.scene.getTransformMatrix().m;return true;
 }
}
