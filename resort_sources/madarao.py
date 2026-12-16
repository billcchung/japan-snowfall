"""Madarao Mountain Resort (madarao.jp): top-of-/ski condition bar. Server-rendered HTML,
no CORS header, robots.txt allows it. Values come from the Iiyama City weather station at Madarao,
republished by the resort. Tangram (Tokyu) is a separate operator and is not covered."""
import re
from datetime import datetime, timedelta, timezone

URL = "https://www.madarao.jp/ski"
NAME = "Madarao Mountain Resort official site (Iiyama City station, Madarao)"
_JST = timezone(timedelta(hours=9))


def _num(s):
    m = re.search(r"-?\d+(?:\.\d+)?", s or "")
    return float(m.group()) if m else None


def _val(block, label):
    m = re.search(r"<dt>\s*" + re.escape(label) + r"\s*</dt>\s*<dd>\s*<strong>(.*?)</strong>", block, re.S)
    return _num(m.group(1)) if m else None


def fetch(get):
    html = get(URL)
    out = {"url": URL, "source": NAME, "updated": None}
    i = html.find('class="bar-condition"')
    blk = html[i:i + 3000] if i >= 0 else ""
    m = re.search(r"<strong>\s*(\d{1,2})/(\d{1,2})\s*</strong>\s*(\d{1,2}):(\d{2})\s*観測", blk)
    if m:
        mo, d, h, mi = (int(x) for x in m.groups())
        now = datetime.now(_JST)
        t = datetime(now.year, mo, d, h, mi, tzinfo=_JST)
        if t > now + timedelta(days=2):
            t = t.replace(year=now.year - 1)
        out["updated"] = t.isoformat()
    depth, new24, temp = _val(blk, "積雪"), _val(blk, "降雪（24H）"), _val(blk, "気温")
    if depth is not None:
        out["depth"] = {"site": depth}
    if new24 is not None:
        out["new24"] = {"site": new24}
    if temp is not None:
        out["temp"] = {"site": temp}
    if not blk or (depth is None and new24 is None and temp is None):
        out["notes"] = "No numbers in the condition bar (blank or layout changed; pre-season)."
    else:
        out["notes"] = ("Single gauge (Iiyama City weather station at Madarao, elevation not stated), shown as site; "
                        "page says snow depth, 24 h snowfall and temperature come from that station. "
                        "Observation stamp on the page changes through the day. The separate /ski/conditions page "
                        "is hand-entered and was stale (12/9, blank).")
    return out
