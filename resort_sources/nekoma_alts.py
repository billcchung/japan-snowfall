"""Hoshino Resorts Nekoma Mountain (ex Nekoma + ex Alts Bandai): official home page weather panel.
Per-area (South = ex-Alts, North = ex-Nekoma); the South area shows no figures while closed.
Server-rendered HTML, no CORS header, robots.txt allows it."""
import re

URL = "https://www.nekoma.co.jp/"
NAME = "Hoshino Resorts Nekoma Mountain official weather panel"


def _num(s):
    m = re.search(r"-?\d+(?:\.\d+)?", s or "")
    return float(m.group()) if m else None


def _panel(html, jp):
    """Return the weatherArea_node HTML for the area whose title contains `jp`."""
    for node in re.split(r'<div class="weatherArea_node[ "]', html)[1:]:
        title = re.search(r'weatherArea_title">(.*?)</p>', node, re.S)
        if title and jp in title.group(1):
            return node
    return None


def fetch(get):
    html = get(URL)
    out = {"url": URL, "source": NAME, "updated": None}
    d = re.search(r'weatherHeader_date">\s*(\d{4})/(\d{2})/(\d{2})', html)
    u = re.search(r"weatherHeader_update\"><span>最終更新：\s*(\d{1,2})/(\d{1,2})\s+(\d{1,2}):(\d{2})", html)
    if d and u:
        out["updated"] = "%s-%02d-%02dT%02d:%02d:00+09:00" % (d.group(1), int(u.group(1)), int(u.group(2)),
                                                                int(u.group(3)), int(u.group(4)))
    north = _panel(html, "北エリア")
    vals = {}
    if north:
        for k, v in re.findall(r'repeaterTitle">(.*?)</dt>\s*<dd class="weatherArea_repeaterData">(.*?)</dd>', north, re.S):
            vals[re.sub(r"\s+", "", k)] = _num(v)
    top, base = vals.get("積雪（山頂）"), vals.get("積雪（山麓）")
    if top is None and base is None:
        out["notes"] = "North area snow depth not shown (area closed or pre-season)"
        return out
    out["depth"] = {"top": top, "base": base}
    out["notes"] = ("North area (ex-Nekoma) figures; South area (ex-Alts Bandai) publishes none while closed "
                    "(closed for lack of snow); the panel's -5/0 degC pair is a forecast and is not used")
    return out
