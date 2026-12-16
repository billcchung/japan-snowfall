#!/usr/bin/env python3
"""
Turn the resort registry and whatever data has been fetched into the site.

    python3 site.py build

Deliberately knows nothing about any weather service. It reads resorts.json,
reference.json and data/*.csv, and writes index.html, plan.html, trends.html,
map.html and live.html. Each country's fetcher is responsible for producing
CSVs in the shape below; this step never opens a source-specific index or code
table.

Required CSV columns per resort, one row per season:

    resort, source, station, station_id, station_m, region, season,
    oct..may, season_total_cm, incomplete, note

`station_m` may be blank. `station_id` need only be unique within a source --
the daily cache is filed as data/daily/<source>-<station_id>.json, so two
services may number their stations however they like.

Optional: data/live.json maps "<source>-<station_id>" to whatever the source's
live feed needs to find that station -- a code, a position, anything. It is
passed to the live page untouched, which is the only place that knows what
it means.
"""

import csv
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "data")
DAILY = os.path.join(HERE, "data", "daily")
REGISTRY_PATH = os.path.join(HERE, "resorts.json")
REFERENCE_PATH = os.path.join(HERE, "reference.json")
LIVE_PATH = os.path.join(HERE, "data", "live.json")

# The ski season this site publishes: 1 Oct - 31 May. Emitted into each page so
# the front end derives its day axis from here rather than repeating the
# months as literals.
SEASON_COLS = ["oct", "nov", "dec", "jan", "feb", "mar", "apr", "may"]
SEASON_MONTHS = [10, 11, 12, 1, 2, 3, 4, 5]
# Maximum length, so 29 Feb always has a slot; a non-leap season leaves it empty.
MONTH_DAYS = {10: 31, 11: 30, 12: 31, 1: 31, 2: 29, 3: 31, 4: 30, 5: 31}

# "Typical" for the live page: the middle of the last 20 complete seasons, on
# each day of the season, widened by 3 days either side so one storm does not
# make a single date look unusual. 20 is the planner's default window.
NORMAL_SEASONS = 20
NORMAL_WINDOW = 3
NORMAL_MIN_OBS = 10

PAGES = (("template.html", "index.html"),
         ("plan-template.html", "plan.html"),
         ("trends-template.html", "trends.html"),
         ("map-template.html", "map.html"),
         ("live-template.html", "live.html"))


def load_registry():
    """Every resort the site knows about, across all countries and sources."""
    with open(REGISTRY_PATH, encoding="utf-8") as f:
        return json.load(f)


def grouping(registry):
    """Country -> areas -> resort keys, in registry order.

    Registry order is display order, so reordering resorts.json reorders the
    picker on every page.
    """
    tree = {}
    for k, v in registry.items():
        tree.setdefault(v["country"], {}).setdefault(v["area"], []).append(k)
    return tree


def season_spec():
    return {"months": SEASON_MONTHS,
            "len": {str(m): MONTH_DAYS[m] for m in SEASON_MONTHS},
            "days": sum(MONTH_DAYS[m] for m in SEASON_MONTHS),
            # Months at or after this belong to the season's first calendar
            # year; the rest to the second. Northern hemisphere for now.
            "wrap": SEASON_MONTHS[0]}


def _pct(ordered, p):
    """Linear-interpolated percentile of an already sorted list."""
    i = (len(ordered) - 1) * p
    lo = int(i)
    hi = min(lo + 1, len(ordered) - 1)
    return ordered[lo] + (ordered[hi] - ordered[lo]) * (i - lo)


def normals(daily_ids):
    """Typical snow depth on each day of the season, per daily station file.

    The live page sets today's reading against this. It is worked out here
    because the alternative is sending every station's whole daily history to
    the browser to read one day out of each -- megabytes, against ~100 KB.

    A season counts only once its last month has an observation, so one still
    in progress never makes up part of its own yardstick. Each day takes the
    10th, 50th and 90th percentile of every reading within NORMAL_WINDOW days
    of it across the latest NORMAL_SEASONS such seasons; a day with fewer than
    NORMAL_MIN_OBS readings is null.
    """
    start, n = {}, 0
    for m in SEASON_MONTHS:
        start[m] = n
        n += MONTH_DAYS[m]
    wrap, last = SEASON_MONTHS[0], SEASON_MONTHS[-1]
    out = {}
    for daily_id in sorted(daily_ids):
        with open(os.path.join(DAILY, daily_id + ".json"), encoding="utf-8") as f:
            cached = json.load(f)
        seasons = {}
        for key, month in cached.items():
            y, m = (int(x) for x in key.split("-"))
            if m not in start:
                continue
            row = seasons.setdefault(y if m >= wrap else y - 1, [None] * n)
            for i, v in enumerate(month["depth"]):
                row[start[m] + i] = v
        recent = [row for _, row in sorted(seasons.items())
                  if any(v is not None for v in row[start[last]:])][-NORMAL_SEASONS:]
        cols = {"n": len(recent), "p10": [], "p50": [], "p90": []}
        for day in range(n):
            near = sorted(row[j] for row in recent
                          for j in range(max(0, day - NORMAL_WINDOW),
                                         min(n, day + NORMAL_WINDOW + 1))
                          if row[j] is not None)
            for name, p in (("p10", .1), ("p50", .5), ("p90", .9)):
                cols[name].append(round(_pct(near, p)) if len(near) >= NORMAL_MIN_OBS else None)
        out[daily_id] = cols
    return out


def build():
    registry = load_registry()
    ref = {}
    if os.path.exists(REFERENCE_PATH):
        with open(REFERENCE_PATH, encoding="utf-8") as f:
            ref = json.load(f)
    live = {}
    if os.path.exists(LIVE_PATH):
        with open(LIVE_PATH, encoding="utf-8") as f:
            live = json.load(f)

    payload = {}
    for fn in sorted(os.listdir(OUT)):
        if not fn.endswith(".csv"):
            continue
        with open(os.path.join(OUT, fn), encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        if not rows:
            continue
        key = rows[0]["resort"]
        if key not in registry:
            sys.stderr.write(f"{fn}: '{key}' is not in resorts.json, skipping\n")
            continue
        head, meta, reg = rows[0], ref.get(key, {}), registry[key]
        station_id = head.get("station_id", "")
        source = head.get("source", reg.get("source", ""))
        # Everything the page needs comes from the CSV and the registry, so a
        # second country's fetcher needs no change here.
        daily_id = f"{source}-{station_id}" if source and station_id else None
        live_code = live.get(daily_id)
        if daily_id and not os.path.exists(os.path.join(DAILY, daily_id + ".json")):
            daily_id = None
        try:
            station_m = float(head.get("station_m") or "")
        except ValueError:
            station_m = None
        payload[key] = {
            "name": reg.get("name", key),
            # Optional, keyed by language code (ja, zh-Hant). The page falls
            # back to `name` / `areas` for any language not given.
            "names": reg.get("names", {}),
            "country": reg.get("country", ""),
            "area": reg.get("area", ""),
            "region": head.get("region", ""),
            "station": head.get("station", ""),
            "source": source,
            "station_id": station_id,
            "station_m": station_m,
            "daily": daily_id,
            "live": live_code,
            "areas": meta.get("areas", ""),
            "areas_i18n": meta.get("areas_i18n", {}),
            "base": meta.get("base"),
            "top": meta.get("top"),
            "claimed_m": meta.get("claimed_m"),
            # Where the live page asks the forecast model about this resort:
            # the ski area itself at mid-mountain height. Absent unless the
            # position and both elevations are known, and then the page falls
            # back to the gauge's position.
            "site": ({"lat": meta["lat"], "lon": meta["lon"],
                      "mid": round((meta["base"] + meta["top"]) / 2)}
                     if all(meta.get(f) is not None for f in ("lat", "lon", "base", "top")) else None),
            "note": head.get("note", ""),
            "seasons": [{
                "s": r["season"],
                "m": [int(float(r[c] or 0)) for c in SEASON_COLS],
                "t": int(float(r["season_total_cm"])),
                "i": int(r.get("incomplete") or 0),
            } for r in rows],
        }

    # Resorts reading the same station produce identical series. Say so on the
    # page rather than leaving two matching lines looking like a bug. Keys, not
    # names, so the page can name them in whichever language is showing.
    by_station = {}
    for key, v in payload.items():
        by_station.setdefault((v["country"], v["station_id"]), []).append(key)
    for group in by_station.values():
        if len(group) > 1:
            for key in group:
                payload[key]["shares"] = [k for k in group if k != key]

    # Only advertise countries and areas that actually have data.
    tree = {}
    for country, areas in grouping(registry).items():
        for area, keys in areas.items():
            have = [k for k in keys if k in payload]
            if have:
                tree.setdefault(country, {})[area] = have

    blobs = {
        "/*__DATA__*/null": json.dumps(payload, ensure_ascii=False, separators=(",", ":")),
        # Everything but the season records, which are most of DATA and which a
        # page that only needs names and stations has no use for.
        "/*__ROSTER__*/null": json.dumps(
            {k: {f: x for f, x in v.items() if f != "seasons"} for k, v in payload.items()},
            ensure_ascii=False, separators=(",", ":")),
        "/*__GROUPS__*/null": json.dumps(tree, ensure_ascii=False, separators=(",", ":")),
        "/*__SEASON__*/null": json.dumps(season_spec(), separators=(",", ":")),
        "/*__TOTAL__*/0": str(len(registry)),
        "/*__NORMALS__*/null": json.dumps(
            normals({v["daily"] for v in payload.values() if v["live"] and v["daily"]}),
            separators=(",", ":")),
    }
    for tpl_name, out_name in PAGES:
        tpl = os.path.join(HERE, tpl_name)
        if not os.path.exists(tpl):
            continue
        with open(tpl, encoding="utf-8") as f:
            html = f.read()
        for token, blob in blobs.items():
            html = html.replace(token, blob)
        with open(os.path.join(HERE, out_name), "w", encoding="utf-8") as f:
            f.write(html)
        print(f"{len(payload)} resorts -> {out_name}")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "build"
    if cmd == "build":
        build()
    else:
        sys.exit(__doc__)
