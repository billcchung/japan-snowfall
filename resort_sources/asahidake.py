"""Asahidake ropeway (Daisetsuzan Asahidake Ropeway Co.): official site, server-rendered WordPress page.
The 'RIGHT NOW' box reports Sugatami Station (ropeway top station, 1,600 m). No CORS header; robots.txt allows."""
import re

URL = "https://asahidake.hokkaido.jp/en/"
NAME = "Daisetsuzan Asahidake Ropeway official site (Sugatami Station)"

_MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August",
           "September", "October", "November", "December"]


def _num(s):
    m = re.search(r"-?\d+(?:\.\d+)?", s or "")
    return float(m.group()) if m else None


def _cell(html, label):
    m = re.search(r"<th[^>]*>\s*" + re.escape(label) + r"\s*</th>\s*<td[^>]*>(.*?)</td>", html, re.S)
    return re.sub(r"<[^>]+>|&#8451;", "", m.group(1)).strip() if m else None


def fetch(get):
    html = get(URL)
    out = {"url": URL, "source": NAME, "updated": None}
    i = html.find("RIGHT NOW")
    box = html[i:i + 6000] if i >= 0 else html
    m = re.search(r"altitude\s*([\d,]+)\s*m", box)
    if m:
        out["elev"] = {"top": int(m.group(1).replace(",", ""))}
    # "December 16, 2026 3:00 pm"
    m = re.search(r"(" + "|".join(_MONTHS) + r")\s+(\d{1,2}),\s*(\d{4})\s+(\d{1,2}):(\d{2})\s*([ap]m)", box, re.I)
    if m:
        mon, d, y, h, mi, ap = m.groups()
        h = int(h) % 12 + (12 if ap.lower() == "pm" else 0)
        out["updated"] = "%s-%02d-%02dT%02d:%s:00+09:00" % (y, _MONTHS.index(mon.capitalize()) + 1, int(d), h, mi)
    depth = _num(_cell(box, "Snow Depth"))
    temp = _num(_cell(box, "Temperature"))
    if depth is not None:
        out["depth"] = {"top": depth}
    if temp is not None:
        out["temp"] = {"top": temp}
    out["notes"] = ("Measured at Sugatami Station, the ropeway top station (1,600 m); no base-station reading is "
                    "published. Page refreshes through the day (observed 15:00).")
    if depth is None:
        out["notes"] = "Snow Depth row blank on the page (no data yet). " + out["notes"]
    return out
