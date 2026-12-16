"""Tomamu (Hoshino Resorts): official 'today's operating info' page. Server-rendered HTML, no CORS header."""
import re

URL = "https://www.snowtomamu.jp/winter/ski/ski-slope/condition/"
NAME = "Hoshino Resorts Tomamu ski conditions"


def _num(s):
    m = re.search(r"-?\d+(?:\.\d+)?", s or "")
    if not m:
        return None
    v = float(m.group())
    return int(v) if v == int(v) else v


def fetch(get):
    html = get(URL)
    html = re.sub(r"<!--.*?-->", "", html, flags=re.S)
    out = {"url": URL, "source": NAME, "updated": None}
    m = re.search(r'class="condition-update">\s*(\d{4})\.(\d{2})\.(\d{2})\s+(\d{1,2}):(\d{2})', html)
    if m:
        y, mo, d, h, mi = (int(x) for x in m.groups())
        out["updated"] = "%04d-%02d-%02dT%02d:%02d:00+09:00" % (y, mo, d, h, mi)
    notes = []
    # 積雪（山頂／山麓） = summit / base depth, two .condition-item-detail numbers
    m = re.search(r'積雪（山頂／山麓）</div>(.*?)<div class="condition-item condition-', html, re.S)
    if m:
        nums = [_num(n) for n in re.findall(r'condition-item-detail[ a-z0-9]*">\s*([^<]*?)\s*<div class="condition-item-unit"', m.group(1))]
        if len(nums) >= 2 and (nums[0] is not None or nums[1] is not None):
            out["depth"] = {"top": nums[0], "base": nums[1]}
    m = re.search(r'24時間降雪</div>\s*<div class="condition-item-detail[^"]*">\s*([^<]*)', html)
    if m and _num(m.group(1)) is not None:
        # one number, no elevation stated
        out["new24"] = {"site": _num(m.group(1))}
        notes.append("24 h snowfall is a single figure with no position label (key: site)")
    m = re.search(r'condition-temp">\s*<div class="condition-item-name">気温</div>\s*<div class="condition-item-detail[^"]*">\s*(-?[\d.]+)', html)
    if m:
        out["temp"] = {"site": _num(m.group(1))}
        notes.append("temperature figure carries no position label (key: site)")
    if "depth" not in out:
        notes.insert(0, "no snow numbers published yet")
    out["notes"] = "; ".join(notes)
    return out
