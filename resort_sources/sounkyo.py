"""Sounkyo / Daisetsuzan Kurodake ropeway & ski area (Rinyu Kanko): official top page, server-rendered.
'本日の運行状況' box + 季節情報 (snow depth). No CORS header; robots.txt does not cover /kurodake/."""
import re

URL = "https://www.rinyu.co.jp/kurodake/"
NAME = "Daisetsuzan Sounkyo Kurodake Ropeway (Rinyu Kanko) official site"


def _num(s):
    m = re.search(r"-?\d+(?:\.\d+)?", s or "")
    return float(m.group()) if m else None


def fetch(get):
    html = get(URL)
    out = {"url": URL, "source": NAME, "updated": None}
    # Seasonal-info stamp "2026/12/16 7時現在" is the reading time; fall back to the "7:00更新" header.
    m = re.search(r"(\d{4})/(\d{1,2})/(\d{1,2})\s*(\d{1,2})時現在", html)
    if m:
        y, mo, d, h = m.groups()
        out["updated"] = "%s-%02d-%02dT%02d:00:00+09:00" % (y, int(mo), int(d), int(h))
    else:
        m = re.search(r"(\d{4})年(\d{1,2})月(\d{1,2})日.*?(\d{1,2}):(\d{2})更新", html, re.S)
        if m:
            y, mo, d, h, mi = m.groups()
            out["updated"] = "%s-%02d-%02dT%02d:%s:00+09:00" % (y, int(mo), int(d), int(h), mi)
    depth = None
    m = re.search(r"積雪[：:]\s*([^<\s]*)", html)
    if m:
        depth = _num(m.group(1))
    temp = None
    m = re.search(r'class="humidity">.*?class="value">\s*(-?[\d.]+)', html, re.S)  # sic: page labels temperature 'humidity'
    if m:
        temp = _num(m.group(1))
    if depth is not None:
        out["depth"] = {"site": depth}
    if temp is not None:
        out["temp"] = {"site": temp}
    m = re.search(r"標高\s*([\d,]+)\s*[mｍ]の黒岳5合目リフト乗り場から標高\s*([\d,]+)\s*[mｍ]", html)
    if m:
        out["elev"] = {"base": int(m.group(1).replace(",", "")), "top": int(m.group(2).replace(",", ""))}
    notes = ("Single depth/temperature for the mountain, elevation not stated on the page (presumably the "
             "ropeway 5th station area); filed under site. Updated daily ~07:00; no new-snow or season figure. "
             "elev = ski-lift base/top stated on the page.")
    if depth is None:
        notes = "No snow depth on the page (pre-season or blank). " + notes
    out["notes"] = notes
    return out
