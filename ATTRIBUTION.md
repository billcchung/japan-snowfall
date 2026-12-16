# Data attribution

**Snowfall and snow depth** — Japan Meteorological Agency, 過去の気象データ検索
(https://www.data.jma.go.jp/stats/etrn/). Elements: 降雪の深さ月合計 and
降雪の深さ日合計, the sum of daily new-snow depth in centimetres over a month and
over a day, plus 最深積雪, the depth lying on the ground, used by the trip
planner. JMA publishes its observation data for reuse; keep the attribution
visible, which every page footer does. JMA revises historical values
retrospectively, so figures here are current as of the last workflow run, not
permanent.

**Live readings** — Japan Meteorological Agency, AMeDAS observations
(https://www.jma.go.jp/bosai/amedas/), read by the visitor's browser on the live
page and never stored in this repository. Snow depth, new-snow depth over 1, 6
and 24 hours, temperature and wind. The page reorders, filters and compares them
with the history above, which is processing, and says so in its footer.

**Resort reports** — each resort's own public snow report: the page each figure on
the live page links to from the resort's detail. The figures are the resorts';
this site fetches them a few times a day (`resort_reports.py`, published to the
repository's `data` branch), shows them with the time the resort gave and a link
to the source, and changes nothing but dropping implausible values and reports
more than a day old. Each resort's `robots.txt` was read and none forbids the page
used. Where a resort's terms were unreadable or prohibit republishing, its parser
is switched off (`DISABLED` in `resort_reports.py`). A resort that would rather not
appear can say so in an issue and its parser will be removed.

**Forecasts** — Open-Meteo.com (https://open-meteo.com/), licensed CC BY 4.0,
serving the output of JMA's numerical weather model (`jma_seamless`) at each
resort's position and mid-mountain height where reference.json has them, and
otherwise at the JMA station's position. Read by the visitor's browser on the live
page and never stored in this repository. Open-Meteo's free API is for
non-commercial use; a busier site would need their paid plan.

**Resort positions** — OpenStreetMap contributors (https://www.openstreetmap.org/copyright,
ODbL), via Nominatim, once, to place each ski area to about a kilometre for the
forecast. Checked against Open-Meteo's terrain height at the same point.

**Resort elevations and claimed annual snowfall** — Powderhounds, "Japan ski
resort statistics comparison". Used in `reference.json` for context only. The
claimed figures are resort marketing numbers and are not observations; they are
shown on the site precisely so the gap against the station record is visible.
Resorts added after that source was compiled had null elevations until 16
December 2026; see the next entry. Their claimed snowfall is still null — null
there means not looked up, not zero.

**Elevations of eleven resorts added later** (Sapporo Kokusai, Otaru Tenguyama,
Mt. Racey, Nayoro Piyashiri, Shimokawa, Sounkyo Kurodake, Tokachidake, Engaru
Rock Valley, Kitami/Happodai, Akan Kohan, Nukabira) — the operators' own pages
where they state a figure (Sapporo Kokusai's course map, Yubari Resort, Rinyu
Kanko), otherwise Japanese Wikipedia (CC BY-SA; only the elevation facts were
taken), the Forestry Agency, and the ski-guide sites hokkaidodo.jp, SnowJapan and
SURF&SNOW. Each was checked against the Geospatial Information Authority of
Japan's terrain height at the lift ends; no text or images were copied. The
exceptions are listed in `reference.json`'s `_source`: Shimokawa's two figures
are terrain height alone, Tokachidake's is ski-touring terrain, Nukabira's is its
lower area, and Racey's is the published range though its summit gondola is shut
this season.

**Validation reference** — Ski Asia's Niseko snowfall page
(https://skiasia.com/snowfall/niseko/) was used to check that this project reads
JMA's cold-season tables correctly. No data was copied from it.

The code in this repository is yours to do what you like with. The observation
data belongs to JMA.
