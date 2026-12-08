#!/usr/bin/env python3
"""Checks the plugin from the repository root:

1. kiosk-satellite-plugin.json and assets/cards/clock.json are what
   tools/generate.py makes (edit the generator, not the JSON).
2. Every expression in the card parses with a port of Kiosk Satellite's
   expression language, and the card shows the expected text.
3. The Scale drawing fits its box for several card shapes.
4. The custom date codes render as expected (needs jinja2).

    python3 tools/test.py
"""
import datetime
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
failures = []


def check(ok, what):
    print(('ok    ' if ok else 'FAIL  ') + what)
    if not ok:
        failures.append(what)


# 1. Generated files are current.
with tempfile.TemporaryDirectory() as temp:
    subprocess.run([sys.executable, str(ROOT / 'tools/generate.py'), temp], check=True, capture_output=True)
    for name in ('kiosk-satellite-plugin.json', 'assets/cards/clock.json'):
        check((Path(temp) / name).read_bytes() == (ROOT / name).read_bytes(), f'{name} matches tools/generate.py')

# 2. Expressions and text.
run = subprocess.run([sys.executable, str(ROOT / 'tools/test_template.py')], cwd=ROOT, capture_output=True, text=True)
check(run.returncode == 0, 'every expression parses and evaluates')
out = run.stdout
for expected in ["'10:12'@52.0 | ' '@21.8 | 'pm'@21.8 | 'December 7th, 2026'",
                 "'22:12'@52.0 | '53'@21.8", "'9:05'@32.0 | '07'@13.4 | 'am'@13.4",
                 "'12:00'@52.0 | ' '@21.8 | 'am'", "'Monday, December 7th'", "'12/07/26'", "'07/12/2026'",
                 "'2026-12-07'", "'December 11th, 2026'", "'December 22nd, 2026'", "'January 31st, 2026'"]:
    check(expected in out, f'card shows {expected}')
check('ticks/sec=True' in out and re.search(r"defaults.*ticks/sec=False", out) is not None,
      'ticks each second only while seconds show')

# 3. Scale fits.
from test_scale import run as scale  # noqa: E402

ADV = {**{d: 0.5713 for d in '0123456789'}, ':': 0.2725, 'a': 0.55, 'p': 0.58, 'm': 0.88}
now = datetime.datetime(2026, 9, 23, 22, 12, 53)
for w, h, cfg in [(500, 200, {'show_seconds': True}), (300, 300, {}), (900, 120, {'time_format': '24'}),
                  (400, 160, {'date_format': 'full', 'show_seconds': True}), (200, 90, {'date_format': 'none'})]:
    texts = scale(now, w, h, **cfg)
    fits = True
    for t in texts:
        width = sum(ADV.get(c, 0.52) for c in t['text']) * t['size']
        left = t['x'] - (width / 2 if t['align'] == 'center' else 0)
        fits &= left >= -0.5 and left + width <= w + 0.5 and t['y'] + 0.2 * t['size'] >= -0.5 and t['y'] + 1.15 * t['size'] <= h + 0.5
    check(fits, f'Scale fits a {w}x{h} card with {cfg or "defaults"}')

# 4. Custom date codes.
try:
    import jinja2  # noqa: F401
    run = subprocess.run([sys.executable, '-W', 'ignore', str(ROOT / 'tools/test_custom.py')], cwd=ROOT, capture_output=True, text=True)
    for expected in ["7 | Monday, December 7th, 2026", "'mm/dd/yy' -> '12/07/26'",
                     "'dddd [the] Do [of] MMMM' -> 'Monday the 7th of December'", "'D/M/YY' -> '7/12/26'",
                     "11 | Friday, December 11th, 2026", "23 | Wednesday, December 23rd, 2026"]:
        check(expected in run.stdout, f'custom date {expected}')
except ImportError:
    print('skip  custom date codes (pip install jinja2)')

if failures:
    raise SystemExit(f'{len(failures)} check(s) failed')
print('All checks passed')
