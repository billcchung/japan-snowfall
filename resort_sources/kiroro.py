"""Kiroro: official dashboard. Server-rendered HTML, no CORS header, robots.txt allows it."""
import re

URL = "https://www.kiroro.co.jp/dashboard/"
NAME = "Kiroro Resort official dashboard"


def _num(s):
    m = re.search(r"-?\d+(?:\.\d+)?", s or "")
    return float(m.group()) if m else None


def _row(html, label):
    """The page's course-data table lists Mountain Peak first, then Mountain Base."""
    m = re.search(r"<th>\s*" + re.escape(label) + r"\s*</th>\s*<td>(.*?)</td>\s*<td>(.*?)</td>", html, re.S)
    return {"top": _num(m.group(1)), "base": _num(m.group(2))} if m else None


def fetch(get):
    html = get(URL)
    out = {"url": URL, "source": NAME, "updated": None}
    # "Snowfall(cm)<br>2026/12/16 06:56" is the morning measurement stamp (JST).
    m = re.search(r"Snowfall\(cm\)<br>\s*(\d{4})/(\d{2})/(\d{2})\s+(\d{1,2}):(\d{2})", html)
    if m:
        y, mo, d, h, mi = m.groups()
        out["updated"] = f"{y}-{mo}-{d}T{int(h):02d}:{mi}:00+09:00"
    for key, label in (("depth", "Snow Depth"), ("new24", "Snowfall in last 24 hours"),
                       ("season", "Total snowfall"), ("temp", "Current Temperature")):
        v = _row(html, label)
        if v:
            out[key] = v
    return out
