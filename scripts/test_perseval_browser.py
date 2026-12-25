"""Browser regression for a local review candidate; no external app access."""
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
def main():
    with sync_playwright() as pw:
        browser=pw.chromium.launch()
        for width,height in [(1440,1000),(768,1024),(390,844)]:
            page=browser.new_page(viewport={'width':width,'height':height},reduced_motion='reduce')
            page.route('**/*',lambda route: route.continue_() if route.request.url.startswith('file:') else route.abort())
            errors=[];page.on('pageerror',lambda e: errors.append(str(e)))
            page.goto((ROOT/'pages/plateforme/perseval.html').as_uri())
            assert page.locator('section').count()==17
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), f'horizontal overflow {width}'
            toggle=page.locator('#review-toggle');pane=page.locator('#evidence-dialog')
            assert not pane.is_visible()
            toggle.click()
            assert toggle.get_attribute('aria-expanded')=='true'
            for i,trigger in enumerate(page.locator('.evidence-trigger').all(),start=1):
                trigger.click();assert pane.is_visible();assert trigger.get_attribute('aria-expanded')=='true'
                assert 'Source admitted' in pane.inner_text()
                assert 'page placement pending' in pane.inner_text()
                page.keyboard.press('Escape')
                assert not pane.is_visible()
                assert trigger.evaluate('(e) => document.activeElement === e')
                trigger.click()
                internal=pane.get_by_role('link',name='Open internal evidence ledger entry')
                assert internal.get_attribute('href')==f'#source-{i}'
                internal.click()
                assert not pane.is_visible()
                entry=page.locator(f'#source-{i}')
                assert entry.is_visible() and entry.evaluate('(e) => document.activeElement === e')
            toggle.click()
            assert toggle.get_attribute('aria-expanded')=='false'
            assert not errors,errors
            print(f'PASS local HTML regression: {width}x{height}; no overflow, evidence citation/dialog, Escape focus, toggle.')
            page.close()
        browser.close()
if __name__=='__main__':main()
