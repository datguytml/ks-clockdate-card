"""Generates the Clock & Date Card plugin's manifest and card template.

The template's expressions repeat a few pieces (24h test, font size, ordinal
suffix), since the SDK's expression language has no variables. Building them
here keeps the JSON correct and readable to maintain.
"""
import json
import pathlib
import sys

OUT = pathlib.Path(sys.argv[1])

# ── Shared expression pieces ──────────────────────────────────────────
# 24-hour clock: forced by the setting, else the device's own format.
# time(now) is "HH:mm" (5 chars) on a 24h device, "h:mm a" (7+) on 12h.
H24 = ("(config.time_format == '24' || "
       "(config.time_format != '12' && len(time(now)) <= 5))")

# Time font, as the built-in Digital clock card sizes it.
T = ("(size.title * (config.clock_size == 'small' ? 1.6 : "
     "(config.clock_size == 'large' ? 3.8 : 2.6)))")

SFX = ("((now.day >= 11 && now.day <= 13) ? 'th' : "
       "(now.day % 10 == 1 ? 'st' : (now.day % 10 == 2 ? 'nd' : "
       "(now.day % 10 == 3 ? 'rd' : 'th'))))")

# (value, label, Dart DateFormat pattern or None when built by hand)
PRESETS = [
    ("none", "None", None),
    ("month_ordinal", "December 7th, 2026", None),
    ("weekday_ordinal", "Monday, December 7th", None),
    ("full", "Monday, December 7, 2026", "EEEE, MMMM d, y"),
    ("long", "December 7, 2026", "MMMM d, y"),
    ("medium", "Dec 7, 2026", "MMM d, y"),
    ("short_weekday", "Mon, Dec 7", "EEE, MMM d"),
    ("us_short", "12/07/26 (mm/dd/yy)", "MM/dd/yy"),
    ("us", "12/07/2026 (mm/dd/yyyy)", "MM/dd/yyyy"),
    ("eu", "07/12/2026 (dd/mm/yyyy)", "dd/MM/yyyy"),
    ("iso", "2026-12-07 (yyyy-mm-dd)", "yyyy-MM-dd"),
    ("locale_long", "Long, in the kiosk's language", "yMMMMEEEEd"),
    ("locale_short", "Short, in the kiosk's language", "yMd"),
    ("custom", "Custom codes", None),
]

pattern = "'yMMMd'"
for value, _, pat in reversed(PRESETS):
    if pat:
        pattern = f"(config.date_format == '{value}' ? '{pat}' : {pattern})"

DATE = (
    "=config.date_format == 'month_ordinal' ? "
    f"(date(now, 'MMMM') + ' ' + str(now.day) + {SFX} + ', ' + str(now.year)) : "
    "(config.date_format == 'weekday_ordinal' ? "
    f"(date(now, 'EEEE, MMMM') + ' ' + str(now.day) + {SFX}) : "
    f"date(now, {pattern}))"
)

# Custom codes, rendered by Home Assistant's template engine (it has the
# regex tools the card's own expressions lack). Tokens, case as moment.js
# and .NET use them, with m/M both meaning month since there is no time:
#   dddd Monday  ddd Mon  dd/DD 07  d/D 7  Do 7th
#   MMMM December  MMM Dec  MM 12  M 12   yyyy 2026  yy 26   [text] literal
CUSTOM = (
    "{%- set f = config.date_custom | default('', true) | string -%}"
    "{%- set t = now() -%}{%- set n = t.day -%}"
    "{%- set sfx = 'th' if 11 <= n <= 13 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th') -%}"
    "{%- set m = {"
    "'dddd': t.strftime('%A'), 'ddd': t.strftime('%a'), 'Do': n ~ sfx, "
    "'DD': t.strftime('%d'), 'dd': t.strftime('%d'), 'D': n | string, 'd': n | string, "
    "'MMMM': t.strftime('%B'), 'MMM': t.strftime('%b'), 'MM': t.strftime('%m'), "
    "'M': t.month | string, 'YYYY': t.year | string, 'YY': t.strftime('%y')} -%}"
    "{%- set ns = namespace(out='') -%}"
    "{%- for k in f | regex_findall('[\\\\x5b][^]]*[]]|dddd|ddd|Do|DD|dd|D|d|"
    "[Mm]{4}|[Mm]{3}|[Mm]{2}|[Mm]|[Yy]{4}|[Yy]{2}|.') -%}"
    "{%- set key = k if k[0] in 'dD' else k | upper -%}"
    "{%- if k | length > 1 and k[0] == '[' and k[-1] == ']' -%}"
    "{%- set ns.out = ns.out ~ k[1:-1] -%}"
    "{%- else -%}{%- set ns.out = ns.out ~ m.get(key, k) -%}{%- endif -%}"
    "{%- endfor -%}{{ ns.out }}"
)

SIDE = f"({T} * 0.42)"  # seconds and am/pm, each

# Seconds and am/pm: the text color, slightly see-through, seconds more so.
AMPM_COLOR = "=alpha(skin.text, 0.75)"
SEC_COLOR = "=alpha(skin.text, 0.55)"

TIME = f"date(now, {H24} ? 'HH:mm' : 'h:mm')"
PRESET = "config.date_format != 'none' && config.date_format != 'custom'"
CUSTOM_ON = "config.date_format == 'custom' && len(config.date_custom ?? '') > 0"

# ── Scale: a drawing sized to the card ─────────────────────────────────
# Text in a drawing can be any size, and the drawing knows its own size
# (box.w, box.h). The clock's width is estimated from Roboto's semibold
# advances, in units of the time's font size: digits 0.571 (all equal),
# colon 0.273, "am"/"pm" 1.43. Each is rounded up a little for safety, and
# the date allows 0.55 per character at 0.26 of the time's size.
# Vertical: cap height 0.711, painter top to cap top 0.217, to baseline 0.928.
DIGIT, COLON, AMPM_W, SIDE_K, GAP = 0.575, 0.28, 1.44, 0.42, 0.1
DATE_K, DATE_GAP, CAP, CAP_TOP, BASE = 0.26, 0.24, 0.711, 0.217, 0.928
SEC_W = round(2 * DIGIT * SIDE_K, 4)
AMPM_SIDE_W = round(AMPM_W * SIDE_K, 4)
DATE_CHAR = round(0.55 * DATE_K, 4)
DATE_H = round(DATE_GAP + CAP * DATE_K + 0.2 * DATE_K, 4)

# The repeats below bind values once, since expressions have no variables:
#   k = [time text, preset date text ('' when none), 24 hour, show seconds]
#   m = [time width, time + seconds/am-pm width, content width, content height]
#   g = [font size of the time]
SIDE_EXPR = f"max(k[3] ? {SEC_W} : 0, !k[2] ? {AMPM_SIDE_W} : 0)"
TIME_W = f"((len(k[0]) - 1) * {DIGIT} + {COLON})"
BLOCK_W = f"({TIME_W} + ({SIDE_EXPR} > 0 ? {GAP} + {SIDE_EXPR} : 0))"
SZ = "g[0]"
TX0 = f"((box.w - m[1] * {SZ}) / 2)"   # left of the time, centered
Y0 = f"((box.h - m[3] * {SZ}) / 2)"    # cap top of the time, centered

scale_drawing = {
    "type": "vector",
    "flex": 1,
    # Reading the time here, outside the drawing, keeps the card ticking:
    # each minute, and each second only while seconds show.
    "visible": "=config.clock_size == 'scale' && now.minute >= 0 && "
               "(!config.show_seconds || now.second >= 0)",
    "ops": [{
        "type": "repeat", "as": "k",
        "items": f"=[[{TIME}, ({PRESET}) ? ({DATE[1:]}) : '', {H24}, config.show_seconds]]",
        "ops": [{
            "type": "repeat", "as": "m",
            "items": f"=[[{TIME_W}, {BLOCK_W}, max({BLOCK_W}, len(k[1]) * {DATE_CHAR}), "
                     f"len(k[1]) > 0 ? {CAP + DATE_H} : {CAP}]]",
            "ops": [{
                "type": "repeat", "as": "g",
                "items": "=[[clamp(min(box.w * 0.96 / m[2], box.h * 0.92 / m[3]), 1, 400)]]",
                "ops": [
                    {"type": "text", "text": "=k[0]", "weight": "semibold", "fill": "skin.text",
                     "size": f"={SZ}", "x": f"={TX0}", "y": f"={Y0} - {CAP_TOP} * {SZ}"},
                    {"type": "text", "visible": "=k[3]", "text": "=pad(now.second, 2)",
                     "weight": "semibold", "fill": SEC_COLOR, "size": f"={SIDE_K} * {SZ}",
                     "x": f"={TX0} + (m[0] + {GAP}) * {SZ}",
                     "y": f"={Y0} - {CAP_TOP * SIDE_K} * {SZ}"},
                    {"type": "text", "visible": "=!k[2]", "text": "=lower(date(now, 'a'))",
                     "weight": "semibold", "fill": AMPM_COLOR, "size": f"={SIDE_K} * {SZ}",
                     "x": f"={TX0} + (m[0] + {GAP}) * {SZ}",
                     "y": f"={Y0} + ({CAP} - {round(BASE * SIDE_K, 4)}) * {SZ}"},
                    {"type": "text", "visible": "=len(k[1]) > 0", "text": "=k[1]",
                     "fill": "skin.text", "size": f"={DATE_K} * {SZ}", "align": "center",
                     "x": "=box.w / 2",
                     "y": f"={Y0} + ({CAP + DATE_GAP} - {round(CAP_TOP * DATE_K, 4)}) * {SZ}"},
                ],
            }],
        }],
    }],
}

title_block = {
    "type": "text",
    "visible": "=len(config.title ?? '') > 0",
    "text": "=config.title",
    "size": "=size.state",
    "color": "skin.muted",
    "align": "center",
}

custom_date = lambda size: {
    "type": "text",
    "visible": f"={CUSTOM_ON}",
    "text": CUSTOM,
    "size": size,
    "align": "center",
    "line_height": 1.15,
}

fixed_layout = {
    "type": "column",
    "visible": "=config.clock_size != 'scale'",
    "align": "center",
    "justify": "center",
    "gap": f"=max(2, {T} * 0.04)",
    "children": [
        title_block,
        {
            "type": "row",
            "align": "center",
            "gap": f"={T} * 0.1",
            "children": [
                {
                    "type": "text",
                    "text": f"={TIME}",
                    "size": f"={T}",
                    "weight": "semibold",
                    "line_height": 1,
                    "spacing": f"={T} * -0.02",
                },
                {
                    "type": "column",
                    "visible": f"=config.show_seconds || !{H24}",
                    "align": "start",
                    "gap": 0,
                    "children": [
                        {
                            # Reading now.second only here, while it shows,
                            # so the card ticks each second only then.
                            "type": "text",
                            "visible": "=config.show_seconds",
                            "text": "=pad(now.second, 2)",
                            "size": f"={SIDE}",
                            "weight": "semibold",
                            "color": SEC_COLOR,
                            "line_height": 1,
                        },
                        {
                            # Keeps am/pm on the lower line without seconds.
                            "type": "text",
                            "visible": f"=!config.show_seconds && !{H24}",
                            "text": " ",
                            "size": f"={SIDE}",
                            "line_height": 1,
                        },
                        {
                            "type": "text",
                            "visible": f"=!{H24}",
                            "text": "=lower(date(now, 'a'))",
                            "size": f"={SIDE}",
                            "weight": "semibold",
                            "color": AMPM_COLOR,
                            "line_height": 1,
                        },
                    ],
                },
            ],
        },
        {
            "type": "text",
            "visible": f"={PRESET}",
            "text": DATE,
            "size": f"=max(size.name, {T} * 0.26)",
            "align": "center",
            "line_height": 1.15,
        },
        custom_date(f"=max(size.name, {T} * 0.26)"),
    ],
}

# Scale: the title on top, the drawing taking the rest, and a custom date
# (which Home Assistant renders as text) under it at the medium size.
scale_layout = {
    "type": "column",
    "visible": "=config.clock_size == 'scale'",
    "fill": True,
    "align": "stretch",
    "gap": 2,
    "children": [
        title_block,
        scale_drawing,
        custom_date("=max(size.name, size.title * 0.676)"),
    ],
}

template = {
    "type": "box",
    "shell": False,
    "align": "center",
    "padding": "=size.inset",
    "radius": "=size.radius",
    "clip": True,
    "fill": "=config.transparent ? 'rgba(0, 0, 0, 0)' : skin.card",
    "border": "=config.transparent ? null : skin.border",
    "border_width": 1,
    # Only one of the two layouts shows. A stack fills the card, so the
    # Scale drawing gets the whole card and the fixed sizes center in it.
    "child": {"type": "stack", "children": [fixed_layout, scale_layout]},
}

manifest = {
    "schemaVersion": 1,
    "apiVersion": 1,
    "id": "ks-clockdate-card",
    "name": "Clock & Date Card",
    "version": "1.0.0",
    "minAndroidSdk": 24,
    "minAppVersion": "2026.12.3",
    "description": (
        "A native dashboard clock in the style of Home Assistant's Clock card: "
        "large hours and minutes with seconds and am/pm stacked beside them, "
        "and the date in the format you choose. No code."
    ),
    "author": "datguytml",
    "license": "MIT",
    "icon": "icon.png",
    "capabilities": ["dashboard.card"],
    "settings": [],
    "dashboard": {
        "cards": [
            {
                "key": "clock",
                "name": "Clock",
                "description": "Time with stacked seconds and am/pm, and the date in a format you pick.",
                "icon": "mdi:clock-digital",
                "group": "information",
                "template": "cards/clock.json",
                "size": {"columns": 6, "rows": 2},
                "settings": [
                    {"key": "title", "type": "text", "name": "Title", "placeholder": "None"},
                    {
                        "key": "clock_size", "type": "select", "name": "Clock size",
                        "options": [
                            {"value": "small", "label": "Small"},
                            {"value": "medium", "label": "Medium"},
                            {"value": "large", "label": "Large"},
                            {"value": "scale", "label": "Scale (fit the card)"},
                        ],
                        "default": "medium",
                    },
                    {
                        "key": "time_format", "type": "select", "name": "Time format",
                        "options": [
                            {"value": "auto", "label": "Device setting"},
                            {"value": "12", "label": "12 hour"},
                            {"value": "24", "label": "24 hour"},
                        ],
                        "default": "auto",
                    },
                    {"key": "show_seconds", "type": "switch", "name": "Show seconds", "default": False},
                    {
                        "key": "date_format", "type": "select", "name": "Date format",
                        "options": [{"value": v, "label": l} for v, l, _ in PRESETS],
                        "default": "month_ordinal",
                    },
                    {
                        "key": "date_custom", "type": "text", "name": "Custom date format",
                        "placeholder": "dddd, MMMM Do, yyyy",
                        "default": "dddd, MMMM Do, yyyy",
                    },
                    {"key": "transparent", "type": "switch", "name": "Transparent background", "default": False},
                ],
            }
        ]
    },
}

(OUT / "assets" / "cards").mkdir(parents=True, exist_ok=True)
(OUT / "assets" / "cards" / "clock.json").write_text(json.dumps(template, indent=2) + "\n")
(OUT / "kiosk-satellite-plugin.json").write_text(json.dumps(manifest, indent=2) + "\n")

# The app's manifest limits (PluginManifest.kt).
card = manifest["dashboard"]["cards"][0]
assert len(card["name"]) <= 40 and len(card["description"]) <= 120
assert len(card["settings"]) <= 24
for s in card["settings"]:
    assert len(s["name"]) <= 40 and len(s.get("placeholder", "x")) <= 120, s
    for o in s.get("options", []):
        assert len(o["label"]) <= 40 and len(o["value"]) <= 64, o
    assert len(s.get("options", [])) <= 24
assert len(json.dumps(template)) <= 65536
print("template bytes:", len(json.dumps(template)))
