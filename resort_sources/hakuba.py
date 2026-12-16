"""Hakuba (Happo One): operator's home page carries three live snow stations (Kurobishi top, Usagidaira mid, gondola base).
Server-rendered WordPress HTML, robots.txt allows it (only wp-admin and *.pdf/*.doc/*.xls disallowed)."""
import re
from datetime import datetime, timedelta, timezone

URL = "https://www.happo-one.jp/"
NAME = "Hakuba Happo-one Snow Resort official site"
JST = timezone(timedelta(hours=9))
# The stations update on their own schedules and some lag by a day. A station
# whose own stamp is older than this is left out rather than shown beside
# fresher ones under a single time.
MAX_AGE = timedelta(hours=30)

# station elevation (m) as printed on the page -> our slot
_SLOT = {1680: "top", 1400: "mid", 770: "base"}


def _num(s):
    m = re.search(r"-?\d+(?:\.\d+)?", s or "")
    return float(m.group()) if m else None


def fetch(get):
    html = get(URL)
    out = {"url": URL, "source": NAME, "updated": None}
    now = datetime.now(JST)
    depth, new, temp, elev, stamp = {}, {}, {}, {}, {}
    for blk in re.findall(r'<div class="condition-data">(.*?)<div class="livecam">', html, re.S):
        m = re.search(r'class="elevation">[（(]\s*([\d,]+)\s*m', blk)
        if not m:
            continue
        slot = _SLOT.get(int(m.group(1).replace(",", "")))
        if not slot:
            continue
        u = re.search(r"Update at (\d{4})\.(\d{2})\.(\d{2}) (\d{1,2}):(\d{2})", blk)
        if u:
            y, mo, d, h, mi = (int(x) for x in u.groups())
            when = datetime(y, mo, d, h, mi, tzinfo=JST)
            if now - when > MAX_AGE:
                continue
            stamp[slot] = when
        s = re.search(r"積雪</span><strong>([^<]*)</strong>", blk)
        n = re.search(r"新雪</span><strong>([^<]*)</strong>", blk)
        t = re.search(r'class="temp"><strong>([^<]*)</strong>', blk)
        depth[slot] = _num(s.group(1)) if s else None
        new[slot] = _num(n.group(1)) if n else None
        temp[slot] = _num(t.group(1)) if t else None
        elev[slot] = int(m.group(1).replace(",", ""))
    if not depth:
        out["notes"] = "No current snow stations on the page (pre-season, stale, or layout change)."
        return out
    out["depth"], out["new24"], out["temp"] = depth, new, temp
    out["elev"] = {k: v for k, v in elev.items() if k in ("top", "base")}
    if stamp:
        out["updated"] = min(stamp.values()).isoformat()      # the oldest of the stations shown
    out["notes"] = ("Stations: Kurobishi 1,680 m (top), Usagidaira 1,400 m (mid), gondola base 770 m. "
                    "Each has its own 'Update at' time; one older than 30 h is left out, and 'updated' is the oldest shown. "
                    "新雪 (new snow) period is not defined on the page; treated as ~24 h.")
    return out
