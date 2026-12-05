// Christmas market stalls (rc.8): E at a stall gives a short treat in lobby and preparation.
// The server owns the rules (server.py STALL_TREATS); this table must stay in the same order.
import {WORLD} from './world-layout.js';

export const TREATS=Object.freeze({
 cocoa:Object.freeze({label:'Kakao-Stand',icon:'☕',effect:'Kakao-Schub',hint:'Heißen Kakao holen',toast:'Heißer Kakao! 12 Sekunden schneller laufen.'}),
 gingerbread:Object.freeze({label:'Lebkuchen-Stand',icon:'🍪',effect:'Lebkuchen-Sprung',hint:'Lebkuchen holen',toast:'Lebkuchen! 12 Sekunden höher springen.'}),
 gift:Object.freeze({label:'Geschenke-Stand',icon:'🎁',effect:'',hint:'Überraschungsgeschenk holen',toast:'Überraschungsgeschenk! [ H ] öffnen · [ F ] werfen · [ R ] abstellen.'}),
});
export const STALL_TREATS=Object.freeze(['cocoa','gingerbread','cocoa','gingerbread','gift','gift']);
export const STALL_REACH=1.6;
export const BUFF_SECONDS=12;
export const STALL_COOLDOWN=25;
export const COCOA_SPEED=1.2;

// [index, x, z, w, d, treat] for every stall prop, in layout order.
export const STALLS=Object.freeze(WORLD.props.filter(p=>p[6]==='stall').map(([x,z,w,d],i)=>Object.freeze([i,x,z,w,d,STALL_TREATS[i%STALL_TREATS.length]])));

// rc.18: the café counter (cocoa) and the gingerbread table in the Wichtelstube serve like stalls
// (server.py appends them to its STALLS). Their index is a string, the market stalls keep numbers.
export const ROOM_STALLS=Object.freeze((WORLD.rooms?.treats||[]).map(([x,z,w,d,treat],i)=>Object.freeze(['room'+i,x,z,w,d,treat])));
// Distance from a point to the edge of a stall's counter (0 when touching).
export function stallDistance(stall,x,z){
 const [,sx,sz,w,d]=stall;
 return Math.hypot(Math.max(0,Math.abs(x-sx)-w/2),Math.max(0,Math.abs(z-sz)-d/2));
}
export function nearestStall(x,z,reach=STALL_REACH){
 let best=null,bestD=Infinity;
 for(const s of [...STALLS,...ROOM_STALLS]){const d=stallDistance(s,x,z);if(d<bestD){best=s;bestD=d;}}
 return best&&bestD<=reach?best:null;
}
// Speed factor that the server applies, so client prediction stays in step.
export function buffSpeed(buff,remaining){return buff==='cocoa'&&remaining>0?COCOA_SPEED:1;}

// Hidden golden bells (rc.8), positions from world-layout (server.py BELLS). The server
// keeps a bit mask of the bells each player has rung.
export const BELLS=Object.freeze((WORLD.bells||[]).map(b=>Object.freeze([...b])));
export const BELL_REACH=1.5;
export const bellCount=mask=>{let n=0;for(let m=Number(mask)>>>0;m;m&=m-1)n++;return n;};
export function nearestBell(x,z,reach=BELL_REACH){
 let best=-1,bestD=Infinity;
 BELLS.forEach(([bx,bz],i)=>{const d=Math.hypot(bx-x,bz-z);if(d<bestD){best=i;bestD=d;}});
 return best>=0&&bestD<=reach?best:-1;
}
// Hands reach about 1.2 m above the feet (server rule).
export const bellInReach=(i,feetY)=>BELLS[i]&&feetY+1.2>=BELLS[i][2]-.8;
