"""Kamui Ski Links: official 'today's slope' page (Next.js, server-rendered). No CORS header; robots.txt
allows everything except /api/."""
import re

URL = "https://www.kamui-skilinks.com/today/"
NAME = "Kamui Ski Links official 'Today's slope' page"


def _num(s):
    m = re.search(r"-?\d+(?:\.\d+)?", s or "")
    return float(m.group()) if m else None


def _metric(html, label):
    m = re.search(r"<dt>\s*" + re.escape(label) + r"\s*</dt>\s*<dd[^>]*>(.*?)</dd>", html, re.S)
    if not m:
        return None
    f = re.search(r'metric-figure">([^<]*)<', m.group(1))
    return _num(f.group(1)) if f else None


def fetch(get):
    html = get(URL)
    out = {"url": URL, "source": NAME, "updated": None}
    m = re.search(r"(\d{4})\.(\d{2})\.(\d{2})\s+(\d{1,2}):(\d{2})\s*更新", html)
    if m:
        y, mo, d, h, mi = m.groups()
        out["updated"] = "%s-%s-%sT%02d:%s:00+09:00" % (y, mo, d, int(h), mi)
    depth = _metric(html, "積雪")
    temp = _metric(html, "気温")
    if depth is not None:
        out["depth"] = {"site": depth}
    if temp is not None:
        out["temp"] = {"site": temp}
    notes = ("Single depth/temperature under '山の状況' (mountain conditions); the page does not say at which "
             "elevation, so filed under site. Updated each morning (~07:20); no new-snow or season figure published.")
    if depth is None:
        notes = "No snow depth shown on the page yet (pre-season or closed). " + notes
    out["notes"] = notes
    return out
