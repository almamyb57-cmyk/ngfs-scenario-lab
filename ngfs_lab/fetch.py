"""Download the curated NGFS subset with pyam and cache it locally (long format).

    python -m ngfs_lab fetch                 # all vintages in config.VINTAGES
    python -m ngfs_lab fetch --vintage phase_5
"""
from __future__ import annotations

import json
import time
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

from . import config

CACHE = Path(__file__).resolve().parents[1] / "data" / "cache"


def cache_path(vintage: str) -> Path:
    return CACHE / f"{vintage}.csv.gz"


def _read_block(database: str, query: dict) -> pd.DataFrame:
    import pyam  # imported lazily: the analysis code runs without it

    df = pyam.read_iiasa(database, **query)
    if df.empty:
        return pd.DataFrame()
    long = df.data  # model, scenario, region, variable, unit, year, value
    return long


def fetch(vintage: str, blocks: list[str] | None = None, retries: int = 3) -> pd.DataFrame:
    spec = config.VINTAGES[vintage]
    frames = []
    for name, query in config.BLOCKS.items():
        if blocks and name not in blocks:
            continue
        for attempt in range(1, retries + 1):
            try:
                part = _read_block(spec["database"], query)
                break
            except Exception as exc:  # network hiccups on the public API
                if attempt == retries:
                    raise
                print(f"  {name}: attempt {attempt} failed ({exc!s:.80}), retrying")
                time.sleep(5 * attempt)
        part["block"] = name
        frames.append(part)
        print(f"  {vintage} / {name}: {len(part):,} rows")
    data = pd.concat(frames, ignore_index=True)
    CACHE.mkdir(parents=True, exist_ok=True)
    # Full variable catalogue (names only, no data): used to compare vintages
    if not blocks:
        import pyam
        names = pyam.iiasa.Connection(spec["database"]).variables()
        pd.Series(sorted(names), name="variable").to_csv(CACHE / f"{vintage}.variables.csv", index=False)
    data.to_csv(cache_path(vintage), index=False, compression="gzip")
    meta = {
        "vintage": vintage, "database": spec["database"], "label": spec["label"],
        "downloaded_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "rows": int(len(data)), "blocks": {k: v for k, v in config.BLOCKS.items() if not blocks or k in blocks},
        "source": "NGFS Scenario Explorer hosted by IIASA, accessed with pyam",
    }
    try:
        import pyam
        meta["pyam_version"] = pyam.__version__
    except ImportError:
        pass
    (CACHE / f"{vintage}.meta.json").write_text(json.dumps(meta, indent=2, ensure_ascii=False))
    return data


def load(vintage: str) -> pd.DataFrame:
    p = cache_path(vintage)
    if not p.exists():
        raise FileNotFoundError(f"No cached data for {vintage}. Run: python -m ngfs_lab fetch --vintage {vintage}")
    return pd.read_csv(p)


def metadata(vintage: str) -> dict:
    p = CACHE / f"{vintage}.meta.json"
    return json.loads(p.read_text()) if p.exists() else {}
