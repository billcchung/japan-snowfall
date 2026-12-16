"""Sahoro: the official course-info page fills its weather box from the operator's
JSON feed (web-api.yukiyama.biz, skiareaId 381), which is what we parse. robots.txt allows it."""
import json
from datetime import datetime, timezone, timedelta

URL = "https://sahoro-resort.com/winter/ski/course-info"
NAME = "Tokachi Sahoro Resort official course information"
API = "https://web-api.yukiyama.biz/web-api/latest-weather/backward?skiareaId=381"
# Station ids on the official page: 453 = ゴンドラ山頂 (gondola summit, 【山頂】), 564 = ゴンドラ山麓 (gondola foot, 【山麓】).
POS = {453: "top", 564: "base"}
JST = timezone(timedelta(hours=9))


def _n(v):
    if v is None or v == "":
        return None
    try:
        f = float(v)
    except (TypeError, ValueError):
        return None
    return int(f) if f == int(f) else f


def fetch(get):
    raw = get(API, headers={"Accept": "application/json"})
    out = {"url": URL, "source": NAME, "updated": None}
    rows = (json.loads(raw) or {}).get("results") or []
    depth, temp, stamps = {}, {}, []
    for r in rows:
        pos = POS.get(r.get("id"))
        if not pos:
            continue
        depth[pos] = _n(r.get("snow_accumulation"))
        temp[pos] = _n(r.get("temperature"))
        u = r.get("updateDate")
        if u:
            # updateDate is UTC ("...Z"); report in JST.
            stamps.append(datetime.strptime(u[:19], "%Y-%m-%dT%H:%M:%S").replace(tzinfo=timezone.utc).astimezone(JST))
    if any(v is not None for v in depth.values()):
        out["depth"] = depth
    if any(v is not None for v in temp.values()):
        out["temp"] = temp
    if stamps:
        out["updated"] = min(stamps).isoformat()      # the oldest: the base station lags the summit
    out["notes"] = ("depth = snow on ground at gondola summit (top) and gondola foot (base, 山麓); "
                    "no new-snow or season figures published; elevations not stated on page. Staff-entered, "
                    "per-station update times differ (oldest shown).")
    return out
