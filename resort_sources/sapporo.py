"""Sapporo Teine (Highland Ski Center): official 'Today's conditions' panel, server-rendered in every page header
of the /snow/ site. robots.txt: 'User-agent: *  Disallow:' (nothing disallowed)."""
import re

URL = "https://sapporo-teine.com/snow/gelande-report"
NAME = "Sapporo Teine official today's conditions (ゲレンデ状況)"


def _num(s):
    m = re.search(r"-?\d+(?:\.\d+)?", s or "")
    if not m:
        return None
    f = float(m.group())
    return int(f) if f == int(f) else f


def fetch(get):
    html = get(URL)
    out = {"url": URL, "source": NAME, "updated": None}
    i = html.find('gnav2023__child__data"')
    block = html[i:i + 4000] if i >= 0 else ""
    # <p class="update">UPDATED<br>2026.12.16 15:57</p> sits just before the data block (JST)
    head = html[max(0, i - 800):i] if i >= 0 else ""
    m = re.search(r"UPDATED\s*<br>\s*(\d{4})\.(\d{2})\.(\d{2})\s+(\d{1,2}):(\d{2})", head)
    if m:
        y, mo, d, h, mi = m.groups()
        out["updated"] = "%s-%s-%sT%02d:%s:00+09:00" % (y, mo, d, int(h), mi)
    t = re.search(r'class="num">\s*(-?[\d.]+)\s*°C', block)
    counts = {}
    for val, label in re.findall(r'<p class="num">([^<]*)</p>\s*<p class="jp">([^<]*)</p>', block):
        counts[label.strip()] = _num(val)
    depth = {"top": counts.get("山頂積雪"), "base": counts.get("山麓積雪")}
    new24 = counts.get("24時間降雪量")
    status = re.search(r'class="status">([^<]*)<', block)
    if all(v is None for v in depth.values()) and new24 is None:
        out["notes"] = "No snow figures in the conditions panel (pre-season or not published)."
        return out
    out["depth"] = depth
    out["new24"] = {"site": new24}
    if t:
        out["temp"] = {"site": _num(t.group(1))}
    out["notes"] = ("山頂積雪=peak depth, 山麓積雪=base depth. 24-hour snowfall and temperature are single figures with no "
                    "stated elevation (temperature is labelled 'Highland Ski Center'); both reported as 'site'. "
                    "Panel time stamp is a time of day (15:57 JST observed), so it refreshes more than once a day."
                    + (" Resort status text: " + status.group(1).strip() + "." if status else ""))
    return out
