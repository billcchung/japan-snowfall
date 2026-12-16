"""Hakuba North (Tsugaike Mountain Resort): operator's home page has a conditions strip (weather, wind,
temperature and snow depth at summit station / base station). Server-rendered WordPress, robots.txt allows it."""
import datetime
import re

URL = "https://www.tsugaike.gr.jp/"
NAME = "Tsugaike Mountain Resort official site"


def _num(s):
    m = re.search(r"-?\d+(?:\.\d+)?", s or "")
    return float(m.group()) if m else None


def _pair(html, cls):
    """<dl class="cls"> ... <dd>山頂駅<span class="number">N</span> ... <dd>山麓駅<span class="number">M</span>"""
    m = re.search(r'<dl class="' + cls + r'">(.*?)</dl>', html, re.S)
    if not m:
        return None
    blk = m.group(1)
    top = re.search(r'山頂駅<span class="number">([^<]*)</span>', blk)
    base = re.search(r'山麓駅<span class="number">([^<]*)</span>', blk)
    if not top and not base:
        return None
    return {"top": _num(top.group(1)) if top else None, "base": _num(base.group(1)) if base else None}


def fetch(get):
    html = get(URL)
    out = {"url": URL, "source": NAME, "updated": None}
    d = re.search(r'condition-date">\s*<div>\s*<p class="number">(\d+)</p>.*?<p class="number">(\d+)</p>.*?'
                  r'<p class="condition-time">\s*(\d{1,2}):(\d{2})', html, re.S)
    if d:
        mo, dy, h, mi = (int(x) for x in d.groups())
        now = datetime.datetime.utcnow() + datetime.timedelta(hours=9)
        y = now.year
        if datetime.date(y, mo, dy) > now.date() + datetime.timedelta(days=31):
            y -= 1
        out["updated"] = "%04d-%02d-%02dT%02d:%02d:00+09:00" % (y, mo, dy, h, mi)
    depth, temp = _pair(html, "snow"), _pair(html, "temperature")
    if depth:
        out["depth"] = depth
    if temp:
        out["temp"] = temp
    out["elev"] = {"top": 1704, "base": 800}
    notes = ("Summit station / base station (山頂駅/山麓駅) readings; page labels the block '7:45時現在の予報' but "
             "these are current observations. No new-snow or season-total figure is published. "
             "Elevations 1,704/800 m are the resort's stated range (gelande page), not necessarily the gauge heights.")
    if not depth:
        notes = "No snow readings found on page (pre-season or layout change)."
        out.pop("elev")
    out["notes"] = notes
    return out
