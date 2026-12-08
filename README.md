<p align="center">
  <img src="assets/icon.png" alt="" width="96" />
</p>

<h1 align="center">Clock &amp; Date Card</h1>

<p align="center">
  A clock card for Kiosk Satellite's native dashboards, in the style of Home Assistant's Clock card.
</p>

![Three Clock & Date cards: a large one with seconds and pm stacked beside 10:12 above "December 7th, 2026", and two smaller ones](docs/images/preview.png)

The hours and minutes are large, with the seconds and am/pm stacked in a column beside them and the date underneath. You choose the size, including one that scales the clock to fit the card, as well as 12- or 24-hour time and the date format, from presets or your own codes such as `mm/dd/yy` or `dddd, MMMM Do, yyyy`.

This plugin has no code. It is a card template the Kiosk Satellite app draws itself, and it needs **Kiosk Satellite 2026.12.3** or later.

This plugin was made by Claude, with little code verification, but has been tested. Install at your own risk.

## Installation

### Community Plugins (Recommended)

Clock & Date Card is listed in [Community Plugins](https://kiosksatellite.com/plugins/). Use the button below to open it in your Kiosk Satellite and install it.

[![Install in Kiosk Satellite](https://kiosksatellite.com/img/badges/plugin-add.svg)](https://kiosksatellite.com/redirect/plugin/?repository=datguytml/ks-clockdate-card)

Or search for `Clock & Date Card` in **Settings > Plugin Manager > Browse plugins** in Kiosk Satellite.

### Manual

1. Open **Settings > Plugin Manager** in Kiosk Satellite and turn on **Enable Plugins**.
2. Choose **Add plugin**, paste `https://github.com/datguytml/ks-clockdate-card` and choose **Preview**.
3. Review the plugin and choose **Trust and install**.

## Adding the card

Turn the plugin on, then open a native dashboard in the editor. **Clock** is listed under **Add card**, in the **Information** group.

## Settings

| Setting | What it does |
| --- | --- |
| Title | Optional text above the clock. |
| Clock size | **Small**, **Medium** (the default) or **Large** use the same sizes as the built-in Digital clock card and follow the dashboard's UI scale. **Scale (fit the card)** makes the clock as large as the card's width and rows allow. See [Scale](#scale). |
| Time format | **Device setting** (the default), **12 hour** or **24 hour**. There is no am/pm in 24-hour time. |
| Show seconds | Shows the seconds above am/pm. The card redraws every second only while this is on, and otherwise once a minute. |
| Date format | **None**, one of the [presets](#date-presets), or **Custom codes**. |
| Custom date format | Your own [codes](#custom-codes), used when Date format is **Custom codes**. |
| Transparent background | Draws the clock without a card behind it. |

The card also has the Actions, Visibility and Sizing settings that every card has.

Seconds and am/pm use the skin's text color, partly see-through: am/pm at 75% and seconds at 55%. That way they look right on light and dark themes.

### Date presets

The kiosk formats these itself, so they keep working while Home Assistant is unreachable.

| Preset | As codes |
| --- | --- |
| December 7th, 2026 (default) | `MMMM Do, yyyy` |
| Monday, December 7th | `dddd, MMMM Do` |
| Monday, December 7, 2026 | `dddd, MMMM d, yyyy` |
| December 7, 2026 | `MMMM d, yyyy` |
| Dec 7, 2026 | `MMM d, yyyy` |
| Mon, Dec 7 | `ddd, MMM d` |
| 12/07/26 | `mm/dd/yy` |
| 12/07/2026 | `mm/dd/yyyy` |
| 07/12/2026 | `dd/mm/yyyy` |
| 2026-12-07 | `yyyy-mm-dd` |
| Long, in the kiosk's language | A full date in the app's language |
| Short, in the kiosk's language | A numeric date in the app's language |

### Custom codes

| Code | Shows | Code | Shows |
| --- | --- | --- | --- |
| `dddd` | Monday | `MMMM` | December |
| `ddd` | Mon | `MMM` | Dec |
| `dd` or `DD` | 07 | `MM` or `mm` | 12 |
| `d` or `D` | 7 | `M` or `m` | 12 |
| `Do` | 7th | `yyyy` | 2026 |
| `[text]` | text, as written | `yy` | 26 |

Month codes work in either case, because a date has no minutes. Any other character is shown as it is. Put words in square brackets so that their letters aren't read as codes. For example, `dddd [the] Do [of] MMMM` shows *Monday the 7th of December*.

Home Assistant's template engine turns custom codes into a date, because a card's own expressions can't take a typed format apart. As a result, a custom date:

- uses Home Assistant's time zone, and English day and month names;
- updates once a minute;
- needs Home Assistant to be reachable. For a date that always shows, even offline, pick a preset.

## Scale

**Scale (fit the card)** draws the clock as large as the card's width and rows allow, then centers it in the space left over. A wide, short card is limited by its height, and a narrow card by its width. Change the card's size under **Sizing** to make the clock bigger or smaller.

The card can't measure text, so it estimates the clock's width from the Roboto font, Android's default, and leaves a small margin. On a skin with a much wider font, the clock may come close to the card's edges. A preset date scales with the clock. A custom date is text from Home Assistant, so it stays at the Medium date size under the scaled clock.

## Background

When **Transparent background** is off, the card draws its own background in the skin's card color, border and corner radius. A card can't switch the app's own card background on and off from a setting, so the card draws it itself. On the **Glass** skin, and on plugin skins with their own card material, the card is a plain tinted card instead of frosted glass or the skin's texture. Turn on Transparent background to place the clock straight on the dashboard.

## Data

The plugin sends nothing anywhere. It reads the time from the kiosk. Only for **Custom codes** does it ask Home Assistant, over the kiosk's existing connection, to render the date template.

## Development

The card's JSON is generated, so edit `tools/generate.py` rather than `assets/cards/clock.json` or the manifest. The generator explains how the card is built, and why.

```sh
python3 tools/generate.py .    # writes kiosk-satellite-plugin.json and assets/cards/clock.json
pip install jinja2             # for the custom date checks
python3 tools/test.py          # checks the generated files, every expression, Scale fit and custom codes
python3 tools/build.py         # writes dist/ks-clockdate-card-<version>.zip
```

`tools/expr_port.py` is a Python port of Kiosk Satellite's template expression language, which the checks run the card's expressions through. To try a build on a kiosk, use **Plugin Manager > Developer Tools > Install from ZIP**.

### Releasing

Tag a commit and publish a GitHub release, such as `v1.0.1`. The Release workflow tests and builds the plugin with the tag's version, then attaches the ZIP, its checksum and the manifest to the release. Kiosk Satellite only accepts files uploaded by GitHub Actions, so don't attach them by hand.

## License

[MIT](LICENSE). Kiosk Satellite has its own license. This plugin is a community project and is not affiliated with Kiosk Satellite or Home Assistant.
