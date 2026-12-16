"""Ani (Moriyoshizan Ani Ski Resort): official top page weather box. Server-rendered HTML (the date
beside it is filled by JS, so no timestamp), no CORS header, robots.txt allows it."""
import re

URL = "https://www.aniski.jp/"
NAME = "Moriyoshizan Ani Ski Resort official site"


def _num(s):
    m = re.search(r"-?\d+(?:\.\d+)?", s or "")
    return float(m.group()) if m else None


def _big(html, label):
    m = re.search(re.escape(label) + r'\s*<span class="big2">(.*?)</span>', html, re.S)
    return _num(m.group(1)) if m else None


def fetch(get):
    html = get(URL)
    out = {"url": URL, "source": NAME, "updated": None}
    if 'class="big2"' not in html:
        out["notes"] = "Weather box not found on page"
        return out
    out["temp"] = {"base": _big(html, "山麓気温"), "top": _big(html, "山頂気温")}
    out["depth"] = {"site": _big(html, "積雪")}
    out["notes"] = ("Page states figures are as of about 08:00 daily (no timestamp shown); single 積雪 value "
                    "with no stated position (key 'site'); no new-snow or season figures published")
    return out
