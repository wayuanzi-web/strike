"""烘焙步槍在軍械庫：原廠、純色塗裝、花紋塗裝＋貼紙＋掛飾"""
import asyncio, sys
from harness import *
TAG = sys.argv[1] if len(sys.argv) > 1 else 'a'
async def main():
    async with async_playwright() as p:
        browser, page, errors = await open_game(p, w=1100, h=520)
        ev = page.evaluate
        await page.wait_for_function("window.__strike.GUNASSET.state !== 'loading'", timeout=60000)
        await ev(f"() => {{ window.__G = '{sys.argv[2] if len(sys.argv) > 2 else 'rifle'}'; }}")
        print('GA', await ev("() => window.__strike.GUNASSET.state"))
        for skin, stk, charm in [('base', 'none', 'none'), ('desert', 'none', 'none'), ('tiger', 'first', 'dice'), ('neon', 'first', 'tag')]:
            r = await ev(f"""() => {{ const s = window.__strike; s.game.manual = true; s.P().xp = 1e7; s.P().ach = s.P().ach || {{}};
              const st = s.STICKERS.find((x) => x.id !== 'none'); s.equipArmory('skin', '{skin}'); s.equipArmory('charm', '{charm}');
              for (let i = 0; i < 3; i++) s.equipArmory('stk', '{stk}' === 'none' ? 'none' : st.id, i);
              if (!s.ARM.open) s.openArmory(); s.ARM.gun = (window.__G || 'rifle'); s.setViewmodel(window.__G || 'rifle'); s.ARM.auto = false; s.ARM.rot = 0.55; s.renderArmory();
              for (let i = 0; i < 40; i++) s.updateArmoryPreview(1/60); s.render(); return [s.P().skin, (s.getGun().userData.stk || []).length, s.stickerSpots(s.getGun()).length]; }}""")
            print(skin, r)
            await page.screenshot(path=f'{OUT}/ga_arm_{TAG}_{skin}.png', clip={'x': 0, 'y': 40, 'width': 640, 'height': 420})
        print('ERR', [e for e in errors if '404' not in e][:5]); await browser.close()
asyncio.run(main())
