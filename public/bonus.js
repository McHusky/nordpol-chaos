// rc.18 Bonus-Ereignisse: at most one per discipline, announced by the server. The Goldene
// Minute doubles all points, the Schneesturm drives snowballs off course (and thickens the
// snowfall), at the Bescherung Santa flies over the plaza and drops gifts to collect. The
// numbers come from world-layout.json ('bonus'); server.py uses the same.
import {WORLD} from './world-layout.js';
import {Mesh} from './engine.js';
import {partMatrix} from './avatar.js';
export const BONUS=WORLD.bonus,BONUS_FLIGHT=BONUS.flight;
export const BONUS_NAMES=Object.freeze({golden:'Goldene Minute',storm:'Schneesturm',santa:'Bescherung'});

function present(m,box,ribbon){
 m.box(0,.26,0,.52,.52,.52,box);
 m.box(0,.265,0,.54,.54,.11,ribbon);m.box(0,.265,0,.11,.54,.54,ribbon);
 for(const q of [-1,1])m.smoothSphere(q*.11,.57,0,.12,.07,.09,ribbon,7,4);m.smoothSphere(0,.56,0,.06,.06,.06,ribbon,6,4);
}
export function bonusMeshes(){
 const parts=new Map(),put=(key,f)=>{const m=new Mesh();f(m);parts.set(key,m);};
 put('bonus:gift',m=>present(m,'#c8323f','#ffd45b'));
 put('bonus:gold',m=>present(m,'#f2c14e','#c8323f'));
 // A soft ring on the snow where a gift lies, so it is easy to spot from afar.
 put('bonus:ring',m=>{for(let i=0;i<18;i++){const a=i*Math.PI/9,b=(i+.7)*Math.PI/9,r0=.55,r1=.7;
  m.quad([Math.cos(a)*r0,0,Math.sin(a)*r0],[Math.cos(b)*r0,0,Math.sin(b)*r0],[Math.cos(b)*r1,0,Math.sin(b)*r1],[Math.cos(a)*r1,0,Math.sin(a)*r1],'#ffbf3a',[0,1,0]);}});
 return parts;
}
// Height of a gift `age` seconds after it left the sleigh: it falls from the flight height and
// lands after `fall` seconds; then it lies on the snow, bobbing a little.
export function giftHeight(age,id=0,t=0){const fall=BONUS.santa.fall;
 if(age<fall)return BONUS_FLIGHT.height*(1-(age/fall)**2);
 return .04+Math.max(0,Math.sin(Math.min(1,(age-fall)/.35)*Math.PI))*.35+Math.sin(t*2.2+id)*.02;}
// view: {gifts:[[id,x,z,kind,age]]}.
export function bonusParts(view,t,add){
 if(!view)return;
 for(const [id,x,z,kind,age] of view.gifts||[]){const y=giftHeight(age,id,t),landed=age>=BONUS.santa.fall;
  add(kind==='gold'?'bonus:gold':'bonus:gift',partMatrix(x,y,z,landed?t*.6+id:age*5+id,landed?0:Math.sin(age*7+id)*.4,0,1));
  if(landed)add('bonus:ring',partMatrix(x,.05,z,t*.5+id,0,0,1));}
}
// The banner line while an event runs, or ''.
export function bonusLine(bonus){
 if(!Array.isArray(bonus)||!BONUS_NAMES[bonus[0]])return '';const [kind,left]=bonus,rest=` · noch ${Math.max(0,Math.ceil(left))} s`;
 if(kind==='golden')return '✨ Goldene Minute · alle Punkte ×2'+rest;
 if(kind==='storm')return '🌨️ Schneesturm · der Wind treibt die Schneebälle ab'+rest;
 const p=BONUS.santa.points;return `🎅 Bescherung · Geschenke einsammeln +${p.gift} · goldene +${p.gold}`+rest;
}
// How strong the storm is right now (0..1, easing in and out over two seconds) and where the
// wind blows (unit vector), for the snowfall and the fog. null without a storm.
export function stormView(bonus,since=99){
 if(!Array.isArray(bonus)||bonus[0]!=='storm')return null;const [,left,wind]=bonus;
 const k=Math.max(0,Math.min(1,since/2,left/2));return {k,wind:[Math.sin(wind||0),Math.cos(wind||0)]};
}
