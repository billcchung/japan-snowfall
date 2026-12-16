"""Aomori Spring: official lift/course status page, which carries a 'アップデート' stamp plus the
temperature / 積雪 (snow depth) widget. Server-rendered HTML, no CORS header, robots.txt has no rules."""
import re

URL = "https://aomorispring.com/ja/ski/lift-course-status"
NAME = "Aomori Spring Ski Resort official lift & course status"


def _num(s):
    m = re.search(r"-?\d+(?:\.\d+)?", s or "")
    return float(m.group()) if m else None


def _widget(html, label):
    m = re.search(r'<span class="text-xs">\s*' + re.escape(label) +
                  r'\s*</span>\s*<span><span class="font-bold text-xl">(.*?)</span>', html, re.S)
    return _num(m.group(1)) if m else None


def fetch(get):
    html = get(URL)
    out = {"url": URL, "source": NAME, "updated": None}
    m = re.search(r"アップデート[:：]\s*(?:</strong>)?\s*(\d{4})-(\d{2})-(\d{2}),?\s*(\d{1,2}):(\d{2})", html)
    if m:
        y, mo, d, h, mi = m.groups()
        out["updated"] = "%s-%s-%sT%02d:%s:00+09:00" % (y, mo, d, int(h), mi)
    if 'class="text-xs">' not in html or "積雪" not in html:
        out["notes"] = "Snow widget not found on page"
        return out
    out["temp"] = {"base": _widget(html, "温度")}
    out["depth"] = {"base": _widget(html, "積雪")}
    out["notes"] = ("Single temperature and 積雪 widget, elevation not stated (treated as base); 積雪 is blank "
                    "while the resort is closed; no new-snow or season figures published")
    return out
