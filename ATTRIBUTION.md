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

**Forecasts** — Open-Meteo.com (https://open-meteo.com/), licensed CC BY 4.0,
serving the output of JMA's numerical weather model (`jma_seamless`) at each
station's position. Read by the visitor's browser on the live page and never
stored in this repository. Open-Meteo's free API is for non-commercial use; a
busier site would need their paid plan.

**Resort elevations and claimed annual snowfall** — Powderhounds, "Japan ski
resort statistics comparison". Used in `reference.json` for context only. The
claimed figures are resort marketing numbers and are not observations; they are
shown on the site precisely so the gap against the station record is visible.
Resorts added after that source was compiled carry null elevations rather than
figures from an unnamed source — null there means not looked up, not zero.

**Validation reference** — Ski Asia's Niseko snowfall page
(https://skiasia.com/snowfall/niseko/) was used to check that this project reads
JMA's cold-season tables correctly. No data was copied from it.

The code in this repository is yours to do what you like with. The observation
data belongs to JMA.
