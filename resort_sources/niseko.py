"""Niseko United / Grand HIRAFU: official weather feed (Yukiyama web-api) that powers the
'Weather & Lift Status' page of niseko.ne.jp. JSON, CORS allow-origin *, no robots.txt on the API host."""
import json
import re
from datetime import datetime, timedelta

URL = "https://www.niseko.ne.jp/en/niseko-lift-status/"
NAME = "Niseko United official weather & lift status (Grand HIRAFU)"
AREA_ID = 390  # Niseko Tokyu Grand HIRAFU; Hanazono=379, Niseko Village=394, Annupuri=393
API = "https://web-api.yukiyama.biz/web-api/latest-weather/backward?lang=en&skiareaId="


def _num(v):
    if v is None or v == "":
        return None
    try:
        f = float(v)
    except (TypeError, ValueError):
        return None
    return int(f) if f == int(f) else f


def _jst(s):
    """'2026-12-15T23:04:31.000000Z' (UTC) -> '2026-12-16T08:04:31+09:00'"""
    try:
        d = datetime.strptime(s[:19], "%Y-%m-%dT%H:%M:%S") + timedelta(hours=9)
    except (TypeError, ValueError):
        return None
    return d.strftime("%Y-%m-%dT%H:%M:%S") + "+09:00"


def _pos(name):
    n = (name or "").lower()
    if re.search(r"top|peak|summit", n):
        return "top"
    if re.search(r"base|foot", n):
        return "base"
    return None


def fetch(get):
    data = json.loads(get(API + str(AREA_ID)))
    out = {"url": URL, "source": NAME, "updated": None}
    depth, new24, temp, stamps = {}, {}, {}, []
    for r in data.get("results") or []:
        p = _pos(r.get("name"))
        if not p:
            continue
        depth[p] = _num(r.get("snow_accumulation"))
        new24[p] = _num(r.get("snow_accumulation_difference"))
        temp[p] = _num(r.get("temperature"))
        if r.get("updateDate"):
            stamps.append(r["updateDate"])
    if not depth:
        out["notes"] = "Feed returned no gauge rows (pre-season or not yet published)."
        return out
    out["updated"] = _jst(max(stamps)) if stamps else None
    out["depth"] = depth
    out["new24"] = new24
    out["temp"] = temp
    out["notes"] = ("Grand HIRAFU mountain top/base gauges as published by the resort (stamps observed 06:55-08:04 JST). "
                    "new24 is the feed's '24hrs Snowfall(cm)' field. "
                    "Other Niseko United areas use the same feed: Hanazono 379, Niseko Village 394, Annupuri 393.")
    return out
