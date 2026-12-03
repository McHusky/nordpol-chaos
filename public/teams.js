// rc.9: elf teams. The server assigns them at the start of a match (shuffled, balanced)
// and scores every round per team as the average of its members' round points.
export const TEAMS=Object.freeze({
 red:Object.freeze({name:'Rote Zipfel',short:'Rot',color:'#e05252',badge:'🔴'}),
 green:Object.freeze({name:'Grüne Tannen',short:'Grün',color:'#3fb872',badge:'🟢'}),
 blue:Object.freeze({name:'Blaue Eiszapfen',short:'Blau',color:'#4d9ae6',badge:'🔵'}),
 gold:Object.freeze({name:'Goldene Sterne',short:'Gold',color:'#f2b83d',badge:'🟡'})
});
export const TEAM_MODES=Object.freeze([['auto','Automatisch (ab 4 Wichteln)'],['off','Aus · jeder für sich'],['2','2 Teams'],['4','4 Teams']]);
export const teamOf=key=>Object.hasOwn(TEAMS,key)?TEAMS[key]:null;
export const teamBadge=key=>teamOf(key)?.badge||'';
// Rows from the snapshot ([key, points, online members]) in a stable order with ranks.
export function teamStandings(rows=[]){
 const valid=rows.filter(r=>Array.isArray(r)&&teamOf(r[0])).map(([key,points,members])=>({key,points:Number(points)||0,members:Number(members)||0,...teamOf(key)}));
 const sorted=[...valid].sort((a,b)=>b.points-a.points||Object.keys(TEAMS).indexOf(a.key)-Object.keys(TEAMS).indexOf(b.key));
 let rank=0,prev=null;sorted.forEach((t,i)=>{if(t.points!==prev){rank=i+1;prev=t.points;}t.rank=rank;});
 return sorted;
}
// One line per team for the round result: "🟢 Grüne Tannen +612 (25 Wichtel)".
export function teamRoundLines(rows=[]){
 return rows.filter(r=>Array.isArray(r)&&teamOf(r[0])).map(([key,score,members])=>`${teamOf(key).badge} ${teamOf(key).name} +${Number(score)||0}`+(members?` · ${members} Wichtel`:''));
}
// Flat dotted ring under an elf's feet, drawn once per team colour (instanced).
export function teamRing(g,color){
 for(let i=0;i<16;i++){const a=i/16*Math.PI*2;g.smoothSphere(Math.sin(a)*.74,.05,Math.cos(a)*.74,.15,.04,.15,color,6,3);}
}
