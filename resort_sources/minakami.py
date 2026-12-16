"""Minakami (Tenjindaira): Mt.T by Hoshino Resorts (Tanigawadake Joch) conditions page. WordPress, server-rendered,
robots.txt allows it. One temperature + one snow-depth reading + 'overnight depth change', stamped 'Dec 16 3:23pm updated'.
(Houdaigi's own site houdaigi.com publishes no snow numbers.)"""
import re

URL = "https://tanigawadake-joch.com/mt-t/conditions/"
NAME = "Mt.T (Tanigawadake Tenjindaira) by Hoshino Resorts official site"

_MON = {m: i + 1 for i, m in enumerate("Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split())}


def _num(s):
    m = re.search(r"-?\d+(?:\.\d+)?", s or "")
    return float(m.group()) if m else None


def _item(html, en):
    m = re.search(r'<div class="ttl">' + en + r'<span>[^<]*</span></div>\s*<div class="number">([^<]*)<span>', html)
    return _num(m.group(1)) if m else None


def fetch(get):
    html = get(URL)
    out = {"url": URL, "source": NAME, "updated": None}
    d = re.search(r'conditions-status__date">\s*([A-Z][a-z]{2})\s+(\d{1,2})\s+(\d{4})', html)
    t = re.search(r'conditions-status__week">\s*[A-Z][a-z]{2}\s+\d{1,2}\s+(\d{1,2}):(\d{2})\s*([ap]m)', html, re.I)
    if d and t and d.group(1) in _MON:
        h = int(t.group(1)) % 12 + (12 if t.group(3).lower() == "pm" else 0)
        out["updated"] = "%s-%02d-%02dT%02d:%s:00+09:00" % (d.group(3), _MON[d.group(1)], int(d.group(2)), h, t.group(2))
    snow, temp, diff = _item(html, "Snowfall"), _item(html, "Temperature"), _item(html, "Overnight")
    if snow is None and temp is None:
        out["notes"] = "No readings found on page (pre-season or layout change)."
        return out
    notes = []
    if snow is not None:
        out["depth"] = {"site": snow}
        notes.append("Single depth figure (積雪), gauge position/elevation not stated; resort highest point 1,502 m")
    if temp is not None:
        out["temp"] = {"site": temp}
    if diff is not None:
        notes.append("'前日との積雪差' (overnight change in depth vs previous day) is %g cm; it is a depth difference, not new24" % diff)
    out["notes"] = "; ".join(notes) + "."
    return out
