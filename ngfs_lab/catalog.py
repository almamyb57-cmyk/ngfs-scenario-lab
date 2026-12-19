"""Turn raw IAMC rows into a tidy, documented table.

Adds: model family and kind, NiGEM channel (transition / physical / combined),
measure type (level, % or absolute difference from baseline), clean region and
scenario labels, and a flag for outputs affected by the retraction of
Kotz et al. (2024), following the NGFS notice to users of Phase V.
"""
from __future__ import annotations

import re

import pandas as pd

from .config import CATEGORY, SHORT

CHANNEL_SUFFIXES = ["(combined(no bus))", "(combined)", "(physical)", "(transition)"]

# Scenario labels returned by the API that differ from the official names.
SCENARIO_FIXES = {"Below 2?C": "Below 2°C"}


def family(model: str) -> str:
    inner = re.search(r"\[(.*)\]", model)
    m = inner.group(1) if inner else model
    for key, fam in [("GCAM", "GCAM"), ("MESSAGE", "MESSAGEix-GLOBIOM"), ("REMIND", "REMIND-MAgPIE"),
                     ("Climate Analytics", "Climate Analytics")]:
        if key in m:
            return fam
    return m


def kind(model: str) -> str:
    if model.startswith("NiGEM"):
        return "NiGEM"
    if model.startswith("Downscaling"):
        return "Downscaled IAM"
    if "IntegratedPhysicalDamages" in model:
        return "IAM with integrated physical damages"
    return "IAM"


def split_channel(variable: str) -> tuple[str, str]:
    for suf in CHANNEL_SUFFIXES:
        if variable.endswith(suf):
            return variable[: -len(suf)], suf[1:-1]
    return variable, "level"


def measure(unit: str) -> str:
    u = str(unit)
    if u.startswith("% difference"):
        return "% deviation from baseline"
    if u.startswith("Abs. difference"):
        return "pp deviation from baseline"
    return "level"


def clean_region(region: str) -> str:
    r = region.split("|")[-1]
    return {"FRA": "France"}.get(r, r)


def retraction_flag(vintage: str, model: str, variable: str, channel: str) -> str:
    """Reason why a Phase V output is affected by the Kotz et al. (2024) retraction, or ''.

    NGFS notice (2025): affected are (i) all outputs of the REMIND-MAgPIE
    'Integrated Physical Damages' scenarios, (ii) NiGEM 'physical' and 'combined'
    outputs, (iii) post-processed or downscaled GDP damage outputs from the damage
    function, incl. variables labelled 'Kotz-Wenz'. Earlier vintages are not affected.
    """
    if vintage != "phase_5":
        return ""
    if "IntegratedPhysicalDamages" in model:
        return "REMIND-MAgPIE integrated physical damages run"
    if model.startswith("NiGEM") and channel in ("physical", "combined", "combined(no bus)"):
        return f"NiGEM '{channel}' channel includes chronic physical damages"
    if "Kotz-Wenz" in variable or "chronic physical risk damage estimate" in variable:
        return "Post-processed chronic damage function output"
    return ""


def tidy(raw: pd.DataFrame, vintage: str) -> pd.DataFrame:
    d = raw.copy()
    d["vintage"] = vintage
    d["scenario_raw"] = d["scenario"]
    d["scenario"] = d["scenario"].replace(SCENARIO_FIXES)
    d["family"] = d["model"].map(family)
    d["kind"] = d["model"].map(kind)
    parts = d["variable"].map(split_channel)
    d["base_variable"] = parts.str[0]
    d["channel"] = parts.str[1]
    d["measure"] = d["unit"].map(measure)
    d["region_label"] = d["region"].map(clean_region)
    d["category"] = d["scenario"].map(CATEGORY).fillna("Reference")
    d["scenario_short"] = d["scenario"].map(SHORT).fillna(d["scenario"])
    keys = d[["model", "variable", "channel"]].drop_duplicates()
    keys["retraction"] = [retraction_flag(vintage, m, v, c) for m, v, c in keys.itertuples(index=False)]
    d = d.merge(keys, on=["model", "variable", "channel"], how="left")
    d["affected_by_retraction"] = d["retraction"] != ""
    return d
