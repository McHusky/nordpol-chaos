// rc.11 Nordwiese: sleigh track and tree toss geometry shared by game, prediction and both
// renderers. server.py implements the same formulas (track_point, track_coords, gate_hit,
// grid_slot, toss_power); all numbers come from world-layout.json.
import {WORLD} from './world-layout.js';
export const TRACK=WORLD.track,TOSS=WORLD.toss,SANTA=WORLD.santa;
const [CX,CZ]=TRACK.center,L=TRACK.half,R=TRACK.radius;
export const TRACK_LENGTH=4*L+2*Math.PI*R,GATES=TRACK.gates,LAPS=TRACK.laps,HALF_WIDTH=TRACK.width;
export const GATE_SPACING=TRACK_LENGTH/GATES;
const S1=2*L,S2=2*L+Math.PI*R,S3=4*L+Math.PI*R;
const wrap=s=>((s%TRACK_LENGTH)+TRACK_LENGTH)%TRACK_LENGTH;
// Centre line point and unit tangent (direction of travel) at distance s.
export function trackPoint(s){s=wrap(s);
 if(s<S1)return {x:CX-L+s,z:CZ-R,tx:1,tz:0};
 if(s<S2){const f=-Math.PI/2+(s-S1)/R;return {x:CX+L+R*Math.cos(f),z:CZ+R*Math.sin(f),tx:-Math.sin(f),tz:Math.cos(f)};}
 if(s<S3)return {x:CX+L-(s-S2),z:CZ+R,tx:-1,tz:0};
 const f=Math.PI/2+(s-S3)/R;return {x:CX-L+R*Math.cos(f),z:CZ+R*Math.sin(f),tx:-Math.sin(f),tz:Math.cos(f)};}
// Point at distance s, shifted sideways; positive offsets lie towards the infield.
export function trackOffset(s,d){const p=trackPoint(s);return [p.x-p.tz*d,p.z+p.tx*d];}
// Nearest centre-line distance s and signed sideways offset d (positive = infield side).
export function trackCoords(x,z){const lx=x-CX,lz=z-CZ;
 if(lx>L){const f=Math.atan2(lz,lx-L);return {s:S1+(f+Math.PI/2)*R,d:R-Math.hypot(lx-L,lz)};}
 if(lx<-L){let f=Math.atan2(lz,lx+L);if(f<0)f+=Math.PI*2;return {s:S3+(f-Math.PI/2)*R,d:R-Math.hypot(lx+L,lz)};}
 return Math.abs(lz+R)<=Math.abs(lz-R)?{s:lx+L,d:lz+R}:{s:S2+(L-lx),d:R-lz};}
export const onTrack=(x,z)=>Math.abs(trackCoords(x,z).d)<=HALF_WIDTH;
export const gateS=k=>wrap(TRACK.finish+k*GATE_SPACING);
// A gate counts while the sleigh is inside a 4 m deep window across the full track width.
export function gateHit(k,x,z){const p=trackPoint(gateS(k)),dx=x-p.x,dz=z-p.z,along=dx*p.tx+dz*p.tz,lat=-dx*p.tz+dz*p.tx;return Math.abs(lat)<=HALF_WIDTH+.8&&along>=-1&&along<=3;}
// Start grid behind the finish line: seven sleighs abreast, rows every 2.6 m.
export function gridSlot(i){const g=TRACK.grid,rows=14,slot=i%(g.columns*rows),row=Math.floor(slot/g.columns),col=slot%g.columns;return trackOffset(TRACK.finish-2.2-row*g.rows,(col-(g.columns-1)/2)*g.spacing);}
export const boostPads=()=>TRACK.boosts.map(([s,d])=>trackOffset(s,d));
// Race order: finished sleighs by place, then gates passed, then distance to the next gate.
export function raceKey(gates,place,x,z){if(place>0)return 1e6-place;const next=(gates+1)%GATES,ds=wrap(gateS(next)-trackCoords(x,z).s);return gates+Math.max(0,Math.min(.999,1-ds/GATE_SPACING));}
export function tossPower(hold){const c=TOSS.cycle,ph=((hold%c)+c)%c/c;return 1-Math.abs(2*ph-1);}
export function tossDistance(power,runup=false){return (TOSS.base+TOSS.reach*Math.pow(Math.max(0,Math.min(1,power)),1.5))*(runup?TOSS.runup:1);}
// Where the throwing elves stand at the start of the tree toss (behind the line, in the infield).
export const TOSS_AREA=Object.freeze({x0:TOSS.line-11,x1:TOSS.line-1.5,z0:TOSS.field[0]+2,z1:TOSS.field[1]-2});
export const FIR_PILES=Object.freeze(Object.entries(WORLD.stations).filter(([k])=>k.startsWith('firpile')).map(([,v])=>v));
// A thrown fir in flight (snapshot record [id,owner,x0,z0,x1,z1,age,dur,...]): a high arc,
// tumbling end over end, then lying in the snow with the top pointing away from the line.
export function tossFlight(q){const [,,x0,z0,x1,z1,age,dur]=q,f=Math.max(0,Math.min(1,age/Math.max(.1,dur))),d=Math.hypot(x1-x0,z1-z0),apex=2.5+d*.12;
 return {x:x0+(x1-x0)*f,z:z0+(z1-z0)*f,y:1.4*(1-f)+.45*f+apex*4*f*(1-f),a:Math.atan2(x1-x0,z1-z0),pitch:Math.PI/2+(f-1)*Math.PI*2.5,roll:0,landed:f>=1};}
