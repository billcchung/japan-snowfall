"""Nayoro Piyashiri: official lift-condition page (WordPress, server-rendered), Nayoro Fukko Kosha.
No CORS header; no robots.txt (404)."""
import re

URL = "https://www.nayoro.co.jp/piyashiri/liftcondition/"
NAME = "Nayoro Piyashiri ski area official lift-condition page"


def _num(s):
    m = re.search(r"-?\d+(?:\.\d+)?", s or "")
    return float(m.group()) if m else None


def fetch(get):
    html = get(URL)
    out = {"url": URL, "source": NAME, "updated": None}
    m = re.search(r"WETHER &(?:amp;)? SNOW INFO.*?(\d{4})-(\d{2})-(\d{2})\s+(\d{1,2}):(\d{2})\s*現在", html, re.S)
    if m:
        y, mo, d, h, mi = m.groups()
        out["updated"] = "%s-%s-%sT%02d:%s:00+09:00" % (y, mo, d, int(h), mi)
    # first (desktop) table: 天気 | 気温 | 積雪量 | コメント cells
    row = re.search(r'<td class="w10">.*?</td>\s*<td class="w10">(.*?)</td>\s*<td class="w10">(.*?)</td>', html, re.S)
    temp = depth = None
    if row:
        temp, depth = _num(row.group(1)), _num(row.group(2))
    if depth is not None:
        out["depth"] = {"site": depth}
    if temp is not None:
        out["temp"] = {"site": temp}
    notes = "Single temperature/snow-depth reading, no elevation stated, filed under site."
    if depth is None:
        notes = ("Snow depth (積雪量) cell is blank on the page (observed 2026-12-16 while lifts were running); "
                 "only temperature is published at the moment. ") + notes
    out["notes"] = notes
    return out
