// Binary snapshots are optional and negotiated, so old clients continue to work.
export const GZIP_PROTOCOL='nordpol-gzip-v1';
export async function decodeMessage(data){
 if(typeof data==='string')return JSON.parse(data);
 const stream=new Blob([data]).stream().pipeThrough(new DecompressionStream('gzip'));
 return JSON.parse(await new Response(stream).text());
}
