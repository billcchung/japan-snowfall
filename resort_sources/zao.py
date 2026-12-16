"""Zao Onsen: official Zao Onsen Mountain & Snow Resort site (zaomountainresort.com). Headline block
(新雪/積雪/temp + last-update time) plus a per-area table (temp, depth). Server-rendered HTML,
no CORS header, robots.txt allows it."""
import re

URL = "https://zaomountainresort.com/ski/"
NAME = "Zao Onsen official snow report (zaomountainresort.com)"


def _num(s):
    m = re.search(r"-?\d+(?:\.\d+)?", s or "")
    return float(m.group()) if m else None


def _text(s):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", s)).strip()


def _areas(html):
    """{area name: (temp, depth)} from the table headed エリア名/天候/気温/積雪量/更新日時."""
    out = {}
    for tr in re.findall(r"<tr>(.*?)</tr>", html, re.S):
        m = re.search(r'class="name"[^>]*>(.*?)</td>', tr, re.S)
        if not m or 'class="sekisetsu"' not in tr:
            continue  # the page also has a lift table with class="name" cells
        t = re.search(r'class="temperature"[^>]*>(.*?)</td>', tr, re.S)
        s = re.search(r'class="sekisetsu"[^>]*>(.*?)</td>', tr, re.S)
        out[_text(m.group(1))] = (_num(_text(t.group(1))) if t else None, _num(_text(s.group(1))) if s else None)
    return out


def fetch(get):
    html = get(URL)
    out = {"url": URL, "source": NAME, "updated": None}
    m = re.search(r"最終更新日時[^<]*<time>\s*(\d{4})-(\d{2})-(\d{2})\s+(\d{2}):(\d{2})", html)
    if m:
        out["updated"] = "%s-%s-%sT%s:%s:00+09:00" % m.groups()
    areas = _areas(html)
    summit = areas.get("樹氷・山頂エリア")
    new = re.search(r"新雪：\s*<span>([^<]*)</span>", html)
    depth_h = re.search(r"積雪：\s*<span>([^<]*)</span>", html)
    temp_h = re.search(r'class="temperature">\s*([^<]*)<span>', html)
    if not areas and not new:
        out["notes"] = "Snow figures not found on page"
        return out
    # Only the 樹氷・山頂 (summit) row is positionally labelled; the headline figures carry no position.
    out["depth"] = {"top": summit[1] if summit else None, "site": _num(depth_h.group(1)) if depth_h else None}
    out["temp"] = {"top": summit[0] if summit else None, "site": _num(temp_h.group(1)) if temp_h else None}
    out["new24"] = {"site": _num(new.group(1)) if new else None}
    others = ", ".join("%s %s cm" % (k, "-" if v[1] is None else int(v[1]))
                       for k, v in areas.items() if k != "樹氷・山頂エリア")
    out["notes"] = ("top = 樹氷・山頂エリア (summit) row; site = unlabelled page headline (新雪/積雪/temp; "
                    "新雪 period not stated). Other areas (separate ski areas, not elevations): %s. "
                    "Blank rows = no reading." % (others or "none"))
    return out
    out["depth"] = {"top": summit[1] if summit else None, "mid": mid[1] if mid else None}
    out["temp"] = {"top": summit[0] if summit else None, "mid": mid[0] if mid else None}
    if new:
        out["new24"] = {"mid": _num(new.group(1))}
    others = ", ".join("%s %s cm" % (k, "-" if v[1] is None else int(v[1]))
                       for k, v in areas.items() if k not in ("樹氷・山頂エリア", "中央エリア"))
    out["notes"] = ("top = 樹氷・山頂エリア (summit) row; mid = 中央エリア row, which equals the page headline "
                    "(headline 積雪 %s cm / 新雪 %s cm; elevation of the headline gauge is not stated, "
                    "新雪 period not stated). Other areas: %s. Blank rows = no reading." %
                    (depth_h.group(1) if depth_h else "?", new.group(1) if new else "?", others or "none"))
    return out
