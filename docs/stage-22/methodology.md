# Methods and data dictionary

The portfolio uses the Stage 18 SQLite research database and the Stage 20 discourse and counter-evidence CSVs. The public summary contains counts, reporting years, production values, and reporting-status labels. Rebuild it from the private inputs using the commands below.

## Evidence workflow

1. Validate the SQLite file and its declared foreign keys with SQLite integrity checks. Open the database in read-only mode.
2. Use the reconciled national production table, preserving the reporting status and missing values. The production unit is tonnes of contained lithium. The observations come from successive USGS reporting editions, so estimates can change when later releases revise them.
3. Count mine observations by project and climate justice records by dimension. The first denominator is the observation table, and the second is the coded climate justice evidence table. Counts reflect coverage and the research coding structure. Multiple records may draw on one document.
4. Reconcile the discourse CSV against SQLite by excerpt ID, actor, primary code, and canonical source IDs. Count excerpts by their assigned broader theme. Verify counter-evidence rows against the full discourse CSV before reporting their count.
5. Export aggregate fields only. The inputs, excerpts, private archive locations, and document files stay outside the release.

## Public fields

| Field | Grain and meaning |
| --- | --- |
| `production[].year` | Calendar reporting year |
| `production[].tonnes` | Tonnes of contained lithium, with JSON null for unavailable values |
| `production[].status` | Reporting status from the reconciled series |
| `mine_records` | Number of recorded observations by project |
| `justice_records` | Number of evidence records by coded justice dimension |
| `discourse_themes` | Number of coded excerpts by assigned broader theme |
| `discourse.excerpts` | Number of unique excerpt IDs |
| `discourse.actor_labels` | Number of distinct actor labels as coded |
| `discourse.counter_evidence` | Number of excerpts in the verified counter-evidence subset |

The mine and justice counts use different types of records. The discourse corpus describes the selected excerpts, with actor labels retained as coded. Use original source citations and verification outcomes when making substantive claims.

## Reproduce locally

Python 3 with the standard library is sufficient. Run these commands from the repository root and substitute the paths to the private inputs.

```text
python src/stage_22/build_public_summary.py --sqlite PRIVATE.sqlite --discourse Stage_20_Discourse_Analysis.csv --counter-evidence Stage_20_Counter_Evidence.csv --output docs/stage-22/summary.json
python src/stage_22/render_portfolio.py docs/stage-22/summary.json docs/stage-22/index.html
```
