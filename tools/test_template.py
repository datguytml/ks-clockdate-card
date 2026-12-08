import datetime, json, sys
sys.path.insert(0, 'tools')
from expr_port import Parser, Scope, evaluate, truthy

tpl = json.load(open('assets/cards/clock.json'))
man = json.load(open('kiosk-satellite-plugin.json'))
settings = man['dashboard']['cards'][0]['settings']
defaults = {s['key']: s.get('default') for s in settings}

# 1. Every expression parses, within the length limit.
longest = 0
def walk(x):
    global longest
    if isinstance(x, dict):
        for v in x.values(): walk(v)
    elif isinstance(x, list):
        for v in x: walk(v)
    elif isinstance(x, str) and x.startswith('='):
        Parser(x[1:]).parse(); longest = max(longest, len(x) - 1)
walk(tpl)
print('all expressions parse; longest', longest, 'chars (limit 2000)\n')

# 2. A text "render": visible text blocks and their values.
def render(block, s, out):
    if 'visible' in block and not truthy(evaluate(block['visible'], s)):
        return
    if block['type'] == 'text':
        raw = block['text']
        if isinstance(raw, str) and not raw.startswith('=') and '{%' in raw:
            out.append(('HA-TEMPLATE', None)); return
        out.append((evaluate(raw, s), round(evaluate(block.get('size'), s) or 0, 1)))
    for c in block.get('children', []): render(c, s, out)
    if 'child' in block: render(block['child'], s, out)

def show(label, now, h24_device=False, **cfg):
    s = Scope(now, {**defaults, **cfg}, h24_device)
    out = []; render(tpl, s, out)
    bg = evaluate(tpl['fill'], s)
    print(f'{label:44}', ' | '.join(f'{t!r}@{z}' for t, z in out), f'  [bg {bg}, ticks/sec={s.read_second}]')

n = datetime.datetime(2026, 12, 7, 22, 12, 53)
show('defaults (device 12h)', n)
show('seconds on, large', n, show_seconds=True, clock_size='large')
show('seconds on, 24h forced', n, show_seconds=True, time_format='24')
show('24h forced, no seconds', n, time_format='24')
show('device 24h, auto', n, h24_device=True, show_seconds=True)
show('device 24h, forced 12', n, h24_device=True, time_format='12')
show('morning 9:05:07 am, small', datetime.datetime(2026, 1, 1, 9, 5, 7), show_seconds=True, clock_size='small')
show('midnight 12:00 am', datetime.datetime(2026, 1, 1, 0, 0, 0))
show('transparent + title', n, transparent=True, title='Kitchen')
print()
for f in ['none','month_ordinal','weekday_ordinal','full','long','medium','short_weekday','us_short','us','eu','iso','locale_long','locale_short','custom']:
    for d in (1, 2, 3, 11, 22, 31):
        pass
    show(f'date_format={f}', n, date_format=f)
print()
for d in (1, 2, 3, 4, 11, 12, 13, 21, 22, 23, 31):
    show(f'ordinal day {d}', datetime.datetime(2026, 12 if d < 31 else 1, d, 8, 0), date_format='month_ordinal')
