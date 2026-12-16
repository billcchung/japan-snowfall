"""Yuzawa: GALA Yuzawa (JR East) 'TODAY'S CONDITION' strip on gala.co.jp/winter/ (WordPress, server-rendered).
One snow depth and one temperature, no position label and no timestamp. robots.txt allows it.
Other Yuzawa areas (Kagura, Naeba, Ishiuchi) are not used."""
import re

URL = "https://gala.co.jp/winter/"
NAME = "GALA Yuzawa official site"


def _num(s):
    m = re.search(r"-?\d+(?:\.\d+)?", s or "")
    return float(m.group()) if m else None


def fetch(get):
    html = get(URL)
    out = {"url": URL, "source": NAME, "updated": None}
    s = re.search(r'<p class="snow"><span class="item_temp">([^<]*)</span>cm', html)
    t = re.search(r'<p class="degree"><span class="item_temp">([^<]*)</span>', html)
    depth = _num(s.group(1)) if s else None
    temp = _num(t.group(1)) if t else None
    if depth is None and temp is None:
        out["notes"] = "No snow readings found on page (pre-season or layout change)."
        return out
    if depth is not None:
        out["depth"] = {"site": depth}
    if temp is not None:
        out["temp"] = {"site": temp}
    out["notes"] = ("GALA Yuzawa only: one depth (積雪) and one temperature, no position label and no timestamp. "
                    "No new-snow or season-total figure.")
    return out
