import json, re, datetime, jinja2
tpl = json.load(open('assets/cards/clock.json'))
def find(x):
    if isinstance(x, dict):
        for v in x.values():
            r = find(v)
            if r: return r
    if isinstance(x, list):
        for v in x:
            r = find(v)
            if r: return r
    if isinstance(x, str) and x.startswith('{%'): return x
custom = find(tpl)
env = jinja2.Environment(extensions=['jinja2.ext.loopcontrols'])
env.filters['regex_findall'] = lambda v, find='', ignorecase=False: re.findall(find, v, re.I if ignorecase else 0)
t = env.from_string(custom)
for day in (1, 2, 3, 7, 11, 12, 13, 21, 22, 23, 31):
    d = datetime.datetime(2026, 12 if day != 31 else 1, day, 22, 12, 53)
    print(day, '|', t.render(now=lambda: d, config={'date_custom': 'dddd, MMMM Do, yyyy'}))
d = datetime.datetime(2026, 12, 7, 22, 12)
for f in ['mm/dd/yy', 'MM/dd/yyyy', 'dd.MM.yyyy', 'ddd, MMM d', 'dddd [the] Do [of] MMMM', 'yyyy-mm-dd', 'D/M/YY', '']:
    print(repr(f), '->', repr(t.render(now=lambda: d, config={'date_custom': f})))
