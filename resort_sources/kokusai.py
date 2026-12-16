"""Sapporo Kokusai: official home page 'INFORMATION' (営業案内) block. Server-rendered HTML, no CORS header."""
import re

URL = "https://www.sapporo-kokusai.jp/"
NAME = "Sapporo Kokusai Ski Resort official site"


def _num(s):
    m = re.search(r"-?\d+(?:\.\d+)?", s or "")
    return float(m.group()) if m else None


def _clean(n):
    return int(n) if n is not None and n == int(n) else n


def fetch(get):
    html = get(URL)
    # Commented-out blocks (an old footer widget carries stale numbers) must be ignored.
    html = re.sub(r"<!--.*?-->", "", html, flags=re.S)
    out = {"url": URL, "source": NAME, "updated": None}
    m = re.search(r'class="size4 datetime"\s*>\s*(\d{4})年(\d{1,2})月(\d{1,2})日(\d{1,2})時', html)
    if m:
        y, mo, d, h = (int(x) for x in m.groups())
        out["updated"] = "%04d-%02d-%02dT%02d:00:00+09:00" % (y, mo, d, h)
    # Each tile: <p class="realtime__text_count">VALUE<span>unit</span></p> ... <p>EN</p><p>JP label</p>
    vals = {}
    for m in re.finditer(
            r'<p class="realtime__text_count">\s*([^<]*)<span[^>]*>[^<]*</span>\s*</p>.*?<p>[^<]*</p>\s*<p>([^<]+)</p>',
            html, re.S):
        v = _num(m.group(1))
        if v is not None:
            vals[m.group(2).strip()] = _clean(v)
    notes = []
    if vals.get("山頂積雪") is not None:
        out["depth"] = {"top": vals["山頂積雪"]}
    if vals.get("気温") is not None:
        out["temp"] = {"site": vals["気温"]}
        notes.append("temperature figure carries no position label (key: site)")
    if vals.get("昨晩からの降雪") is not None:
        notes.append("snowfall since last night: %s cm (not a strict 24 h figure)" % vals["昨晩からの降雪"])
    st = re.search(r'<p class="size3[^"]*">\s*([^<]+?)\s*</p>', html)
    if st:
        notes.append("today's status: " + st.group(1))
    if "depth" in out:
        notes.insert(0, "depth is the summit figure (山頂積雪) only")
    else:
        notes.insert(0, "no snow numbers published yet")
    out["notes"] = "; ".join(notes)
    return out
