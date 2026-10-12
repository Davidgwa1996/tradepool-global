"""Real browser, responsive, route, interaction and JS-error smoke checks.
Run against your local/staging full stack with Playwright browsers installed.
This is not formal WCAG certification or full business-process coverage.
"""
import argparse
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

SIZES=[(320,720),(390,844),(768,1024),(1440,900)]
ROUTES=['/','/routes','/catalogue','/pools','/signup','/how-it-works/video']

def check_page(page,base,route,width,failures):
    label=f'{page.context.browser.browser_type.name} {width}px {route}'
    try:
        response=page.goto(base+route,wait_until='domcontentloaded',timeout=35000)
        if not response or response.status>=400:
            failures.append(f'{label}: HTTP {response.status if response else "no response"}')
            return
        page.wait_for_timeout(500)
        if page.locator('h1').count()==0:
            failures.append(f'{label}: missing h1')
        if page.evaluate('document.documentElement.scrollWidth > window.innerWidth + 6'):
            failures.append(f'{label}: horizontal page overflow')
        if route=='/':
            if page.locator('.route-story-card').count()!=5:
                failures.append(f'{label}: expected exactly 5 full-size trade route cards')
            if page.locator('.journey-story-visual img').count()<1:
                failures.append(f'{label}: journey image not present')
            page.get_by_role('button',name='Next journey stage').click()
            try:
                page.locator('.journey-story-section[data-current-stage="2"]').wait_for(state='attached',timeout=8000)
                page.locator('.journey-story-info h3').get_by_text('Join or create a pool',exact=True).wait_for(state='visible',timeout=8000)
            except Exception:
                failures.append(f'{label}: journey did not advance')
            # Image elements are not placeholders: verify at least current artwork decodes.
            page.wait_for_function("""() => {
              const image=document.querySelector('.journey-story-visual img');
              return Boolean(image && image.complete && image.naturalWidth>0)
            }""",timeout=12000)
            if page.locator('.trade-routes-showcase img:not([alt])').count():
                failures.append(f'{label}: trade route image without alt text')
        if route=='/how-it-works/video' and page.locator('video').count()==0:
            failures.append(f'{label}: video player missing')
    except Exception as exc:
        failures.append(f'{label}: {str(exc)[:300]}')

def run():
    p=argparse.ArgumentParser()
    p.add_argument('--base',default='http://localhost:3000')
    p.add_argument('--browsers',nargs='+',default=['chromium','firefox','webkit'],choices=['chromium','firefox','webkit'])
    args=p.parse_args()
    base=args.base.rstrip('/')
    shots=Path('artifacts/browser');shots.mkdir(parents=True,exist_ok=True)
    failures=[]
    with sync_playwright() as p:
        for browser_name in args.browsers:
            browser=getattr(p,browser_name).launch(headless=True)
            for width,height in SIZES:
                context=browser.new_context(viewport={'width':width,'height':height},device_scale_factor=1)
                page=context.new_page()
                errors=[]
                page.on('pageerror',lambda error:errors.append(str(error)))
                for route in ROUTES:
                    check_page(page,base,route,width,failures)
                if errors:
                    failures.extend(f'{browser_name} {width}px JS error: {v[:250]}' for v in errors[:5])
                try:
                    page.goto(base+'/',wait_until='domcontentloaded')
                    page.screenshot(path=str(shots/f'landing-{browser_name}-{width}.png'),full_page=True)
                except Exception as exc: failures.append(f'{browser_name} screenshot: {str(exc)[:200]}')
                context.close()
            # Reduced motion must leave the page usable and carousel manually navigable.
            ctx=browser.new_context(reduced_motion='reduce',viewport={'width':390,'height':844})
            pg=ctx.new_page()
            try:
                pg.goto(base+'/',wait_until='load',timeout=35000)
                # Clicking auto-scrolls the button into view and avoids a stale
                # scroll_into_view_if_needed locator during React hydration.
                next_button=pg.get_by_role('button',name='Next journey stage')
                next_button.wait_for(state='visible',timeout=15000)
                # Hydration can replace pre-rendered elements; wait until React
                # has had an opportunity to attach handlers before clicking.
                pg.wait_for_timeout(350)
                next_button.click(timeout=15000)
                pg.locator('.journey-story-section[data-current-stage="2"]').wait_for(state='attached',timeout=10000)
                pg.locator('.journey-story-info h3').get_by_text('Join or create a pool',exact=True).wait_for(state='visible',timeout=10000)
                # Test manual reverse navigation as well under reduced motion.
                pg.get_by_role('button',name='Previous journey stage').click(timeout=15000)
                pg.locator('.journey-story-section[data-current-stage="1"]').wait_for(state='attached',timeout=10000)
            except Exception as exc:
                try:
                    pg.screenshot(path=str(shots/f'reduced-motion-failure-{browser_name}.png'),full_page=True)
                except Exception:pass
                failures.append(f'{browser_name} reduced motion: {str(exc)[:320]}')
            ctx.close();browser.close()
    if failures:
        print(f'FAIL: {len(failures)} browser checks')
        for problem in failures:print(' -',problem)
        return 1
    print(f'PASS: {len(args.browsers)} browser engines × {len(SIZES)} viewports × {len(ROUTES)} routes; journey controls and reduced-motion checks.')
    print('Screenshots:',shots.resolve())
    return 0

if __name__=='__main__':sys.exit(run())
