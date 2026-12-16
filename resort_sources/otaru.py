"""Otaru Tenguyama ski area (Chuo Bus Kanko Kaihatsu): official top-page widget, server-rendered HTML.
robots.txt allows it. The other Otaru-area key resort, Asarigawa Onsen (ASARI SKI RESORT), is in otaru-asari.py."""
import re

URL = "https://tenguyama.ckk.chuo-bus.co.jp/"
NAME = "Otaru Tenguyama Ropeway & Ski Area official top page (積雪量)"


def _num(s):
    m = re.search(r"-?\d+(?:\.\d+)?", s or "")
    if not m:
        return None
    f = float(m.group())
    return int(f) if f == int(f) else f


def fetch(get):
    html = get(URL)
    out = {"url": URL, "source": NAME, "updated": None}
    i = html.find("p-page-top-info-weather-snow-list")
    block = html[i:i + 3000] if i >= 0 else ""
    depth = {}
    for label, num in re.findall(
            r'__label[^>]*>\s*(山頂|山麓)\s*</span>\s*<div[^>]*>\s*<span[^>]*__num[^>]*>([^<]*)</span>', block):
        depth["top" if label == "山頂" else "base"] = _num(num)
    if not depth or all(v is None for v in depth.values()):
        out["notes"] = "No snow-depth figures on the page (pre-season or not published)."
        return out
    out["depth"] = depth
    out["notes"] = ("山頂=summit, 山麓=foot of the mountain snow depth. The page states no measurement time or elevations. "
                    "Ropeway winter season 11/28-3/28 per the page.")
    return out
