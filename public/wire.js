// Binary snapshots are optional and negotiated, so old clients continue to work.
export const GZIP_PROTOCOL='nordpol-gzip-v1';
export async function decodeMessage(data){
 if(typeof data==='string')return JSON.parse(data);
 const stream=new Blob([data]).stream().pipeThrough(new DecompressionStream('gzip'));
 return JSON.parse(await new Response(stream).text());
}
// rc.18: player rows carry name, colour, hat, skin and outfit only when they changed (and in a
// full roster every few seconds); otherwise these fields are 0. This puts the last known values
// back, so every other part of the client sees complete rows. Unknown players get a neutral name.
export const ROSTER_FIELDS=Object.freeze([1,2,11,12,20]);
export function restoreRoster(rows,cache){
 if(!Array.isArray(rows))return rows;
 for(const row of rows){if(!Array.isArray(row))continue;const known=cache.get(row[0]);
  if(row[1]===0){for(const i of ROSTER_FIELDS)row[i]=known?known[i]:i===1?'Wichtel':undefined;}
  else cache.set(row[0],Object.fromEntries(ROSTER_FIELDS.map(i=>[i,row[i]])));}
 return rows;
}
