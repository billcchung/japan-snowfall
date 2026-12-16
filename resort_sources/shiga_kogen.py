"""Shiga Kogen: Shiga Kogen Tourism Association official lift-status page (lift_information).
Server-rendered HTML, per-ski-area weather / temperature / snow depth, no CORS header, robots.txt allows it.
Hand-entered by the individual ski areas, no timestamp on the page."""
import re

URL = "https://www.shigakogen.gr.jp/lift_information"
NAME = "Shiga Kogen Tourism Association official site (lift/snow status of 18 ski areas)"
# The 18 areas are separate ski areas, not elevations: headline area = Yokoteyama (highest, 2307 m per the area page) as "site".
_HEAD = "横手山スキー場"


def _num(s):
    m = re.search(r"-?\d+(?:\.\d+)?", s or "")
    return float(m.group()) if m else None


def fetch(get):
    html = get(URL)
    out = {"url": URL, "source": NAME, "updated": None}
    rows = {}
    for m in re.finditer(r'p-sakudo-status-resort__name">(.*?)</h3>.*?<dt>天気</dt><dd>(.*?)</dd></dl>'
                         r'<dl><dt>気温</dt><dd>(.*?)</dd></dl><dl><dt>積雪</dt><dd>(.*?)</dd>', html, re.S):
        name, _w, t, d = (x.strip() for x in m.groups())
        rows.setdefault(name, (_num(t), _num(d)))
    if not rows:
        out["notes"] = "No ski-area status blocks found (page layout changed)."
        return out
    t, d = rows.get(_HEAD, (None, None))
    if d is not None:
        out["depth"] = {"site": d}
    if t is not None:
        out["temp"] = {"site": t}
    others = "; ".join("%s %s%s" % (n.replace("スキー場", ""), "-" if v[1] is None else "%gcm" % v[1],
                                    "" if v[0] is None else " %g C" % v[0])
                       for n, v in rows.items() if n != _HEAD and (v[1] is not None or v[0] is not None))
    out["notes"] = ("Resort-wide page lists 18 separate ski areas with hand-entered depth/temp and no timestamp. "
                    "Headline site = Yokoteyama (summit 2307 m, from the area page). A blank cell means the area has not reported yet. "
                    "Other areas reporting: " + (others or "none") + ".")
    return out
