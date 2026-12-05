"""Recalculate the single PostgreSQL reference point used on the plate."""
import csv
import json
import math
from collections import Counter
from pathlib import Path

import numpy as np


DATA = Path(__file__).resolve().parents[1] / "analysis"
MONTHS = [f"2025-{n:02}" for n in range(7, 13)] + [f"2026-{n:02}" for n in range(1, 7)]


def read(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def main():
    primary = read(DATA / "native" / "postgres_master_commits.csv")
    git_ids = {row["git_object_id"] for row in primary}
    assert len(git_ids) == len(primary) and all(r["committer_utc_date"][:7] in MONTHS for r in primary)
    first_entry = {}
    entries = read(DATA / "native" / "commitfest_entries.csv")
    counts = Counter(r["cf_id"] for r in entries)
    assert all(counts[c["cf_id"]] == int(c["records"]) for c in read(DATA / "native" / "commitfest_catalog.csv"))
    for row in entries:
        key, day = row["patch_id"], row["entered_utc"]
        first_entry[key] = min(day, first_entry.get(key, day))
    proposals = sum(day[:7] in MONTHS for day in first_entry.values())
    peers = [row for row in read(DATA / "05_参照仓训练输入.csv") if all(row[m] != "" for m in MONTHS)]
    quarterly = json.loads((DATA / "results.json").read_text())
    x = np.array([[1, math.log1p(int(r["git_commits"])), math.log1p(sum(int(r[m]) for m in MONTHS))]
                  for r in peers])
    y = np.log([float(r["openrank_average"]) for r in peers])
    target = np.array([1, math.log1p(len(primary)), math.log1p(proposals)])
    references = []
    for i in range(len(peers)):
        keep = np.arange(len(peers)) != i
        coeff = np.linalg.lstsq(x[keep], y[keep], rcond=None)[0]
        references.append(float(target @ coeff + (y[i] - x[i] @ coeff)))
    upper_order = min(len(peers), math.ceil((len(peers) + 1) * 0.95))
    score = math.exp(sorted(references)[upper_order - 1])
    result = {"name": "PostgreSQL", "db_engines_average": quarterly["reference"]["PostgreSQL"],
              "openrank_high_estimate": score, "official_master_commits": len(primary),
              "commitfest_first_registrations": proposals, "calibration_projects": len(peers),
              "upper_reference_level": 0.95, "eligible_in_measured_quadrant_statistics": False}
    (DATA / "postgres_point.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n")


if __name__ == "__main__":
    main()
