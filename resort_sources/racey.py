"""Mt. Racey (Yubari Resort): official weather/snow table, embedded as an iframe on yubari-resort.co.jp/weather_traffic/
and served from the operator's own host suntec.yubari-mountracey.com. Server-rendered HTML, no CORS header."""
import re

URL = "https://yubari-resort.co.jp/weather_traffic/"
DATA_URL = "https://suntec.yubari-mountracey.com/weather_traffic_test/"
NAME = "Yubari Resort Mt. Racey official weather/snow info"


def _num(s):
    m = re.search(r"-?\d+(?:\.\d+)?", s or "")
    if not m:
        return None
    v = float(m.group())
    return int(v) if v == int(v) else v


def fetch(get):
    html = get(DATA_URL)
    html = re.sub(r"<!--.*?-->", "", html, flags=re.S)
    out = {"url": URL, "source": NAME, "updated": None}
    m = re.search(r"(\d{4})-(\d{2})-(\d{2})\s+(\d{1,2}):(\d{2})\s*現在", html)
    if m:
        y, mo, d, h, mi = (int(x) for x in m.groups())
        out["updated"] = "%04d-%02d-%02dT%02d:%02d:00+09:00" % (y, mo, d, h, mi)
    notes = []
    # Desktop table: header row (天気 気温 積雪量 コメント), then one data row.
    tbl = re.search(r'<table class="ski_area_basictable[^>]*>(.*?)</table>', html, re.S)
    if tbl:
        row = re.findall(r"<tr>\s*<td.*?</tr>", tbl.group(1), re.S)
        cells = re.findall(r"<td[^>]*>(.*?)</td>", row[0], re.S) if row else []
        if len(cells) >= 4:
            temp = _num(re.sub(r"&#8451;|℃", "", cells[1]))
            depth = _num(cells[2])
            comment = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", cells[3])).strip()
            if depth is not None:
                out["depth"] = {"site": depth}
                notes.append("depth and temperature are single figures with no position label (key: site)")
            if temp is not None:
                out["temp"] = {"site": temp}
            if comment:
                notes.append("resort comment: " + comment + " (period of the quoted snowfall is unspecified, so not used as new24)")
    if "depth" not in out:
        notes.insert(0, "no snow numbers published yet")
    out["notes"] = "; ".join(notes)
    return out
