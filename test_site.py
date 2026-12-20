#!/usr/bin/env python3
"""Headless-browser checks for the site.

Needs: pip install playwright && playwright install chromium
Usage: python3 scripts/test_site.py [URL] [SHOT_DIR]
       With no URL, serves the repository on a local port. Screenshots go to SHOT_DIR if given.
"""
import functools, http.server, sys, threading
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
results = []


def ok(name, cond, detail=''):
    results.append(cond)
    print(('PASS ' if cond else 'FAIL ') + name + (f'  ({detail})' if detail else ''))


def serve():
    h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(ROOT))
    h.log_message = lambda *a: None
    srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), h)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return f'http://127.0.0.1:{srv.server_port}/'


url = sys.argv[1] if len(sys.argv) > 1 and sys.argv[1] else serve()   # "" also means: serve locally
shots = Path(sys.argv[2]) if len(sys.argv) > 2 else None

with sync_playwright() as p:
    try:
        b = p.chromium.launch()
    except Exception:            # no Playwright browser downloaded: use the installed Google Chrome
        b = p.chromium.launch(channel='chrome')
    pg = b.new_page(viewport={'width': 1366, 'height': 900})
    errors, bad = [], []
    pg.on('pageerror', lambda e: errors.append(str(e)))
    pg.on('response', lambda r: r.status >= 400 and r.url.startswith(url) and bad.append(f'{r.status} {r.url}'))
    pg.goto(url, wait_until='networkidle')

    ok('no JavaScript errors', not errors, '; '.join(errors))
    ok('no missing local files', not bad, '; '.join(bad))
    ok('title', 'Jasti S. Chowdary' in pg.title(), pg.title())
    for sec in ['hero', 'about', 'research', 'book', 'publications', 'students', 'awards',
                'experience', 'education', 'teaching', 'contact']:
        ok(f'section #{sec}', pg.locator(f'section#{sec}').count() == 1)
    n = pg.locator('.jsc-pubs li').count()
    ok('136 articles listed', n == 136, str(n))
    ok('photo loads', pg.evaluate("document.querySelector('.about-photo').naturalWidth") > 0)
    ok('year filter options', pg.locator('#pubYear option').count() > 20)

    pg.fill('#pubSearch', 'Rossby')
    shown = pg.locator('.jsc-pubs li:not([hidden])').count()
    ok('search narrows list', 0 < shown < 136, f'{shown} shown for "Rossby"')
    pg.fill('#pubSearch', '')
    pg.select_option('#pubYear', '2009')
    shown = pg.locator('.jsc-pubs li:not([hidden])').count()
    ok('year filter 2009 -> 1 paper', shown == 1, str(shown))
    pg.select_option('#pubYear', '')
    ok('filter reset', pg.locator('.jsc-pubs li:not([hidden])').count() == 136)

    doi = pg.locator('.jsc-pubs a.jsc-doi').first.get_attribute('href')
    ok('DOI links point to doi.org', doi.startswith('https://doi.org/10.'), doi)
    # Content specific to the design-source site must not leak in (co-author names in citations are fine).
    left = [w for w in ('Stanford', 'Nellore', 'youtube.com/@', 'mnimmaka', 'Project Scientist &middot;')
            if w in pg.content()]
    ok('no leftover content from the design-source site', not left, ', '.join(left))

    if shots:
        shots.mkdir(parents=True, exist_ok=True)
        pg.evaluate("document.querySelectorAll('.fade-in').forEach(e=>e.classList.add('visible'))")
        pg.screenshot(path=str(shots / 'desktop_top.png'))
        pg.wait_for_timeout(800)
        for sec in ('research', 'book', 'publications', 'students', 'awards', 'teaching', 'contact'):
            pg.locator(f'section#{sec}').scroll_into_view_if_needed()
            pg.evaluate(f"window.scrollTo(0, document.getElementById('{sec}').offsetTop - 60)")
            pg.wait_for_timeout(300)
            pg.screenshot(path=str(shots / f'desktop_{sec}.png'))

    m = b.new_page(viewport={'width': 390, 'height': 844})
    m.goto(url, wait_until='networkidle')
    w = m.evaluate('document.documentElement.scrollWidth')
    ok('mobile: no sideways scroll', w <= 390, f'scrollWidth {w}')
    if shots:
        m.evaluate("document.querySelectorAll('.fade-in').forEach(e=>e.classList.add('visible'))")
        m.wait_for_timeout(1500)        # let the hero-tag entrance animation finish
        m.screenshot(path=str(shots / 'mobile_top.png'))
    b.close()

print(f'\n{sum(results)}/{len(results)} checks passed')
sys.exit(0 if all(results) else 1)
