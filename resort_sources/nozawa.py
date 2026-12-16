"""Nozawa Onsen Ski Resort (Nozawa Onsen Co.): official /winter/course/ page, section 積雪情報.
Server-rendered HTML, no CORS header, robots.txt allows it."""
import re
from datetime import datetime, timedelta, timezone

URL = "https://nozawaski.com/winter/course/"
NAME = "Nozawa Onsen Ski Resort official snow information (nozawaski.com)"
_JST = timezone(timedelta(hours=9))
# gauge areas on the page -> position on the mountain
_AREAS = (("やまびこ", "top"), ("上ノ平", "mid"), ("日影", "base"))


def _num(s):
    m = re.search(r"-?\d+(?:\.\d+)?", s or "")
    return float(m.group()) if m else None


def _td(block, label_re):
    m = re.search(r"<th>\s*" + label_re + r".*?</th>\s*<td[^>]*>(.*?)</td>", block, re.S)
    if not m:
        return None
    txt = re.sub(r"<[^>]+>", "", m.group(1))
    return _num(txt)


def _stamp(s):
    m = re.search(r"(\d{1,2})/(\d{1,2})\s+(\d{1,2}):(\d{2})", s or "")
    if not m:
        return None
    mo, d, h, mi = (int(x) for x in m.groups())
    now = datetime.now(_JST)
    try:
        t = datetime(now.year, mo, d, h, mi, tzinfo=_JST)
        if t > now + timedelta(days=2):  # Dec stamp read in early January
            t = t.replace(year=now.year - 1)
    except ValueError:
        return None
    return t.isoformat()


def fetch(get):
    html = get(URL)
    out = {"url": URL, "source": NAME, "updated": None}
    i = html.find('id="now_gelande"')
    sec = html[i:] if i >= 0 else ""
    sec = sec.split("</section>")[0]
    depth, temp, elev, since8, prev, stamps = {}, {}, {}, {}, {}, []
    for chunk in re.split(r'<div class="flex-item">', sec)[1:]:
        m = re.search(r'<h4 class="sub-ttl">(.*?)<br>.*?標高：\s*([\d,]+)\s*m', chunk, re.S)
        if not m:
            continue
        name, el = m.group(1), int(m.group(2).replace(",", ""))
        pos = next((p for key, p in _AREAS if key in name), None)
        if not pos:
            continue
        elev[pos] = el
        u = re.search(r'class="update">(.*?)</span>', chunk, re.S)
        if u:
            stamps.append(_stamp(u.group(1)))
        depth[pos] = _td(chunk, "積雪量")
        temp[pos] = _td(chunk, "気温")
        prev[pos] = _td(chunk, r"昨日15時")
        since8[pos] = _td(chunk, r"本日8時")
    stamps = [s for s in stamps if s]
    if stamps:
        out["updated"] = max(stamps)
    if elev:
        out["elev"] = elev
    if any(v is not None for v in depth.values()):
        out["depth"] = depth
    if any(v is not None for v in temp.values()):
        out["temp"] = temp
    notes = ["Gauges: Yamabiko 1407 m (top), Kaminotaira 1230 m (mid), Hikage 660 m (base); elev lists the gauges, not the lift summit (1650 m)."]
    if any(v is not None for v in prev.values()) or any(v is not None for v in since8.values()):
        notes.append("New snow is published as two windows, not 24 h: yesterday 15:00-08:00 = " + str(prev)
                     + "; since 08:00 today = " + str(since8) + ".")
    if "depth" not in out:
        notes.append("Snow depth blank on the page (pre-season / lifts not open yet).")
    out["notes"] = " ".join(notes)
    return out
