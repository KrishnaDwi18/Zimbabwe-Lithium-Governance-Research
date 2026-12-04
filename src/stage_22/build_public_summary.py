"""Create the public Stage 22 aggregates. Inputs remain local."""
import argparse
import csv
import json
import sqlite3
from collections import Counter
from pathlib import Path


def csv_records(path):
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def build(database, analysis, counter):
    analysis_rows, counter_rows = csv_records(analysis), csv_records(counter)
    excerpts = {row["evidence_id"]: row for row in analysis_rows}
    counter_ids = {row["evidence_id"] for row in counter_rows}
    if "" in excerpts or len(excerpts) != len(analysis_rows):
        raise ValueError("Each discourse excerpt must have one unique evidence ID.")
    if len(counter_ids) != len(counter_rows) or not all(
        excerpts.get(row["evidence_id"]) == row for row in counter_rows
    ):
        raise ValueError("Counter-evidence must match a unique subset of the discourse CSV.")
    fields = ("evidence_id", "actor", "primary_code", "canonical_source_ids")
    with sqlite3.connect(database.resolve().as_uri() + "?mode=ro", uri=True) as db:
        if db.execute("PRAGMA integrity_check").fetchall() != [("ok",)]:
            raise ValueError("SQLite integrity check failed.")
        if db.execute("PRAGMA foreign_key_check").fetchone():
            raise ValueError("SQLite foreign key check failed.")
        discourse = db.execute("SELECT " + ", ".join(fields) + " FROM raw_discourse").fetchall()
        if len(discourse) != len(excerpts) or set(discourse) != {
            tuple(row[key] for key in fields) for row in analysis_rows
        }:
            raise ValueError("Discourse IDs, actors, codes, or source references differ from SQLite.")
        production = db.execute(
            "SELECT year, contained_li_tonnes, original_status FROM raw_national_production ORDER BY year"
        ).fetchall()
        mines = db.execute(
            "SELECT p.project_name, COUNT(*) FROM mine_observations AS m "
            "JOIN projects AS p USING (project_id) GROUP BY p.project_name "
            "ORDER BY COUNT(*) DESC, p.project_name"
        ).fetchall()
        justice = db.execute(
            "SELECT justice_dimension, COUNT(*) FROM raw_climate_justice "
            "GROUP BY justice_dimension ORDER BY COUNT(*) DESC, justice_dimension"
        ).fetchall()
    themes = Counter(row["broader_theme"] for row in analysis_rows)
    return {
        "production": [dict(year=y, tonnes=v, status=s) for y, v, s in production],
        "mine_records": dict(mines),
        "justice_records": dict(justice),
        "discourse_themes": dict(sorted(themes.items(), key=lambda item: (-item[1], item[0]))),
        "discourse": {
            "excerpts": len(excerpts),
            "actor_labels": len({row["actor"] for row in analysis_rows}),
            "counter_evidence": len(counter_ids),
        },
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sqlite", type=Path, required=True)
    parser.add_argument("--discourse", type=Path, required=True)
    parser.add_argument("--counter-evidence", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = build(args.sqlite, args.discourse, args.counter_evidence)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
