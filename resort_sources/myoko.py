"""Myoko: Akakura Onsen Ski Area (Suzuki Shokai) official page, "本日の営業" block on the Japanese top page.
Server-rendered HTML, no CORS header, robots.txt allows it. Staff-edited (manual) values.
Akakan (Akakura Kanko Resort, akr-ski.com) was returning HTTP 500 / hanging on 2026-12-16, so it is not used."""
import re
from datetime import datetime, timedelta, timezone

URL = "https://akakura-ski.com/"
NAME = "Akakura Onsen Ski Area official site (akakura-ski.com)"
_JST = timezone(timedelta(hours=9))


def fetch(get):
    html = get(URL)
    out = {"url": URL, "source": NAME, "updated": None}
    i = html.find('id="today"')
    sec = html[i:i + 6000] if i >= 0 else ""
    m = re.search(r"UPDATE:\s*(\d{4})/(\d{1,2})/(\d{1,2})\s+(\d{1,2}):(\d{2})", sec)
    if m:
        y, mo, d, h, mi = (int(x) for x in m.groups())
        out["updated"] = datetime(y, mo, d, h, mi, tzinfo=_JST).isoformat()
    snow = re.search(r"fa-snowflake\"></i>\s*(-?\d+(?:\.\d+)?)\s*cm", sec)
    temp = re.search(r"fa-temperature-[a-z]+\"></i>\s*(-?\d+(?:\.\d+)?)\s*", sec)
    notes = ["Manual staff report, one unlabelled set of numbers for the whole ski area (no elevation given, key site). "
             "The snow value is marked only with a snowflake icon and 'cm', which could be depth or new snow, so it is not used."]
    if temp:
        out["temp"] = {"site": float(temp.group(1))}
    if not snow and not temp:
        notes = ["No numbers found in the 本日の営業 block (page layout changed or off-season)."]
    elif out["updated"] and datetime.now(_JST) - datetime.fromisoformat(out["updated"]) > timedelta(days=2):
        notes.append("Report on the page is more than 2 days old (not updated daily pre-season).")
    out["notes"] = " ".join(notes)
    return out
