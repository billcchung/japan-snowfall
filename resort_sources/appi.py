"""Appi Kogen: official gelande-status page. Server-rendered HTML, no CORS header, robots.txt allows it."""
import re
from datetime import datetime, timedelta, timezone

URL = "https://www.appi.co.jp/snow-mountain-resort/info/"
NAME = "Appi Kogen official gelande status"


def _num(s):
    m = re.search(r"-?\d+(?:\.\d+)?", s or "")
    return float(m.group()) if m else None


def _item(html, label):
    m = re.search(r"<h5>\s*" + re.escape(label) + r"\s*</h5>(.*?)</li>", html, re.S)
    return re.sub(r"<[^>]+>", " ", m.group(1)) if m else None


def fetch(get):
    html = get(URL)
    out = {"url": URL, "source": NAME, "updated": None}
    # The stamp "12月16日 16:00 更新" has no year: take the current JST year, or last year if that
    # would put the stamp in the future (a December stamp read in early January).
    m = re.search(r"(\d{1,2})月(\d{1,2})日\s*(\d{1,2}):(\d{2})\s*更新", html)
    if m:
        mo, d, h, mi = (int(x) for x in m.groups())
        now = datetime.now(timezone(timedelta(hours=9)))
        y = now.year - 1 if mo > now.month + 1 else now.year
        out["updated"] = "%04d-%02d-%02dT%02d:%02d:00+09:00" % (y, mo, d, h, mi)
    depth, new, total, temp = (_item(html, k) for k in ("積雪", "新雪", "累積降雪", "気温"))
    if depth is None and new is None:
        out["notes"] = "Snow figures not found on page"
        return out
    out["depth"] = {"site": _num(depth)}
    out["new24"] = {"site": _num(new)}
    out["season"] = {"site": _num(total)}
    out["temp"] = {"site": _num(temp)}
    out["notes"] = ("Single set of figures, measurement position not stated; "
                    "新雪 period not stated; 累積降雪 is season-to-date snowfall")
    return out
