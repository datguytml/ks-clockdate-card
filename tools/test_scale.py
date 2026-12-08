"""Runs the Scale drawing for several card sizes and renders the text it
places, at its coordinates, in Roboto, to check the fit and alignment."""
import datetime, json, sys
sys.path.insert(0, 'tools')
from expr_port import Parser, Scope, Locals, evaluate, truthy

tpl = json.load(open('assets/cards/clock.json'))
man = json.load(open('kiosk-satellite-plugin.json'))
defaults = {s['key']: s.get('default') for s in man['dashboard']['cards'][0]['settings']}

def find(x, t):
    if isinstance(x, dict):
        if x.get('type') == t: return x
        for v in x.values():
            r = find(v, t)
            if r: return r
    if isinstance(x, list):
        for v in x:
            r = find(v, t)
            if r: return r
vector = find(tpl, 'vector')

def draw(ops, s, out):
    for op in ops:
        if 'visible' in op and not truthy(evaluate(op['visible'], s)): continue
        if op['type'] == 'repeat':
            for i, it in enumerate(evaluate(op['items'], s)):
                draw(op['ops'], Locals(s, {op['as']: it, 'index': i}), out)
        elif op['type'] == 'text':
            out.append({k: evaluate(op.get(k), s) for k in ('text', 'x', 'y', 'size', 'weight', 'fill', 'align')})
    return out

def run(now, w, h, h24_device=False, **cfg):
    s = Scope(now, {**defaults, 'clock_size': 'scale', **cfg}, h24_device)
    assert truthy(evaluate(vector['visible'], s))
    return draw(vector['ops'], Locals(s, {'box': {'w': w, 'h': h}}), [])

if __name__ == '__main__':
    n = datetime.datetime(2026, 12, 7, 22, 12, 53)
    for args in [((n, 500, 200), dict(show_seconds=True)), ((n, 300, 300), {}), ((n, 900, 120), dict(time_format='24'))]:
        for t in run(*args[0], **args[1]): print({k: (round(v, 1) if isinstance(v, float) else v) for k, v in t.items()})
        print()
