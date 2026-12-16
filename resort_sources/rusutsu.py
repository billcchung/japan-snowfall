"""Rusutsu Resort: official 'Weather Report' panel (server-rendered in the page header). robots.txt allows it."""
import re

URL = "https://rusutsu.com/en/snow-and-weather-report/"
NAME = "Rusutsu Resort official snow & weather report"
PRIMARY = "West Mt."

_FIELDS = {"Snow Accumulation": "depth", "24-hour Snowfall": "new24", "Total Snowfall": "season"}


def _num(s):
    m = re.search(r"-?\d+(?:\.\d+)?", s or "")
    return float(m.group()) if m else None


def _int(v):
    return int(v) if v is not None and v == int(v) else v


def fetch(get):
    html = get(URL)
    out = {"url": URL, "source": NAME, "updated": None}
    i = html.find('class="weather-wrap"')
    # the panel opens with an empty <div class="box-arrow"></div>; its own </div> is the second one
    block = html[i:html.find("</div>", html.find("</div>", i) + 6)] if i >= 0 else ""
    # "Update Date : 16/12/2026(Wed.) 7:31"  (dd/mm/yyyy, JST)
    m = re.search(r"Update Date\s*:\s*(\d{1,2})/(\d{1,2})/(\d{4})\D+?(\d{1,2}):(\d{2})", block)
    if m:
        d, mo, y, h, mi = m.groups()
        out["updated"] = "%s-%02d-%02dT%02d:%s:00+09:00" % (y, int(mo), int(d), int(h), mi)
    mts = {}
    for name, body in re.findall(r"<li>\s*([^<]+?)\s*<ul>(.*?)</ul>\s*</li>", block, re.S):
        row = {"temp": _num((re.search(r'class="temperature">([^<]*)<', body) or [None, ""])[1])}
        for label, val in re.findall(r"<dt>([^<]*)</dt>\s*<dd>([^<]*)</dd>", body):
            if label.strip() in _FIELDS:
                row[_FIELDS[label.strip()]] = _num(val)
        mts[name.strip()] = row
    main = mts.get(PRIMARY)
    if not main or all(main.get(k) is None for k in ("depth", "new24", "season", "temp")):
        out["notes"] = "No numbers published (pre-season or panel empty)."
        return out
    for key in ("depth", "new24", "season", "temp"):
        out[key] = {"site": _int(main.get(key))}
    others = "; ".join("%s depth %s cm, season %s cm" % (n, _int(r.get("depth")), _int(r.get("season")))
                       for n, r in mts.items() if n != PRIMARY)
    out["notes"] = ("Resort publishes one figure per mountain (separate mountains, no top/base labels); West Mt. is the "
                    "headline, reported as 'site'. Others: " + others + ". Updated each morning (~07:30 JST observed). "
                    "'--cm' (not measured) for 24-hour snowfall is returned as null.")
    return out
