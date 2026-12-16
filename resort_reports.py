#!/usr/bin/env python3
"""Snow conditions as each resort itself reports them.

The live page's figures come from JMA gauges in valley towns. Many resorts
publish their own depth, new snow and temperature for the mountain, so this
fetches those from each operator's public page and writes one JSON file the
page reads. Where a resort publishes nothing usable the page keeps showing the
gauge, so a missing entry is the normal "fall back to the region" case.

    python3 resort_reports.py                       # every enabled resort
    python3 resort_reports.py kiroro niseko         # just these
    python3 resort_reports.py --out out.json --previous old.json

One parser per resort in resort_sources/<key, '-' as '_'>.py, each with
    URL, NAME         the page to link and credit
    fetch(get) -> dict
and `get(url, headers=None, tries=3, timeout=30, encoding=None) -> str` supplied
here. A parser returns only what its page states, as numbers in cm / deg C:

    updated   ISO 8601 with +09:00 when the page gives a time, else None
    depth, new24, season, temp
              {"top": n, "mid": n, "base": n, "site": n}. top/mid/base only
              where the page labels the position; "site" is a figure the page
              does not place.
    elev      {"top": m, "base": m}, as the resort states them
    notes     anything a reader must know

`changed` is added here: when the figures last differed from the previous run.
A page that gives no time cannot be aged by its own stamp, so the reader ages
it by `changed` instead, and a figure that has stopped moving stops being shown.

A resort that fails keeps its last good entry (the reader judges age from
`updated` or `changed`), so one bad day upstream does not blank the table.
"""
import argparse
import datetime as dt
import gzip
import importlib.util
import io
import json
import os
import sys
import time
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCES = os.path.join(HERE, "resort_sources")
UA = ("japan-snowfall-bot/1.0 (+https://japan-snowfall.bill-chung.com/; "
      "polite hobby fetcher, one request per page every couple of hours)")
JST = dt.timezone(dt.timedelta(hours=9))
POSITIONS = ("top", "mid", "base", "site")

# Resorts we have a parser for but do not run, with the reason. Turn one on by
# deleting its line once the question in it is settled.
DISABLED = {
    "furano": "Seibu Prince's site policy could not be read (HTTP 403), so reuse is unverified",
    "aomori-spring": "its terms prohibit republishing site content; the page also gives no depth yet",
    "shiga-kogen": "the page has no timestamp and eight areas show placeholder zeros, so a stale "
                   "figure cannot be told from a current one",
}

# A figure outside these is a typo on the resort's page, not weather.
LIMITS = {"depth": (0, 1500), "new24": (0, 300), "season": (0, 3000), "temp": (-50, 40)}


def get(url, headers=None, tries=3, timeout=30, encoding=None):
    h = {"User-Agent": UA, "Accept-Encoding": "gzip", "Accept-Language": "en,ja;q=0.8"}
    h.update(headers or {})
    for attempt in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=timeout) as r:
                raw = r.read()
                if r.headers.get("Content-Encoding") == "gzip":
                    raw = gzip.GzipFile(fileobj=io.BytesIO(raw)).read()
                return raw.decode(encoding or r.headers.get_content_charset() or "utf-8", "replace")
        except Exception:
            if attempt == tries - 1:
                raise
            time.sleep(2 * (attempt + 1))


def key_of(filename):
    return filename[:-3].replace("_", "-")


def load(path):
    spec = importlib.util.spec_from_file_location("resort_source_" + os.path.basename(path)[:-3], path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def num(v):
    """A JSON-friendly number, or None. Booleans and NaN are not readings."""
    if isinstance(v, bool) or not isinstance(v, (int, float)) or v != v:
        return None
    return int(v) if v == int(v) else round(float(v), 1)


def clean(raw, now):
    """Keep only well-formed, plausible numbers from a parser's answer."""
    out = {}
    for k in ("url", "source", "notes"):
        if isinstance(raw.get(k), str) and raw[k].strip():
            out[k] = raw[k].strip()
    upd = raw.get("updated")
    try:
        t = dt.datetime.fromisoformat(upd) if isinstance(upd, str) else None
    except ValueError:
        t = None
    # A stamp in the future is a year inferred wrongly (a December date read in
    # January), and an unplaceable time is worse than none.
    out["updated"] = t.isoformat() if t and t.tzinfo and t <= now + dt.timedelta(hours=2) else None
    for field, (lo, hi) in LIMITS.items():
        src = raw.get(field)
        vals = {p: num(src.get(p)) for p in POSITIONS} if isinstance(src, dict) else {}
        vals = {p: v for p, v in vals.items() if v is not None and lo <= v <= hi}
        if vals:
            out[field] = vals
    elev = raw.get("elev")
    if isinstance(elev, dict):
        e = {p: num(elev.get(p)) for p in ("top", "mid", "base")}
        e = {p: v for p, v in e.items() if v is not None and 0 < v < 4000}
        if e:
            out["elev"] = e
    return out


def run(keys, previous, sleep=1.0, fetcher=get):
    now = dt.datetime.now(JST)
    stamp = now.isoformat(timespec="seconds")
    resorts, errors, skipped = {}, {}, {}
    for fn in sorted(os.listdir(SOURCES)):
        if not fn.endswith(".py") or fn.startswith("_"):
            continue
        key = key_of(fn)
        if keys and key not in keys:
            continue
        if key in DISABLED:
            skipped[key] = DISABLED[key]
            continue
        try:
            mod = load(os.path.join(SOURCES, fn))
            got = clean(mod.fetch(fetcher), now)
            got.setdefault("url", getattr(mod, "URL", None))
            got.setdefault("source", getattr(mod, "NAME", None))
            # A page with no figures (pre-season) is still a successful read;
            # the page then has nothing to show and falls back to the gauge.
            got["fetched"] = stamp
            prev = previous.get(key) or {}
            same = bool(prev) and all(got.get(f) == prev.get(f) for f in LIMITS)
            got["changed"] = prev.get("changed", stamp) if same else stamp
            # When the parser last returned any figure at all. A parser the page
            # has outgrown returns nothing, which looks like a resort in pre-season
            # unless something remembers it once had numbers.
            got["figures_at"] = stamp if any(f in got for f in LIMITS) else prev.get("figures_at")
            resorts[key] = {k: v for k, v in got.items() if v is not None}
        except Exception as e:                       # one bad site must not stop the rest
            errors[key] = f"{type(e).__name__}: {e}"[:200]
            if key in previous:
                resorts[key] = previous[key]
        time.sleep(sleep)
    return {"schema": 1, "generated": stamp, "resorts": resorts,
            "errors": errors, "disabled": skipped}


# A resort that had figures and now returns none for this long is more likely a
# parser the page has outgrown than a quiet resort; past the second figure it is
# assumed to be the end of the season and the warnings stop.
SILENT_FROM, SILENT_UNTIL = dt.timedelta(days=3), dt.timedelta(days=14)


def silent(resorts, now):
    """{key: whole days} for resorts that had figures and have returned none lately."""
    out = {}
    for key, r in resorts.items():
        at = r.get("figures_at")
        if not at:
            continue
        gap = now - dt.datetime.fromisoformat(at)
        if SILENT_FROM <= gap < SILENT_UNTIL:
            out[key] = gap.days
    return out


def summary(result, quiet):
    """A markdown table for the Actions run page: which parsers are working."""
    rows = ["| Resort | Depth | Page time | State |", "| --- | --- | --- | --- |"]
    for key in sorted(set(result["resorts"]) | set(result["errors"])):
        r = result["resorts"].get(key, {})
        d = r.get("depth")
        depth = " / ".join(f"{d[p]:g}" for p in ("base", "mid", "site", "top") if p in d) if d else "-"
        if key in result["errors"]:
            state = "failed: " + result["errors"][key].replace("|", "/")
        elif key in quiet:
            state = f"silent {quiet[key]} d"
        elif any(f in r for f in LIMITS):
            state = "ok"
        else:
            state = "no figures"
        rows.append(f"| {key} | {depth} | {(r.get('updated') or '')[5:16].replace('T', ' ') or '-'} | {state} |")
    for key, why in sorted(result["disabled"].items()):
        rows.append(f"| {key} | - | - | disabled: {why.replace('|', '/')} |")
    return "### Resort reports\n\n" + "\n".join(rows) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("keys", nargs="*", help="resort keys (default: all enabled)")
    ap.add_argument("--out", default=os.path.join(HERE, "resort-reports.json"))
    ap.add_argument("--previous", help="an earlier output; its entries are kept for resorts that fail now")
    ap.add_argument("--sleep", type=float, default=1.0, help="seconds between resorts")
    args = ap.parse_args(argv)

    previous = {}
    if args.previous and os.path.exists(args.previous):
        try:
            with open(args.previous, encoding="utf-8") as f:
                previous = json.load(f).get("resorts", {})
        except (OSError, ValueError):
            pass                                     # first run, or a damaged file

    result = run(set(args.keys), previous, args.sleep)
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, separators=(",", ":"), sort_keys=True)

    n = len(result["resorts"])
    with_depth = sum(1 for r in result["resorts"].values() if "depth" in r)
    print(f"{n} resorts written ({with_depth} with a depth), {len(result['errors'])} failed, "
          f"{len(result['disabled'])} disabled -> {args.out}")
    for k, msg in result["errors"].items():
        # GitHub turns this into a warning on the run without failing it.
        print(f"::warning title=resort report failed::{k}: {msg}")
    quiet = silent(result["resorts"], dt.datetime.fromisoformat(result["generated"]))
    for k, days in quiet.items():
        print(f"::warning title=resort silent::{k}: no figures for {days} days; "
              f"its page may have changed, or the season has ended")
    for k, why in result["disabled"].items():
        print(f"  disabled {k}: {why}")
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as f:
            f.write(summary(result, quiet))
    # Fail only when nothing at all came back: that is the network or a bad
    # deploy, not one resort's page changing.
    if args.keys == [] and n == 0:
        sys.exit("no resort produced a report")


if __name__ == "__main__":
    main()
