"""Render actual synthesized effects with Chromium Web Audio (no speakers needed)."""
import argparse
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]

def main(executable=None):
 with sync_playwright() as pw:
  browser=pw.chromium.launch(headless=True,executable_path=executable,args=['--no-sandbox','--disable-gpu'])
  page=browser.new_page();page.set_content('<html><body></body></html>')
  result=page.evaluate('''async source=>{
   const url=URL.createObjectURL(new Blob([source],{type:'text/javascript'}));const {ChaosSfx,SFX_PRESETS}=await import(url);URL.revokeObjectURL(url);
   const output={};for(const kind of Object.keys(SFX_PRESETS)){
    const ctx=new OfflineAudioContext(2,48000,48000);
    // Schedule before the offline clock begins. Expose a running state just for
    // this offline test; all nodes, filters, mixing and PCM are real Web Audio.
    const audio=new Proxy(ctx,{get(target,key){if(key==='state')return 'running';const v=target[key];return typeof v==='function'?v.bind(target):v;}});
    const sfx=new ChaosSfx(audio);if(!sfx.play(kind,{gain:1,pan:-.8}))throw Error(kind+' rejected');
    const rendered=await ctx.startRendering();const channels=[rendered.getChannelData(0),rendered.getChannelData(1)];
    const rms=channels.map(ch=>Math.sqrt(ch.reduce((sum,v)=>sum+v*v,0)/ch.length));let peak=0;for(const ch of channels)for(const v of ch){if(!Number.isFinite(v))throw Error('non-finite sample');peak=Math.max(peak,Math.abs(v));}
    output[kind]={rms,peak};
   }return output;
  }''',(ROOT/'public/sfx.js').read_text(encoding='utf-8'))
  for kind,m in result.items():
   assert .001<m['peak']<.95,(kind,m)
   assert m['rms'][0]>.0001 and m['rms'][0]>m['rms'][1]*1.3,(kind,m)
  assert abs(result['snowstorm']['rms'][0]-result['giftlauncher']['rms'][0])>.001,result
  print('Chromium Web Audio PASS:',len(result),'synthesized effects rendered; finite non-silent PCM, distinct toy effects, stereo panning and peak headroom',flush=True)
  browser.close()
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--executable');main(p.parse_args().executable)
