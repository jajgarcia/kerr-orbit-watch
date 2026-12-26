"""Check the local preview with Playwright. No watch or account required."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import os
from pathlib import Path
from threading import Thread

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent


def exercise(page, url):
    failures = []
    page.on("pageerror", lambda exc: failures.append(str(exc)))
    page.on("response", lambda r: failures.append(r.url) if r.status >= 400 else None)

    def wait_for_art():
        page.wait_for_function(
            "active === geometry().key && art && document.querySelector('#chart').complete",
            timeout=8000,
        )

    def click(selector):
        page.locator(selector).click(timeout=4000)

    def fits():
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")

    page.goto(url)
    wait_for_art()
    fits()
    click('#gas button[data-value="loop"]')
    click('#tap')
    assert page.locator('#chart').is_visible()
    click('#model')
    assert page.evaluate('!state.rel')
    click('#tap')
    assert page.evaluate("playing && state.view === 'disk'")
    click('#params')
    assert not page.locator('#params').is_checked()
    click('#cycle')
    for _ in range(2):
        for view, rel in [('spectrum', True), ('spectrum', False), ('disk', True)]:
            click('#tap')
            assert page.evaluate('[state.view, state.rel, playing]') == [view, rel, True]

    click('#views button[data-value="ambient"]')
    assert page.evaluate('!playing && state.sleep')
    assert page.locator('#date').is_visible()
    click('#tap')
    assert page.evaluate('playing && !state.sleep')

    for hour, angle in zip([0, 9, 12, 15, 18], [30, 40, 50, 60, 75]):
        page.locator('#hour').fill(str(hour * 60))
        for j, spin in enumerate([0, 250, 500, 750, 998]):
            page.locator('#charge').fill(str(20 * j))
            wait_for_art()
            assert page.evaluate('active') == f'a{spin}_i{angle}'

    click('#gas button[data-value="off"]')
    assert page.evaluate('!playing')
    click('#inc button[data-value="30"]')
    click('#spin button[data-value="998"]')
    wait_for_art()
    assert page.evaluate('active') == 'a998_i30'
    click('#gas button[data-value="wake"]')
    assert page.evaluate('playing')
    page.wait_for_function('!playing', timeout=5000)

    for width in [320, 360, 390, 430, 820, 860, 1024]:
        page.set_viewport_size(dict(width=width, height=830))
        fits()
        if width == 390:
            click('#reset')
            wait_for_art()

    for route, selector in [('classic/', '.ko-swap'), ('original/', '.dial')]:
        page.goto(url + route)
        click(selector)
    assert not failures, failures
    print('PASS. All 25 geometries, taps, motion, ambient view, seven widths and both historical pages.')


if __name__ == '__main__':
    handler = partial(SimpleHTTPRequestHandler, directory=str(ROOT))
    with ThreadingHTTPServer(('127.0.0.1', 0), handler) as server:
        Thread(target=server.serve_forever, daemon=True).start()
        try:
            with sync_playwright() as pw:
                browser = pw.chromium.launch(executable_path=os.getenv('CHROMIUM_PATH'))
                page = browser.new_page(viewport=dict(width=1300, height=880))
                exercise(page, f'http://127.0.0.1:{server.server_port}/')
                browser.close()
        finally:
            server.shutdown()
