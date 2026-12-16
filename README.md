# Japan snowfall

English · [日本語](README.ja.md) · [繁體中文](README.zh-Hant.md)

Historical snowfall for Japanese ski resorts, taken from Japan Meteorological
Agency station records instead of resort marketing figures. A static site — no
build tooling, no dependencies, standard library only.

## Where it lives

<https://japan-snowfall.bill-chung.com/> — also reachable at
<https://billcchung.github.io/japan-snowfall/>.

Served by GitHub Pages from `main` at the repo root. Pushing to `main`
redeploys it; there is no build step. The custom domain comes from `CNAME`,
which Pages will delete from the branch if the domain is cleared in the repo
settings — leave the file alone unless you are changing the domain.

## Coverage

All 40 resorts have season records — 21 in Hokkaido, 19 on Honshu. The trip
planner and trends pages additionally need the daily cache, which is filled
per station by `daily`. The weekly workflow keeps both current.

If the workflow can't push, check **Settings → Actions → General → Workflow
permissions** is set to *Read and write*.

To run it locally instead:

```bash
python3 jma_snowfall.py discover
python3 jma_snowfall.py fetch
python3 jma_snowfall.py verify
python3 jma_snowfall.py daily
python3 jma_snowfall.py survey
python3 jma_snowfall.py live
python3 site.py build
```

Standard library only, and rate limited throughout because JMA asks people not
to hammer the site. `discover` is one request per prefecture, about 50.
`fetch` is one request per surface station but one *per year of record* per
AMeDAS station, roughly 1,400 in all. `daily` is one request per station-month:
about 14,000 from cold, and ~300 on a weekly run because cached months are
skipped. `survey` is one request per snow-recording station, about 350, and is
independent of the resort list — it uses JMA's annual (寒候年) tables, where a
station's whole record arrives in a single request. `live` is one request, for
JMA's AMeDAS station table. Pass resort names to `fetch` or `daily` to do a
subset; both ignore resorts belonging to another source.

## What's in the repo

| | |
|---|---|
| `resorts.json` | The resort registry — name, country, area, source, station. Source of truth. |
| `index.html` | Per-resort records. Generated — edit `template.html`. |
| `plan.html` | Multi-resort trip planner. Generated — edit `plan-template.html`. |
| `trends.html` | Season-by-season change per resort. Generated — edit `trends-template.html`. |
| `map.html` | Every snow-measuring station in Japan, mapped. Generated — edit `map-template.html`. |
| `live.html` | Current readings — what each resort reports from its own mountain, beside the nearest JMA station's — against the same date in recent seasons. Generated — edit `live-template.html`. |
| `*-template.html` | Markup for the five pages. `/*__DATA__*/null`, `/*__GROUPS__*/null`, `/*__SEASON__*/null` and `/*__TOTAL__*/0` are where the data lands; the live page takes `/*__ROSTER__*/null` (`DATA` without the season records) and `/*__NORMALS__*/null` instead. |
| `site.css`, `site.js` | Shared styling and shared behaviour — picker, date controls, stats, daily cache. Each page defines its own `renderPage()`; the live page uses only the helpers and the hover readout. |
| `i18n.js` | Language detection, the switcher, `T()` and the helpers that name resorts and months in the current language. Loaded first on every page. |
| `locales/en.js`, `ja.js`, `zh-Hant.js` | Every string the pages show, one flat key-to-text table per language. English is the source. |
| `i18n_check.py` | Fails if the three languages drift apart. See [Languages](#languages). |
| `jma_snowfall.py` | The Japan fetcher: `discover`, `fetch`, `verify`, `daily`, `survey`, `live`. Knows JMA and nothing else. |
| `site.py` | `build` — registry plus CSVs to HTML. Knows no weather service. |
| `data/*.csv` | One file per resort, one row per season. Generated. |
| `data/daily/*.json` | Daily new snow and snow depth, one file per station. Generated, cached. |
| `data/stations.json` | Season-by-season snowfall for every station in the country that records it, plus the whole network's coordinates. Feeds the map. |
| `data/live.json` | Each station's code, position and elevation in JMA's live AMeDAS feed, keyed like the daily cache. Written by `live`. |
| `reference.json` | Resort elevations, claimed annual snowfall, and each resort's position, which places the live page's forecast. |
| `resort_reports.py` | Fetches each resort's own snow report, writes `resort-reports.json`, and flags parsers that have gone quiet. See [Resort reports](#resort-reports). |
| `resort_history.py` | Appends those reports, and each station's deepest reading of the day, to a monthly record. See [The record](#the-record). |
| `resort_sources/*.py` | One small parser per resort, for that resort's own public page. |
| `.github/workflows/resort-reports.yml`, `.github/scripts/publish-data.sh` | Run the two above every two hours in daylight and publish the results to the `data` branch. |
| `fixtures/niseko_kutchan.csv` | The hand-transcribed Kutchan table. `verify` checks the scrape against it. |
| `seed_kutchan.py` | Prints that fixture to stdout: `python3 seed_kutchan.py > fixtures/niseko_kutchan.csv`. |

## Languages

The site is in English, Japanese (日本語) and Traditional Chinese (繁體中文). The
language is taken from `?lang=ja` / `?lang=zh-Hant` / `?lang=en` if present, then
from the visitor's last choice (kept in their browser), then from the browser's own
language setting, where any Chinese maps to Traditional. The switcher at the right
of the page navigation changes it in place without losing the selection, and the
page links carry the choice along.

All wording lives in `locales/*.js`, each a strict-JSON table inside an
`I18N.add("<code>", {...})` call. Static text in the templates carries
`data-i18n="key"` (or `data-i18n-attrs="attr:key"` for attributes) with the English
left in the markup, so the page still reads with scripts off; text built in script
goes through `T("key", {vars})`. `{name}` is a placeholder. A key with `.one` and
`.other` forms is a plural, chosen by `Intl.PluralRules` from `{n}`; Japanese and
Chinese need only `.other`. A key missing from the chosen language falls back to
English.

Run `python3 i18n_check.py` after touching any string. It fails on a key one
language lacks, placeholders that differ, a key the code asks for that does not
exist, and English in a template's markup that no longer matches `locales/en.js`.

Resort names and ski-area blurbs are data, not interface: `names` in `resorts.json`
and `areas_i18n` in `reference.json`, each keyed `ja` and `zh-Hant`. Anything left
out shows in English. Station names, prefectures and kana come from JMA in Japanese
and are shown as they are in every language, as is the `降雪の深さ…` label under each
page title. Region headings (`Hokkaido`, `Tohoku`, …) are in the locale files as
`area.<name>`.

To add a language: copy `locales/en.js` to `locales/<code>.js` and translate it, add
a `<script src="locales/<code>.js">` to each template, add the code to `LANGS` and
`normalise()` in `i18n.js`, add its `names` and `areas_i18n`, and a font rule in
`site.css` if the default faces lack its script.

## The live page

`live.html` is the one page the repo's data alone doesn't drive. The browser
reads JMA's AMeDAS feed directly — the files behind JMA's own AMeDAS map, served
with `Access-Control-Allow-Origin: *` — so no server sits in the path of the JMA
figures. Opening the page shows the latest observation, and it asks again every
minute. What the resorts themselves report arrives separately; see
[Resort reports](#resort-reports).

- `latest_time.txt` names the newest observation. The page asks rather than
  working it out, because a file that does not exist yet is a 404 that JMA's CDN
  holds on to.
- `map/<stamp>.json` is every station at one 10-minute step. Snow depth and
  snowfall appear only in the files stamped on the hour, so the page reads two:
  the newest, for temperature and wind, and the newest on-the-hour one.
- `point/<code>/<date>_<hh>.json` is one station, three hours at a time. JMA keeps
  about eight days of them (checked: 7 days back is there, 9 days back is a 404),
  which caps the history chart at 7 days. Opening a resort fetches 9 files for
  24 hours, 25 for 3 days or 57 for 7 days; a file older than the newest never
  changes, so each is fetched once per visit and shared between ranges.
- Every value is `[reading, quality]`. Only quality 0 and 1 are readings; a 0
  with quality 6 is a gauge that is not reporting, and showing it as an empty sky
  would be wrong. JMA switches the snow gauges off outside the winter, so for
  much of the year the page says so instead.

The feed numbers stations with five-digit codes of its own, unrelated to the
`prec_no`/`block_no` pair the history uses. `jma_snowfall.py live` matches the
two by name and position and writes `data/live.json`; `site.py` hands each
resort's entry — code, position and elevation — to the page as `live` without
knowing what it means. The position and elevation are there so a forecast can be
asked for by place.

"Typical" is worked out by `site.py` (`normals()`) from the daily cache: for each
day of the season, the 10th, 50th and 90th percentile of snow depth within three
days of it across the last 20 complete seasons. That is about 70 KB in the page,
against megabytes of daily files fetched to read one day out of each. The cache
holds each day's deepest reading, so a live reading can sit a little under it.

The forecast is not JMA's. JMA's public forecast files carry weather, chance of
precipitation and temperature by region, but no snowfall amounts, so the page
asks Open-Meteo for JMA's own numerical model (`jma_seamless`). It asks at the
resort's own position and mid-mountain height when `reference.json` has both
elevations and a position (all 40 resorts now), and otherwise at the station's position
and elevation — one request for everything, kept in the browser for an hour,
and retried no more than every five minutes after a failure. The difference is
large where the mountain stands far above its station: on the 16 December run the
same model gave about 4 cm over three days at Kiroro's 148 m station and 20–26 cm at 875 m.
Open-Meteo's free tier is for non-commercial use and asks for attribution
(CC BY 4.0), which the page footer gives; a site with real traffic would need
their paid plan or its own copy of the data. Only hours still ahead are summed,
so what has already fallen today is not counted as forecast, and the model's odd
small negative amount is clamped to zero.

## Resort reports

The stations are in valley towns, so the live page also shows what each resort
says about its own mountain. `resort_reports.py` runs one parser from
`resort_sources/` per resort against that resort's **own** public page — never
an aggregator — and writes `resort-reports.json`: depth, new snow in 24 hours,
season total and temperature, each at the positions the page itself labels
(`top`, `mid`, `base`) or as `site` for a single figure the page does not place,
with the time the page states, its URL, and a note.

Browsers cannot read those pages (none sends a CORS header), so a workflow runs
the fetcher every two hours from 06:17 to 20:17 JST and publishes the files to the
`data` branch, which `raw.githubusercontent.com` serves with
`Access-Control-Allow-Origin: *`. Nothing goes to `main`, so the site does not
redeploy, and the branch's history is also a record of every run. A resort whose
page fails keeps its last good entry. `resort-reports.json` in a working tree is
gitignored. To run it by hand: `python3 resort_reports.py` (or Actions → Resort
reports → Run workflow, which `gh workflow run resort-reports.yml` also does).

What the page does with it:

- A resort that reports gets its own figures in the first three columns, with the
  position and time underneath. One that does not — or whose report is older than
  30 hours, or, for a page that states no time, whose figures have not changed in
  72 hours — gets the JMA station's, labelled "station". The station's own columns
  follow, so the gap between valley and mountain is on the table.
- A page that lists stations updating at different times is stamped with the oldest
  of the stations it shows, and a station more than 30 hours behind is left out.
- Figures outside plausible limits (a depth over 15 m, a temperature under −50 °C)
  are dropped as typos, and a "24 h" figure that is negative is not a snowfall.

Of the 40 resorts, about thirty publish figures a parser can read. Checked on
16 December 2026, these publish nothing usable and show the station: Akan,
Engaru, Kitami, Lotte Arai (its slope guide is behind encrypted, bot-protected
calls), Nasu (both ski areas have closed), Nukabira, Shimokawa and Tokachidake.
Three more have a parser that the `DISABLED` table in `resort_reports.py` keeps
off, each with its reason: Furano (Seibu Prince's site policy could not be read),
Aomori Spring (its terms prohibit republishing) and Shiga Kogen (no timestamp, and eight
areas show placeholder zeros). `robots.txt` was read for every source and none
forbids the page used. The fetcher identifies itself and makes one request per
page a couple of hours apart; if a resort asks for it to stop, delete its file.

To add a resort, write `resort_sources/<key>.py` (underscores for hyphens)
exposing `URL`, `NAME` and `fetch(get)`; the docstring of `resort_reports.py` is
the contract. Every parser here was checked against its live page by a second
reader, and the pages mislead in ways worth knowing before you write the next:
a single figure with no stated position, one timestamp over stations that update
on different days, a "24 h" that is really "since last night", a snowflake icon
with a number that could be depth or new snow.

### The record

`resort_history.py` keeps what the reports said, so the live page can draw a
trend. It writes one file per month, `history/YYYY-MM.json`, on the same branch:

- **`resorts`**: for each resort, a record each time its figures *change*, stamped
  with the time the page gives (else the run that first saw the figures) and never
  earlier than the record before it. An unchanged figure adds nothing, so a flat
  stretch on the chart is a figure that held, and a season is well under a megabyte.
- **`stations`**: each JMA station's deepest reading of each JST day, from the
  hourly map files, so the valley gauge can be drawn beside the mountain.

The page reads the current and earlier months when a resort is opened (7 days, 30
days or the season so far), draws each position's figure as a step that holds until
the next report, and ends the line a day after the last report if the resort has
gone quiet rather than drawing it across the silence.

The same run keeps the pipeline honest. Each resort's entry carries `figures_at`,
the last run in which its parser returned any figure at all. A parser that once had
numbers and returns none for three to fourteen days raises a warning on the
Actions run — a page that has changed shape looks, from outside, just like a resort
in pre-season — and the run's summary page lists every resort's state. After two
weeks the warnings stop, on the assumption that the season has ended.

## Adding a country

`site.py` never opens a source-specific index or code table, so a second
country needs a fetcher and registry entries, not changes here.

1. Add entries to `resorts.json` with your own `source` and whatever `station`
   object your service needs.
2. Write a fetcher that produces, per resort, `data/<resort>.csv` with these
   columns: `resort, source, station, station_id, station_m, region, season,
   oct, nov, dec, jan, feb, mar, apr, may, season_total_cm, incomplete, note`.
   `station_m` may be blank. `season` is `YYYY/YY`.
3. Optionally write `data/daily/<source>-<station_id>.json`, keyed `"YYYY-MM"`,
   each holding `snow` and `depth` arrays of one value per day. Without it the
   resort appears on the records page but not the planner or trends.
4. Run `python3 site.py build`.

`station_id` need only be unique within a source — the daily filename is
namespaced, so two services may number stations however they like.

The live page is Japan-only. Its readings come from a JMA feed that
`live-template.html` addresses by URL, and `data/live.json` is a JMA mapping.
A resort without a `live` code is left out of that page, so a second country's
resorts appear everywhere else and simply don't appear there — they would need
a feed of their own, and a few lines in the template to read it.

Two things are still Northern-hemisphere only. The season runs 1 Oct – 31 May
and is defined in one place (`SEASON_MONTHS` in `site.py`, emitted into each
page), but the season-year rule assumes a winter that straddles New Year, so a
Southern-hemisphere resort would need that generalised. And `verify` only
checks Japan; a second source should bring its own anchor.

## Reading the numbers

The element is 降雪の深さ月合計 — daily new-snow depth summed over the month. Not
snowpack depth (最深積雪), and not the cumulative figure resorts advertise.

JMA files snow by 寒候年, the cold-season year running 1 August to 31 July, so a
ski season spans two rows of the source table: October through December from
one calendar year, January through May from the next. Read the table naively
and every season total comes out wrong. The script handles it.

The season runs 1 October to 31 May — wider than Japan needs, so that the Alps
and the Rockies fit without migrating every stored file later. October and May
are simply near-zero at most Japanese stations.

Stations sit in the valley town, not on the mountain. Kutchan's station is about
a kilometre below the Niseko summit; Hakuba's is near the Happo base; Zao's is
down in Yamagata city. Compare a resort against its own history confidently,
against other resorts loosely. The site shows each station's elevation gap so
you can judge for yourself.

The Niseko series is validated against Ski Asia's published figures — 751 cm for
2025/26, 685 cm for 2019/20, 2,019 cm for 1969/70, 849 cm for the last-ten
average. All exact, and `verify` checks all 73 seasons against a hand
transcription on every run.

Those published figures are November to April, so they are what the site's
Nov–Apr columns sum to rather than its season total. Since the season widened
to October–May the two differ where October or May saw snow — 2025/26 is 751 cm
Nov–Apr and 752 cm across the full season. Across every Japanese resort October
contributes 0.21% of all recorded snowfall and May 0.16%; the columns are there
for the Alps and the Rockies, not for Japan.

## Known weak spots

**The live feed is not a documented API.** It is what JMA's own AMeDAS map
reads, found by looking, and JMA may change or withdraw it without notice. The
page treats every value as possibly absent and says so when the feed stops
answering; no other page depends on it. Snow depth is a gauge reading, and the
new-snow figures are JMA's arithmetic on how it changes, so settling and melt
keep them below what a snow board would show. And because the history stores
each day's *deepest* reading, a live reading taken after the day's peak is
compared against a slightly generous yardstick.

**Forecast snowfall runs low.** Checked against the daily record: for the 37
resort stations over Dec–Feb 2025/26, JMA's model (`jma_seamless`, as archived
by Open-Meteo's historical-forecast API) reported a median 0.45× of the snowfall
each station measured — 0.16× at 能生 to 0.67× at 酸ケ湯 — while its day-by-day
correlation with the station had a median of 0.76. ECMWF's IFS (`ecmwf_ifs025`)
came out at 0.51× and 0.73. So the model finds the snowy days far better than
it sizes them. The page shows the raw figures with that note beside them rather
than scaling them by a factor that varies this much from station to station; if
you want a calibrated figure the per-station ratios are the place to start, with
the caveat that they come from one winter.

**Resort figures are the resort's.** They are entered by hand or read from the
resort's own gauges, at positions that differ from one resort to the next, and a
page does not always say what period its "new snow" covers. The page shows what
the page says, with its position and time, and drops anything old; it does not
reconcile it with the stations, and it does not vouch for it. Hakkoda's base
temperature (6 °C against −5 °C at the summit) is as the resort publishes it.

**The record is young and coarse.** It began on 16 December 2026 and nothing
earlier can be recovered. A resort is recorded only when its figures change, so
how long a value held is visible but how often the page was checked is not. The
station line is the deepest reading the runs saw — every two hours in daylight — so
a peak in the night can be missed.

**Some elevations are weaker than others.** The first 29 resorts' come from one
published comparison. The other eleven were found on 16 December 2026: operators'
own figures for Kokusai, Racey and Sounkyo, otherwise Wikipedia, ski-guide sites or
the Forestry Agency, each checked against national terrain height at the lift ends.
Shimokawa's two numbers are terrain height alone, as no one publishes them, and it
is a rope tow on a small hill. Tokachidake has no lifts, so its range is the
ski-touring terrain above the onsen. Nukabira's is its lower area only, and Racey's
is its published range while the summit gondola is shut this season.

**The mid-mountain forecast has nothing to be tested against.** The 0.45× above
was measured at valley stations. No gauge measures snowfall at a resort's
mid-mountain height, so the amounts there are an indication; the resorts'
reports, kept in the `data` branch's history, will allow a back-test once there
are enough of them.

**Shiga Kogen** borrows Nozawa Onsen's station, 750 m lower and across the ridge.
There is no station on the plateau. Treat it as a placeholder or drop it from
`resorts.json`.

**The two station kinds need different endpoints.** Surface stations publish
`monthly_s3.php?view=p6`, every year of record in one table. AMeDAS stations
have no equivalent — their station index offers only `annually_a.php` and the
`nml_amd_*` normals — so they go through `monthly_a1.php?year=YYYY`, one
request per calendar year. Column position is read from the end of the row,
because stations that skip wind, temperature or sunshine emit fewer columns;
the three 雪 columns are always last.

**Daily tables split the same way but behave better.** Surface stations use
`daily_s1.php?year=&month=`, AMeDAS uses `daily_a1.php`. Unlike the monthly
tables these are a fixed width per kind — 21 columns and 18 — because an
element a station does not measure comes back as `///` rather than being
dropped. Snow is counted from the end: surface rows carry two trailing 天気概況
cells, so new snow is at `-4` and depth at `-3`, against `-2` and `-1` for
AMeDAS. Daily sums reconcile exactly with the monthly totals; that is the
cheapest check that the right column is being read.

**JMA omits a closing `</td>`** on the year cell of the surface monthly table,
so a naive `<td>…</td>` match merges the year with the January value and every
row fails its column count. `cells()` splits on opening tags for that reason.
If a table ever parses to zero rows, check that first.

**A quarter of the network's snow stations are historical.** 26 of the 336 on
the map stopped reporting before 2020, four of them in 1997, and their records
are not marked as closed anywhere in the source. Any figure computed over "the
last N years of the record" therefore compares live stations against dead ones
— which is why `survey` stores the whole series and the map averages over a
season window you pick, dropping stations that have fewer than five seasons
inside it.

**Station discovery** parses JMA's `viewPoint(...)` calls on the region maps. If
that markup changes there's a fallback that scrapes bare block numbers, but it
loses the station names, so `fetch` will then report stations missing.

## Adding a Japanese resort

One entry in `resorts.json` giving the station's exact Japanese name and its
region code, plus `names` with the Japanese and Traditional Chinese name (see
[Languages](#languages); it falls back to English if left out). Grep `station_index.json` after `discover` to find it, and check
the station's `"snow"` flag is `true` — plenty of AMeDAS stations report wind
and temperature but no snow, and `fetch` will refuse rather than write an empty
series. Registry order is display order.

Data attribution in [ATTRIBUTION.md](ATTRIBUTION.md).
