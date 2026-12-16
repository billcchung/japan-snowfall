#!/usr/bin/env python3
"""A running record of what each resort reports, and of the JMA station beside it.

resort_reports.py says what the resorts report now. This keeps it, so the live
page can draw a trend instead of a single moment.

    python3 resort_history.py --reports resort-reports.json --dir history

One file per month, <dir>/YYYY-MM.json:

    {"schema": 1, "month": "2026-12",
     "resorts":  {key: [{"t": ISO, "depth": {...}, "new24": {...}, "season": {...}, "temp": {...}}, ...]},
     "stations": {"2026-12-16": {"16126": 35, ...}}}

resorts   a record is added only when the figures differ from the resort's last
          record. It is stamped with the time the page gives, else with the run
          that first saw those figures; times never run backwards. Positions
          are the same keys as the reports (top / mid / base / site).
stations  the deepest reading of each JST day at each station in data/live.json,
          from JMA's hourly map files, so the trend can set the valley gauge
          beside the mountain. The runs are every two hours in daylight, so a
          night-time peak can be missed: this is what the runs saw.

Months are append-only apart from the station maxima, so the files stay small
(a season of reports is well under a megabyte) and a month is fetched once.
"""
import argparse
import datetime as dt
import glob
import json
import os
import sys

from resort_reports import JST, get

HERE = os.path.dirname(os.path.abspath(__file__))
FIELDS = ("depth", "new24", "season", "temp")
FEED = "https://www.jma.go.jp/bosai/amedas/data"


def month_of(t):
    return t.astimezone(JST).strftime("%Y-%m")


def parse(s):
    return dt.datetime.fromisoformat(s)


class Archive:
    """The month files in one directory, loaded when first touched."""

    def __init__(self, path):
        self.path = path
        self.months = {}
        self.dirty = set()
        os.makedirs(path, exist_ok=True)
        self.have = sorted(os.path.basename(p)[:-5] for p in glob.glob(os.path.join(path, "????-??.json")))

    def month(self, ym):
        if ym not in self.months:
            file = os.path.join(self.path, ym + ".json")
            try:
                with open(file, encoding="utf-8") as f:
                    self.months[ym] = json.load(f)
            except (OSError, ValueError):
                self.months[ym] = {"schema": 1, "month": ym, "resorts": {}, "stations": {}}
            if ym not in self.have:
                self.have = sorted(self.have + [ym])
        return self.months[ym]

    def last(self, key):
        """The newest record of a resort, however long ago it was."""
        for ym in reversed(self.have):
            series = self.month(ym)["resorts"].get(key)
            if series:
                return series[-1]
        return None

    def save(self):
        for ym in sorted(self.dirty):
            with open(os.path.join(self.path, ym + ".json"), "w", encoding="utf-8") as f:
                json.dump(self.months[ym], f, ensure_ascii=False, separators=(",", ":"), sort_keys=True)


def figures(r):
    return {f: r[f] for f in FIELDS if r.get(f)}


def add_reports(archive, reports, now):
    """Append a record for every resort whose figures moved. Returns how many."""
    added = 0
    for key, r in sorted(reports.get("resorts", {}).items()):
        fig = figures(r)
        if not fig:
            continue
        when = r.get("updated") or r.get("changed") or r.get("fetched")
        if not when:
            continue
        t = parse(when)
        if t > now + dt.timedelta(hours=2):          # a clock or a year read wrongly
            t = now
        last = archive.last(key)
        if last:
            if fig == figures(last):
                continue
            t = max(t, parse(last["t"]))             # time never runs backwards
        ym = month_of(t)
        archive.month(ym)["resorts"].setdefault(key, []).append(
            {"t": t.isoformat(timespec="seconds"), **fig})
        archive.dirty.add(ym)
        added += 1
    return added


def station_depths(codes, fetcher=get):
    """({code: depth cm}, JST date) from the newest on-the-hour JMA snapshot."""
    at = parse(fetcher(FEED + "/latest_time.txt").strip())
    hour = at.replace(minute=0, second=0, microsecond=0)
    snap = json.loads(fetcher(f"{FEED}/map/{hour.strftime('%Y%m%d%H0000')}.json"))
    out = {}
    for code in codes:
        v = (snap.get(code) or {}).get("snow")
        if v and v[0] is not None and v[1] in (0, 1):    # quality 0 and 1 are readings
            out[code] = v[0]
    return out, hour.astimezone(JST).strftime("%Y-%m-%d")


def add_stations(archive, depths, date):
    """Keep the day's deepest reading per station."""
    ym = date[:7]
    day = archive.month(ym)["stations"].setdefault(date, {})
    changed = 0
    for code, depth in depths.items():
        if code not in day or depth > day[code]:
            day[code] = depth
            changed += 1
    if changed:
        archive.dirty.add(ym)
    return changed


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--reports", default=os.path.join(HERE, "resort-reports.json"))
    ap.add_argument("--dir", default=os.path.join(HERE, "history"))
    ap.add_argument("--live", default=os.path.join(HERE, "data", "live.json"),
                    help="station codes to record the daily deepest reading for")
    ap.add_argument("--no-stations", action="store_true")
    args = ap.parse_args(argv)

    with open(args.reports, encoding="utf-8") as f:
        reports = json.load(f)
    archive = Archive(args.dir)
    now = parse(reports["generated"])

    added = add_reports(archive, reports, now)
    stations = 0
    if not args.no_stations:
        try:
            with open(args.live, encoding="utf-8") as f:
                codes = sorted({v["code"] for v in json.load(f).values()})
            depths, date = station_depths(codes)
            stations = add_stations(archive, depths, date)
        except Exception as e:                       # the resorts' records are still worth keeping
            print(f"::warning title=station depths::{type(e).__name__}: {e}")
    archive.save()
    print(f"{added} resort records added, {stations} station readings updated -> {args.dir}")


if __name__ == "__main__":
    main()
