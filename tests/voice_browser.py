"""Actual capture (fake Chromium microphone), relay and mute in two browser tabs.
Run against the built image on localhost, a browser-trusted secure context.
"""
import argparse,json,time
from playwright.sync_api import sync_playwright,expect

def main(url,executable=None):
 errors=[];rx=[];controls=[]
 with sync_playwright() as pw:
  browser=pw.chromium.launch(headless=True,executable_path=executable,args=['--no-sandbox','--disable-webgl','--use-fake-device-for-media-stream','--use-fake-ui-for-media-stream','--disable-background-timer-throttling','--disable-renderer-backgrounding','--no-proxy-server'])
  ctx=browser.new_context(viewport={'width':1280,'height':800},permissions=['microphone']);host=ctx.new_page();guest=ctx.new_page()
  def receive(payload):
   if isinstance(payload,bytes):rx.append(payload)
   else:
    try: controls.append(json.loads(payload))
    except ValueError:pass
  guest.on('websocket',lambda ws:ws.on('framereceived',receive) if ws.url.endswith('/voice') else None)
  for p in (host,guest):p.on('pageerror',lambda e:errors.append(str(e)))
  host.goto(url,wait_until='load',timeout=20000);expect(host.locator('.random-wardrobe')).to_be_visible(timeout=20000);host.locator('.quality').first.select_option('low');host.locator('#name').fill('Voice Host');host.locator('#create').click();expect(host.locator('#hud')).to_be_visible(timeout=15000)
  guest.goto(host.url,wait_until='load',timeout=20000);guest.locator('.quality').first.select_option('low');guest.locator('#name').fill('Voice Guest');guest.locator('#join').click();expect(guest.locator('#hud')).to_be_visible(timeout=15000)
  for p in (guest,host):
   p.bring_to_front();p.locator('#openPlayers').click();p.locator('#voiceListen').click();expect(p.locator('#voiceStatus')).to_contain_text('Verbunden',timeout=15000)
  host.locator('#voiceMic').click();expect(host.locator('#voiceMic')).to_have_text('Mikrofon deaktivieren',timeout=20000);host.locator('#playersDrawer [data-close-social]').click()
  def talk(ms=1400):
   host.bring_to_front();host.locator('#game').evaluate('(e)=>{e.tabIndex=0;e.focus()}');host.keyboard.down('KeyT');host.wait_for_timeout(ms);host.keyboard.up('KeyT');guest.wait_for_timeout(350)
  talk();assert len(rx)>=5,('No microphone frames received',len(rx));assert all(len(p)==648 for p in rx);assert any(any(b!=128 for b in p[8:]) for p in rx),'Microphone only captured silence'
  guest.bring_to_front();guest.locator('#playerList .mute-one:visible').click();expect(guest.locator('#playerList .mute-one:visible')).to_have_attribute('aria-pressed','true');guest.wait_for_timeout(250);n=len(rx);talk(900);assert len(rx)==n,'Individual mute leaked audio'
  guest.bring_to_front();guest.locator('#playerList .mute-one:visible').click();guest.locator('#voiceAll').click();guest.wait_for_timeout(250);n=len(rx);talk(900);assert len(rx)==n,'Mute all leaked audio'
  guest.bring_to_front();guest.locator('#voiceAll').click();guest.wait_for_timeout(250);talk(900);assert len(rx)>n,'Audio did not resume'
  assert not errors,errors;print(f'Voice browser PASS: microphone worklet, {len(rx)} relayed frames, individual/all mute, unmute',flush=True);browser.close()
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--url',default='http://127.0.0.1:8080');p.add_argument('--executable');a=p.parse_args();main(a.url,a.executable)
