"""Use real Chrome and save the pixels exactly as captured."""
import json
import os
import shutil
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

temp = Path(os.environ['RUNNER_TEMP'])
session = json.loads((temp / 'session.json').read_text())
origin = 'http://localhost:8000'
with sync_playwright() as playwright:
    browser = playwright.chromium.launch(
        executable_path=shutil.which('google-chrome'), headless=True,
        args=['--no-sandbox', '--disable-dev-shm-usage'],
    )
    context = browser.new_context(
        viewport={'width': 900, 'height': 800}, device_scale_factor=1, locale='en-US',
        reduced_motion='reduce',
    )
    context.add_cookies([{'name': session['name'], 'value': session['value'], 'url': origin}])
    page = context.new_page()
    page.on('pageerror', lambda error: print('Browser error:', error))
    response = page.goto(origin + session['path'], wait_until='networkidle', timeout=180000)
    print('Page:', page.url, 'HTTP:', response.status, 'Title:', page.title())
    assert response.status == 200
    field = page.locator('.choices').filter(has=page.locator('select[name="readiness"]'))
    field.wait_for(state='visible', timeout=30000)
    field.locator('.choices__inner').click()
    panel = field.locator('.choices__list--dropdown')
    panel.wait_for(state='visible')
    panel.get_by_text('Missing speaker photo', exact=True).wait_for(state='visible')
    page.evaluate('document.fonts.ready')
    page.wait_for_timeout(500)
    print('Field:', field.bounding_box(), 'Menu:', panel.bounding_box())
    print('Word layout:', panel.locator('.choices__item--choice').evaluate_all("""items => items.map(item => {
      const walker = document.createTreeWalker(item, NodeFilter.SHOW_TEXT);
      let node;
      const split = [];
      while ((node = walker.nextNode())) {
        for (const word of node.textContent.matchAll(/\\p{L}+/gu)) {
          const range = document.createRange();
          range.setStart(node, word.index);
          range.setEnd(node, word.index + word[0].length);
          if (range.getClientRects().length > 1) split.push(word[0]);
        }
      }
      return {label: item.textContent, split};
    })"""))
    page.screenshot(path=str(temp / (sys.argv[1] + '.png')), animations='disabled')
    browser.close()
