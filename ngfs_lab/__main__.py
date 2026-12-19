"""Command line.

    python -m ngfs_lab fetch            download the curated subset (needs internet)
    python -m ngfs_lab report           quality report, figures, briefing notes, key figures
    python -m ngfs_lab all              both
"""
from __future__ import annotations

import argparse
from pathlib import Path

from . import analysis as A
from . import briefing, figures, quality
from .catalog import tidy
from .config import PRIMARY, VINTAGES
from .fetch import fetch, load, metadata

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"


def load_tidy(vintage: str):
    return tidy(load(vintage), vintage)


def report(compare: str | None = "phase_4") -> None:
    new = load_tidy(PRIMARY)
    old = load_tidy(compare) if compare else None
    date = metadata(PRIMARY).get("downloaded_utc", "")[:10]
    found = quality.run_all(new, old, PRIMARY, compare or "")
    quality.to_markdown(found, DOCS / "data_quality_report.md",
                        f"Data-quality and usability report - NGFS {VINTAGES[PRIMARY]['label']} (data accessed {date})")
    figures.build_all(new, old, DOCS / "figures")
    briefing.write(new, old, DOCS, date)
    derived = ROOT / "data" / "derived"
    derived.mkdir(parents=True, exist_ok=True)
    A.key_indicators(new).to_csv(derived / "key_indicators_phase_5.csv", index=False)
    A.model_spread(new).to_csv(derived / "model_spread_phase_5.csv", index=False)
    if old is not None:
        A.vintage_comparison(old, new).to_csv(derived / "vintage_comparison.csv", index=False)
    print(f"Report written: {len(found)} findings, figures and briefing notes in docs/")


def main() -> None:
    ap = argparse.ArgumentParser(prog="ngfs_lab")
    ap.add_argument("command", choices=["fetch", "report", "all"])
    ap.add_argument("--vintage", choices=list(VINTAGES), help="fetch only this vintage")
    ap.add_argument("--compare", default="phase_4", help="vintage to compare with ('' to skip)")
    a = ap.parse_args()
    if a.command in ("fetch", "all"):
        for v in ([a.vintage] if a.vintage else list(VINTAGES)):
            fetch(v)
    if a.command in ("report", "all"):
        report(a.compare or None)


if __name__ == "__main__":
    main()
