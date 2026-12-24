import asyncio,sys
from playwright.async_api import async_playwright
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    for lang,w,h,tag in [('zh-Hant',1366,900,'pc'),('zh-Hant',390,844,'m'),('zh-Hans',390,844,'m')]:
      pg=await b.new_page(viewport={'width':w,'height':h},device_scale_factor=1)
      errs=[];pg.on('pageerror',lambda e:errs.append(str(e)));pg.on('console',lambda m:m.type=='error' and errs.append(m.text))
      await pg.goto(f'file:///home/claude/rxpages/index.html?lang={lang}')
      await pg.wait_for_timeout(1500)
      await pg.evaluate("document.querySelectorAll('.rv').forEach(e=>e.classList.add('in'))")
      for sec in ['pricing','engine','trial','policy']:
        el=await pg.query_selector('#'+sec)
        await el.screenshot(path=f'build/shots/{tag}_{lang}_{sec}.png')
      print(lang,tag,'errors:',errs[:5])
      await pg.close()
    await b.close()
asyncio.run(main())
