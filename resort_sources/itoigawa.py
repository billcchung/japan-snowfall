"""Itoigawa (Charmant Hiuchi): '本日の情報欄' table on the operator's home page (WordPress, server-rendered).
One depth number (no elevation), temperature, snow quality and a 'YYYY/MM/DD HH:MM 更新' stamp. robots.txt allows it."""
import re

URL = "https://charmant-hiuchi.jp/"
NAME = "Charmant Hiuchi official site"


def _num(s):
    m = re.search(r"-?\d+(?:\.\d+)?", s or "")
    return float(m.group()) if m else None


def fetch(get):
    html = get(URL)
    out = {"url": URL, "source": NAME, "updated": None}
    m = re.search(r"(\d{4})/(\d{2})/(\d{2})\s+(\d{1,2}):(\d{2})\s*更新", html)
    if m:
        y, mo, d, h, mi = m.groups()
        out["updated"] = "%s-%s-%sT%02d:%s:00+09:00" % (y, mo, d, int(h), mi)
    row = re.search(r'<th[^>]*>天気</th>.*?<th[^>]*>パウダー</th>\s*</tr>\s*<tr>(.*?)</tr>', html, re.S)
    cells = re.findall(r'<td[^>]*>(.*?)</td>', row.group(1), re.S) if row else []
    if len(cells) < 5 or _num(cells[2]) is None:
        out["notes"] = "No snow readings found on page (pre-season or layout change)."
        return out
    out["depth"] = {"site": _num(cells[2])}
    t = _num(cells[1])
    if t is not None:
        out["temp"] = {"site": t}
    out["elev"] = {"top": 1009, "base": 501}
    notes = ["Single depth figure, measurement position not stated",
             "snow quality: " + cells[3].strip(),
             "'パウダー' (powder) %s cm is a separate figure with no stated period, not used as new24" % cells[4].replace("cm", "").strip()]
    c = re.search(r'<td colspan="4" class="comment">(.*?)</td>', html, re.S)
    if c:
        txt = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", c.group(1))).strip()
        if txt:
            notes.append("resort comment: " + txt[:160])
    out["notes"] = "; ".join(notes) + ". Elevations 501/1,009 m from the resort's gelande page."
    return out
