"""Local UI test using the legacy fallback and a synthetic WebSocket.
Not a substitute for browser_smoke.py, which requires the built image.
"""
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
import mimetypes

ROOT=Path(__file__).resolve().parents[1]/'public'
MOCK=r'''
class MockSocket extends EventTarget {
 static OPEN=1;
 constructor(){super();this.readyState=1;this.pos=8;this.z=8;this.ticks=0;setTimeout(()=>this.onopen?.(),10);}
 send(data){const m=JSON.parse(data);if(m.t==='create'){this.duration=m.duration;this.emit({t:'welcome',id:'self',token:'mock',room:'ABCDE'});this.timer=setInterval(()=>this.state(),100);}if(m.t==='duration')this.duration=m.value;if(m.t==='input'){this.mx=m.x;this.mz=m.z;}if(m.t==='start')this.started=true;if(m.t==='ping')this.emit({t:'pong',id:m.id});}
 emit(m){setTimeout(()=>this.onmessage?.({data:JSON.stringify(m)}),0);}
 state(){this.pos+=(this.mx||0)*.6;this.z+=(this.mz||0)*.6;this.ticks++;this.emit({t:'state',room:'ABCDE',host:'self',duration:this.duration,phase:this.started?'free':'lobby',game:'tree',round:1,rounds:this.duration/5,remaining:this.duration*60,phaseRemaining:25,p:[['self','Browser Host','#d44e47',this.pos,this.z,0,0,'',0,0,1],['other','Other','#3da66d',9+Math.sin(this.ticks/5),9,0,1,'',0,0,1]],shots:[[1,10,8,1,'snowball']],stars:[],result:[],events:[]});}
 close(){clearInterval(this.timer);this.readyState=3;}
}
window.WebSocket=MockSocket;
'''
with sync_playwright() as pw:
    browser=pw.chromium.launch(headless=True,executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-gpu','--disable-webgl'])
    page=browser.new_page(viewport={'width':1280,'height':800})
    errors=[];page.on('pageerror',lambda e: errors.append(str(e)))
    import re
    html=(ROOT/'index.html').read_text()
    html=re.sub(r'<script[^>]*>.*?</script>','',html,flags=re.S)
    html=re.sub(r'<link[^>]*stylesheet[^>]*>','',html)
    page.set_content(html)
    page.add_style_tag(content=(ROOT/'style.css').read_text())
    page.evaluate(MOCK+"\nhistory.replaceState=()=>{};")
    sources={name:(ROOT/name).read_text() for name in ['engine.js','motion.js','babylon-renderer.js','game.js']}
    page.evaluate("""async sources=>{
      const urls={};for(const name of ['engine.js','motion.js','babylon-renderer.js','game.js']){
        let source=sources[name];for(const [dep,url] of Object.entries(urls))source=source.replaceAll("'./"+dep+"'",JSON.stringify(url));
        urls[name]=URL.createObjectURL(new Blob([source],{type:'text/javascript'}));
      }await import(urls['game.js']);
    }""",sources)
    page.wait_for_function('document.body.dataset.renderer',timeout=20000)
    expect(page.locator('body')).to_have_attribute('data-renderer','Software')
    page.locator('.quality').first.select_option('low')
    page.locator('#name').fill('Browser Host');page.locator('#duration').select_option('240');page.locator('#create').click()
    expect(page.locator('#hud')).to_be_visible(timeout=20000)
    expect(page.locator('#population')).to_have_text('2 / 100 Wichtel',timeout=20000)
    page.locator('#hostDuration').select_option('30');page.locator('#start').click()
    expect(page.locator('#phaseText')).to_contain_text('Runde 1',timeout=20000)
    page.keyboard.down('KeyD');page.wait_for_timeout(500);page.keyboard.up('KeyD');page.wait_for_timeout(2500)
    page.wait_for_function("Array.from(document.querySelectorAll('.diagnostics')).some(e=>/\\d+ FPS.*\\d+ ms/.test(e.textContent))",timeout=15000)
    assert not errors,errors
    print('Isolated fallback UI PASS:',page.locator('.diagnostics').last.text_content())
    browser.close()
