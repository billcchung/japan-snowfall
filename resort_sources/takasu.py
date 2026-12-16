"""Takasu / Dynaland: Dynaland official 'latest slope information' page (server-rendered PHP/HTML).
Gives ONE snow-depth number (no elevation), temperature, weather, snow type and a 'YYYY-MM-DD AMh:mm' stamp.
robots.txt allows /condition/. (The sister Takasu Snow Park page www.takasu.gr.jp/condition/ has the same layout but
was blank and stamped 2026-12-10 pre-season, so it is not used.)"""
import re

URL = "https://www.dynaland.co.jp/condition/"
NAME = "Dynaland official site (最新ゲレンデ情報)"


def _num(s):
    m = re.search(r"-?\d+(?:\.\d+)?", s or "")
    return float(m.group()) if m else None


def fetch(get):
    html = get(URL)
    out = {"url": URL, "source": NAME, "updated": None}
    m = re.search(r'<time class="en">\s*(\d{4})-(\d{2})-(\d{2})\s*(AM|PM)?\s*(\d{1,2}):(\d{2})', html)
    if m:
        y, mo, d, ap, h, mi = m.groups()
        h = int(h)
        if ap == "PM" and h < 12:
            h += 12
        out["updated"] = "%s-%s-%sT%02d:%s:00+09:00" % (y, mo, d, h, mi)
    s = re.search(r'<li class="snow">.*?</figure>\s*([^<]*)<span>\s*cm', html, re.S)
    t = re.search(r'<li class="temperature">.*?</figure>\s*([^<]*)<span>', html, re.S)
    q = re.search(r'<li class="quality">.*?</figure>\s*([^<]*)<span>', html, re.S)
    depth = _num(s.group(1)) if s else None
    temp = _num(t.group(1)) if t else None
    notes = []
    if depth is None:
        notes.append("No snow depth published yet (pre-season or blank).")
    else:
        out["depth"] = {"site": depth}
        notes.append("Single depth figure, measurement position not stated")
    if temp is not None:
        out["temp"] = {"site": temp}
    if q and q.group(1).strip():
        notes.append("snow quality: " + q.group(1).strip())
    out["notes"] = "; ".join(notes) + ". Updated daily around 07:00."
    return out
