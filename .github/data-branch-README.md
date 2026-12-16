# data

Not code. This branch is written by the `Resort reports` workflow on `main` and
read by the live page of https://japan-snowfall.bill-chung.com/ through
raw.githubusercontent.com. It holds no source, so it never triggers a deploy.

| File | What it is |
| --- | --- |
| `resort-reports.json` | What each resort reports from its own public page, as of the last run (every two hours, 06:17–20:17 JST). |
| `history/YYYY-MM.json` | A running record: a resort's figures each time they changed, and each JMA station's deepest reading of the day. |

Each commit is one run, so `git log` is also a record of every report. The code,
the file formats and the reasons a resort is left out are in the main branch's
`README.md` ("Resort reports") and in `resort_reports.py` / `resort_history.py`.
