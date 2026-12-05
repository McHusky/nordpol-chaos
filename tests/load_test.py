"""Real WebSocket test. Start server first; python tests/load_test.py --url http://127.0.0.1:8080 --seconds 10."""
import asyncio, argparse, json, math, time, statistics
import aiohttp
async def until(ws,kind,predicate=lambda x:True,timeout=10):
 async def read():
  while True:
   m=await ws.receive()
   if m.type!=aiohttp.WSMsgType.TEXT: raise RuntimeError(f'Connection closed: {m.type}')
   d=json.loads(m.data)
   if d.get('t')==kind and predicate(d): return d
 return await asyncio.wait_for(read(),timeout)
async def main(url,seconds):
 async with aiohttp.ClientSession(connector=aiohttp.TCPConnector(limit=0)) as session:
  async def conn(data):
   ws=await session.ws_connect(url+'/ws',heartbeat=20);await ws.send_json(data);return ws,await until(ws,'welcome')
  host,h=await conn({'t':'create','name':'Host','duration':240,'hat':'reindeer','skin':'#a86c49'});room=h['room']; print('Room',room,flush=True)
  guests=await asyncio.gather(*(conn({'t':'join','room':room,'name':f'Bot {i}','hat':'snowman','skin':'#75462f'}) for i in range(99)));all_ws=[host]+[x[0] for x in guests]
  ss=await until(host,'state',lambda d:len(d['p'])==100);assert ss['duration']==240; print('100 connected, 240-minute lobby',flush=True)
  profiles={p[0]:(p[2],*p[11:13],p[20]) for p in ss['p']};assert len(set(profiles.values()))==100
  # rc.18: after a join the roster is full; later rows send name and look only on change, so keep them like the browser does.
  assert all(isinstance(p[1],str) and all(isinstance(v,str) for v in profiles[p[0]]) for p in ss['p']),'full roster after the joins'
  def remember(d,cache):
   for p in d['p']:
    if p[1]!=0: cache[p[0]]=(p[2],*p[11:13],p[20])
   return True
  g0={}
  await host.send_json({'t':'emote','kind':'wave'});ss=await until(guests[0][0],'state',lambda d:remember(d,g0) and any(p[0]==h['id'] and p[13]=='wave' for p in d['p']));assert g0[h['id']]==profiles[h['id']] and len(g0)==100;print('Network cosmetics and emote propagation: PASS',flush=True)
  over=await session.ws_connect(url+'/ws');await over.send_json({'t':'join','room':room,'name':'Overflow'});err=await until(over,'error');assert 'voll' in err['message'];await over.close()
  await guests[0][0].send_json({'t':'duration','value':30});await guests[0][0].send_json({'t':'start'});ss=await until(host,'state');assert ss['phase']=='lobby' and ss['duration']==240
  await host.send_json({'t':'duration','value':60});ss=await until(host,'state',lambda d:d['duration']==60);await host.send_json({'t':'start'});ss=await until(host,'state',lambda d:d['phase']=='free');assert ss['rounds']==12 and ss['remaining']>=3598
  end=time.monotonic()+seconds
  received=[0]*100; bytes_in=[0]*100; positions=[None]*100; gaps=[]; roster=[0,0]  # rows without name/look, full rosters (client 0)
  async def player(i,ws):
   last=None
   async def rx():
    nonlocal last
    while time.monotonic()<end:
     try:m=await asyncio.wait_for(ws.receive(),1)
     except asyncio.TimeoutError:continue
     if m.type!=aiohttp.WSMsgType.TEXT: raise RuntimeError(f'Player {i} disconnected')
     d=json.loads(m.data)
     if d['t']=='state':
      received[i]+=1;bytes_in[i]+=len(m.data.encode()); t=time.monotonic()
      if i==0 and last:gaps.append(t-last)
      last=t
      if i==0: positions[0]=[x[3:5] for x in d['p']]; roster[0]+=sum(x[1]==0 for x in d['p']); roster[1]+=all(x[1]!=0 for x in d['p'])
   async def tx():
    n=0
    while time.monotonic()<end:
     a=i*.97+n*.021;await ws.send_json({'t':'input','x':math.sin(a),'z':math.cos(a),'a':a,'run':n%4==0})
     if n%15==0:await ws.send_json({'t':'action','kind':'throw'})
     if n%30==0:await ws.send_json({'t':'action','kind':'jump'})
     n+=1;await asyncio.sleep(.075)
   await asyncio.gather(rx(),tx())
  await asyncio.gather(*(player(i,ws) for i,ws in enumerate(all_ws)))
  assert min(received)>seconds*3,(min(received),seconds)
  assert roster[0]>0 and roster[1]>=max(1,int(seconds/3)-1),roster
  print(f'{seconds}s active traffic: min/median snapshots per client {min(received)}/{statistics.median(received):.0f}; aggregate delivered {sum(bytes_in)/1e6:.2f} MB; median host snapshot interval {statistics.median(gaps)*1000:.0f} ms; max {max(gaps)*1000:.0f} ms; full rosters {roster[1]}',flush=True)
  assert positions[0]!=[x[3:5] for x in ss['p']]
  old,w=guests[0];await old.close();resume,w2=await conn({'t':'resume','room':room,'token':w['token']});assert w2['id']==w['id'];resumed=await until(resume,'state',lambda d:any(p[0]==w2['id'] and p[1]!=0 for p in d['p']));assert next((p[2],*p[11:13],p[20]) for p in resumed['p'] if p[0]==w2['id'])==profiles[w2['id']];await resume.close()
  await host.send_json({'t':'stop'});await until(host,'state',lambda d:d['phase']=='final');await host.send_json({'t':'reset'});await until(host,'state',lambda d:d['phase']=='lobby');print('Host controls, overflow rejection, movement, reconnect, stop and reset: PASS',flush=True)
  await asyncio.gather(*(ws.close() for ws in all_ws if not ws.closed))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--url',default='http://127.0.0.1:8080');p.add_argument('--seconds',type=int,default=10);a=p.parse_args();asyncio.run(main(a.url,a.seconds))
