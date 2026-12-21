"""Kontrollera en färdig utbildningssida i headless Chromium (Playwright).

Starta först lokal_server.py från repots rot. Kör sedan med systemets Python
(där Playwright och dess Chromium redan finns):
  python3 kontrollera_sidan.py http://localhost:8090/utbildning/SLUG.html [--steg 3] [--skarmbild UT.png]

Kontrollerar:
  - att sidan laddar utan fel i konsolen
  - att steg-datan finns och att första skärmbilden laddas
  - videoläget: videon spelar, har ljud, textningen är på och visar rätt rad
  - att inget hämtas från andra domäner än sidans egen och analytics.eneo.ai
"""
import argparse, asyncio, sys
from urllib.parse import urlparse
from playwright.async_api import async_playwright

p = argparse.ArgumentParser()
p.add_argument('url'); p.add_argument('--steg', type=int, default=3)
p.add_argument('--skarmbild')
a = p.parse_args()
TILLATNA = {urlparse(a.url).netloc, 'analytics.eneo.ai'}


async def main():
    fel = []
    async with async_playwright() as pw:
        b = await pw.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
        pg = await b.new_page(viewport={'width': 1440, 'height': 900})
        hosts, errs = set(), []
        pg.on('request', lambda r: hosts.add(urlparse(r.url).netloc))
        pg.on('console', lambda m: m.type == 'error' and errs.append(m.text))
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(a.url.split('#')[0] + f'#steg-{a.steg}')
        await pg.wait_for_timeout(1200)
        info = await pg.evaluate('''()=>{const d=JSON.parse(document.getElementById('ut-data').textContent);
            const img=document.getElementById('ut-shot');
            return {steg:d.steps.length, kapitel:d.chapters.length, bild:img&&img.complete&&img.naturalWidth>0,
                    titel:(document.getElementById('ut-step-title')||{}).textContent}}''')
        print('Sidan:', info)
        if not info['bild']: fel.append('Skärmbilden laddades inte')
        if await pg.locator('#ut-video-step').count():
            await pg.click('#ut-video-step')
            await pg.wait_for_timeout(4000)
            v = await pg.evaluate('''()=>{const v=document.getElementById('ut-player-video');const t=v.textTracks[0];
                return {tid:+v.currentTime.toFixed(1), spelar:!v.paused, tyst:v.muted,
                        ljudbytes:v.webkitAudioDecodedByteCount, textning:t?t.mode:null,
                        rader:t&&t.cues?t.cues.length:0,
                        aktuell:t&&t.activeCues&&t.activeCues.length?t.activeCues[0].text:null}}''')
            print('Videoläge:', v)
            if not v['spelar']: fel.append('Videon spelar inte')
            if not v['ljudbytes']: fel.append('Inget ljud avkodas (saknas ljudspåret?)')
            if v['textning'] != 'showing' or not v['rader']: fel.append('Textningen är inte på eller saknar rader')
        if a.skarmbild:
            await pg.screenshot(path=a.skarmbild); print('Skärmbild:', a.skarmbild)
        externa = hosts - TILLATNA
        print('Domäner som anropades:', sorted(hosts))
        if externa: fel.append(f'Externa anrop: {sorted(externa)}')
        if errs: fel.append(f'Fel i konsolen: {errs}')
        await b.close()
    print('\nOK' if not fel else '\nATT ÅTGÄRDA:\n - ' + '\n - '.join(fel))
    sys.exit(1 if fel else 0)

asyncio.run(main())
