"""Hakkoda Ropeway: official site top page, 'Summit Weather Conditions' block (hand-updated, WordPress).
Server-rendered HTML, no CORS header, robots.txt allows it."""
import re

URL = "https://hakkoda-ropeway.jp/"
NAME = "Hakkoda Ropeway official summit weather"

_NUM = r"-?\d+(?:\.\d+)?"


def _num(s):
    m = re.search(_NUM, s or "")
    return float(m.group()) if m else None


def _cell(html, label):
    """Second <td> of the table row whose first cell starts with `label` (e.g. 積雪)."""
    m = re.search(r"<tr><td>\s*" + re.escape(label) + r".*?</td>\s*<td>(.*?)</td>", html, re.S)
    return m.group(1) if m else None


def fetch(get):
    html = get(URL)
    out = {"url": URL, "source": NAME, "updated": None}
    m = re.search(r"(\d{4})\.(\d{1,2})\.(\d{1,2})[^<]{0,12}?(\d{1,2}):(\d{2})\s*現在", html)
    if m:
        y, mo, d, h, mi = (int(x) for x in m.groups())
        out["updated"] = "%04d-%02d-%02dT%02d:%02d:00+09:00" % (y, mo, d, h, mi)
    i = html.find("Summit Weather Conditions")
    if i < 0:
        out["notes"] = "Summit weather block not found on page"
        return out
    block = html[i:i + 4000]
    weather = _cell(block, "天候")
    snow = _cell(block, "積雪")
    fall = _cell(block, "降雪")
    notes = ["Summit (山頂) weather block, updated by hand a few times a day; temp.base is the ropeway base station (山麓)"]
    if weather is not None:
        parts = re.split(r"山麓", weather, maxsplit=1)
        out["temp"] = {"top": _num(parts[0].replace("ｰ", "-").replace("−", "-")),
                       "base": _num(parts[1]) if len(parts) > 1 else None}
    if snow is not None:
        out["depth"] = {"top": _num(snow)}
    if fall is not None:
        out["new24"] = {"top": _num(fall)}
        notes.append("snowfall period is not stated by the page")
    if out.get("depth", {}).get("top") is None:
        notes.append("snow depth shown as blank ('- cm') at this time")
    out["notes"] = "; ".join(notes)
    return out
