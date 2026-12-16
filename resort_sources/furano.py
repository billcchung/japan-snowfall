"""Furano Ski Resort (Seibu Prince): winter page '本日のゲレンデ情報'. Server-rendered HTML, no CORS header.
The princehotels.co.jp site sits behind Imperva/Incapsula; plain requests with an honest UA got HTTP 200 from a
residential IP, but a datacenter IP may be challenged."""
import re

URL = "https://www.princehotels.co.jp/ski/furano/winter/"
NAME = "Furano Ski Resort (Prince Hotels) official snow info"


def _num(s):
    m = re.search(r"-?\d+(?:\.\d+)?", s or "")
    if not m:
        return None
    v = float(m.group())
    return int(v) if v == int(v) else v


def fetch(get):
    html = get(URL)
    html = re.sub(r"<!--.*?-->", "", html, flags=re.S)
    out = {"url": URL, "source": NAME, "updated": None}
    # The markup is minified: attribute values are often unquoted.
    m = re.search(r"ski-info-time[\"']?>\s*(\d{4})年(\d{1,2})月(\d{1,2})日[^\d]*(\d{1,2}):(\d{2})\s*現在", html)
    if m:
        y, mo, d, h, mi = (int(x) for x in m.groups())
        out["updated"] = "%04d-%02d-%02dT%02d:%02d:00+09:00" % (y, mo, d, h, mi)
    notes = []
    top = re.search(r"山頂\s*(-?\d+(?:\.\d+)?)\s*<span class=[\"']?cm", html)
    base = re.search(r"山麓\s*(-?\d+(?:\.\d+)?)\s*<span class=[\"']?cm", html)
    if top or base:
        out["depth"] = {"top": _num(top.group(1)) if top else None, "base": _num(base.group(1)) if base else None}
    t = re.search(r"class=[\"']?temp[\"']?>\s*<span>\s*(-?\d+(?:\.\d+)?)\s*</span>\s*℃", html)
    if t:
        out["temp"] = {"site": _num(t.group(1))}
        notes.append("temperature figure carries no position label (key: site)")
    q = re.search(r"雪質<br>\s*<div[^>]*>\s*<span>\s*([^<]+?)\s*</span>", html)
    if q:
        notes.append("snow surface: " + q.group(1))
    if "depth" not in out:
        notes.insert(0, "no snow numbers published yet")
    else:
        notes.insert(0, "depth (積雪量) only; page has no new-snow or season-total figures; updated ~07:00 per page stamp")
    out["notes"] = "; ".join(notes)
    return out
