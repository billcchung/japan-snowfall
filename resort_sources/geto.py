"""Geto Kogen: official winter top page fills its weather box from weather.cgi, a tiny JS file of
getElementById('weather_NN').innerHTML = '...' lines. No CORS header, no robots.txt (404)."""
import re

URL = "https://www.getokogen.com/winter/"
DATA = "https://www.getokogen.com/winter/weather.cgi"
NAME = "Geto Kogen Resort official weather report"


def _num(s):
    m = re.search(r"-?\d+(?:\.\d+)?", s or "")
    return float(m.group()) if m else None


def fetch(get):
    js = get(DATA)
    v = {}
    for k, val in re.findall(r"getElementById\('weather_(\d+)'\)\.innerHTML\s*=\s*'(.*?)';", js):
        v[k] = val.strip()
    out = {"url": URL, "source": NAME, "updated": None}
    m = re.search(r"(\d{4})年(\d{1,2})月(\d{1,2})日.*?(\d{1,2}):(\d{2})\s*更新", v.get("01", ""))
    if m:
        y, mo, d, h, mi = (int(x) for x in m.groups())
        out["updated"] = "%04d-%02d-%02dT%02d:%02d:00+09:00" % (y, mo, d, h, mi)
    if not any(_num(v.get(k)) is not None for k in ("05", "06", "09", "12")):
        out["notes"] = "weather.cgi has no snow figures yet"
        return out
    out["depth"] = {"top": _num(v.get("05")), "base": _num(v.get("06"))}
    out["new24"] = {"base": _num(v.get("09"))}
    out["season"] = {"top": _num(v.get("12"))}
    out["temp"] = {"site": _num(v.get("03"))}
    out["notes"] = ("山頂/山麓 pair read as snow depth (page shows it unlabelled); 24時間 new snow is the base "
                    "gauge (山麓計測); 山頂累積 = cumulative season snowfall at the summit; temp is a single "
                    "unlabelled reading (key 'site'); page is hand-updated (check 'updated')")
    return out
