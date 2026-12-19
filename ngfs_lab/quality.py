"""Automated data-quality and usability checks on the NGFS scenario data.

Each finding has a severity:
  Issue    - the data delivered to users is likely wrong or inconsistent
  Caution  - the data is right, but easy to misuse
  Info     - a documented property users need to know
and a concrete suggestion, either for users or for the scenario documentation.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from . import analysis as A
from .fetch import CACHE

COLUMNS = ["id", "severity", "area", "finding", "evidence", "suggestion"]


def _f(i, sev, area, finding, evidence, suggestion):
    return dict(id=i, severity=sev, area=area, finding=finding, evidence=evidence, suggestion=suggestion)


def scenario_labels(d: pd.DataFrame) -> list[dict]:
    bad = d[d["scenario_raw"] != d["scenario"]]
    if bad.empty:
        return []
    pairs = bad.groupby(["scenario_raw", "scenario"]).size().reset_index(name="rows")
    ev = "; ".join(f"'{r.scenario_raw}' instead of '{r.scenario}' on {r.rows:,} rows" for r in pairs.itertuples())
    return [_f("Q01", "Issue", "Naming", "Scenario name loses its degree sign in the timeseries returned by the API",
               ev + ". The scenario index lists the correct name, so joins between data and metadata silently drop it.",
               "Serve UTF-8 consistently in the data endpoint; until then normalise labels after download (done here).")]


def retraction_exposure(d: pd.DataFrame) -> list[dict]:
    if not d["affected_by_retraction"].any():
        return []
    share = d["affected_by_retraction"].mean()
    by = d[d["affected_by_retraction"]].groupby("retraction").size().sort_values(ascending=False)
    ev = f"{share:.0%} of the rows in this extract. " + "; ".join(f"{k}: {v:,}" for k, v in by.items())
    return [_f("Q02", "Caution", "Physical risk", "A large part of the macro outputs depends on the retracted Kotz et al. (2024) damages",
               ev + ". The flag is not part of the data itself: users must read the notice to know.",
               "Add a machine-readable flag (meta indicator) on affected model/variable pairs in the Scenario Explorer.")]


def channel_dominance(d: pd.DataFrame) -> list[dict]:
    t = A.channel_decomposition(d, "France", 2050)
    t = t.dropna(subset=["combined"])
    if t.empty:
        return []
    lo, hi = t["physical_share_of_combined"].min(), t["physical_share_of_combined"].max()
    ev = (f"France, 2050, median of 3 models: the physical channel explains {lo:.0%} to {hi:.0%} of the combined GDP "
          f"deviation across scenarios (e.g. Net Zero 2050: combined {t.set_index('scenario').loc['Net Zero 2050', 'combined']:.1f}%, "
          f"transition only {t.set_index('scenario').loc['Net Zero 2050', 'transition']:.1f}%).")
    return [_f("Q03", "Caution", "Physical risk", "Headline 'combined' GDP losses are driven by the chronic physical channel",
               ev, "Report transition-only and physical impacts separately in user material while Phase VI is pending.")]


def nigem_additivity(d: pd.DataFrame, tol: float = 0.25) -> list[dict]:
    out = []
    gaps = []
    for sc in ["Net Zero 2050", "Below 2°C", "Nationally Determined Contributions (NDCs)",
               "Delayed transition", "Fragmented World"]:
        comb_ch = "combined(no bus)" if sc in ("Delayed transition", "Fragmented World") else "combined"
        t = A.nigem(d, A.GDP, "France", "transition")
        p = A.nigem(d, A.GDP, "France", "physical")
        c = A.nigem(d, A.GDP, "France", comb_ch)
        m = t.merge(p, on=["scenario", "year"], suffixes=("_t", "_p")).merge(c, on=["scenario", "year"])
        m = m[m["scenario"] == sc]
        if m.empty:
            continue
        gap = (m["median"] - (m["median_t"] + m["median_p"])).abs().max()
        gaps.append((sc, comb_ch, gap))
    if gaps:
        worst = max(gaps, key=lambda x: x[2])
        ev = "; ".join(f"{s} ({c}): max gap {g:.2f} pp" for s, c, g in gaps)
        sev = "Caution" if worst[2] > tol else "Info"
        out.append(_f("Q04", sev, "Consistency", "Transition + physical does not exactly add up to the combined GDP impact",
                      "France GDP, 2023-2050, median of 3 models. " + ev,
                      "Explain the interaction term in the documentation; users should not sum channels themselves."))
    return out


def duplicate_units(d: pd.DataFrame) -> list[dict]:
    n = d[(d["block"] == "nigem") & (d["base_variable"] == A.GDP) & (d["measure"] != "level")]
    w = n.pivot_table(index=["model", "scenario", "region", "channel", "year"], columns="unit", values="value")
    if w.shape[1] < 2:
        return []
    diff = (w.iloc[:, 0] - w.iloc[:, 1]).abs().max()
    return [_f("Q05", "Info", "Units", "GDP deviations are published twice, once per unit, with identical values",
               f"{w.shape[1]} units ({', '.join(w.columns)}); max difference between them {diff:.1e} pp.",
               "Users can keep one unit; the documentation could state that % deviations are unit-independent.")]


def carbon_price_conventions(d: pd.DataFrame) -> list[dict]:
    iam = d[(d["block"] == "iam_world") & (d["kind"] == "IAM") & (d["variable"] == "Price|Carbon")
            & (d["scenario"] == "Current Policies") & (d["year"] == 2030)]
    if iam.empty:
        return []
    v = iam.groupby("family")["value"].mean()
    ev = ", ".join(f"{k} {x:.1f}" for k, x in v.items()) + " US$2010/t CO2 (World, Current Policies, 2030)"
    return [_f("Q06", "Caution", "Comparability", "Models do not use the same carbon-price convention when no new policy is added",
               ev + ". Differences reflect how existing policies are represented, not a policy choice.",
               "Compare carbon prices across models as changes relative to Current Policies, not as levels.")]


def model_disagreement(d: pd.DataFrame, ratio: float = 2.0) -> list[dict]:
    s = A.model_spread(d)
    wide = s[s["high_to_low_ratio"] >= ratio]
    if wide.empty:
        return []
    ev = "; ".join(f"{r.indicator}: {r.low:,.0f} to {r.high:,.0f} {r.unit}" for r in wide.itertuples())
    return [_f("Q07", "Caution", "Model uncertainty", "The three IAMs disagree by a factor of 2 or more on key carbon prices",
               ev, "Always show the model range, not only one model or the median.")]


def coverage(d: pd.DataFrame) -> list[dict]:
    out = []
    iam_scen = set(d[d["block"] == "iam_world"]["scenario"])
    nigem_scen = set(d[d["block"] == "nigem"]["scenario"]) - {"Baseline"}
    missing = sorted(iam_scen - nigem_scen)
    if missing:
        out.append(_f("Q08", "Info", "Coverage", "Some scenarios have transition pathways but no NiGEM macro results",
                      f"No NiGEM output for: {', '.join(missing)}.",
                      "State scenario-by-scenario coverage in the user guide and in the Explorer."))
    n = d[(d["block"] == "nigem") & (d["base_variable"] == A.GDP) & (d["region_label"] == "France")]
    cp = sorted(n[n["scenario"] == "Current Policies"]["channel"].unique())
    if cp:
        out.append(_f("Q09", "Info", "Coverage", "Current Policies has no transition channel in NiGEM",
                      f"Channels available for Current Policies: {', '.join(cp)}.",
                      "Expected by design (no new policy); worth stating explicitly to avoid empty queries."))
    return out


def time_grid(d: pd.DataFrame) -> list[dict]:
    iam_years = sorted(d[d["block"] == "iam_world"]["year"].unique())
    ng_years = sorted(d[d["block"] == "nigem"]["year"].unique())
    if not iam_years or not ng_years:
        return []
    step = int(np.median(np.diff(iam_years))) if len(iam_years) > 1 else 0
    return [_f("Q10", "Info", "Time", "IAM and NiGEM outputs use different time grids",
               f"IAMs: {iam_years[0]}-{iam_years[-1]} every {step} years; NiGEM: {ng_years[0]}-{ng_years[-1]} yearly.",
               "Interpolate IAM paths before combining them with NiGEM; do not extrapolate NiGEM beyond 2050.")]


def vintage_changes(new: pd.DataFrame, old: pd.DataFrame, new_v: str, old_v: str) -> list[dict]:
    out = []
    mv = []
    for fam in ["GCAM", "MESSAGEix-GLOBIOM", "REMIND-MAgPIE"]:
        a = sorted(old[(old["family"] == fam) & (old["kind"] == "IAM")]["model"].unique())
        b = sorted(new[(new["family"] == fam) & (new["kind"] == "IAM")]["model"].unique())
        if a != b:
            mv.append(f"{fam}: {', '.join(a)} -> {', '.join(b)}")
    if mv:
        out.append(_f("Q11", "Info", "Vintages", "Model versions changed between vintages",
                      "; ".join(mv), "Compare vintages by model family, not by model name."))
    pa, pb = CACHE / f"{old_v}.variables.csv", CACHE / f"{new_v}.variables.csv"
    if pa.exists() and pb.exists():
        va, vb = set(pd.read_csv(pa).iloc[:, 0]), set(pd.read_csv(pb).iloc[:, 0])
        added, removed = sorted(vb - va), sorted(va - vb)
        ex_add = [v for v in added if "(physical)" in v][:1] + [v for v in added if "Kotz" in v][:1]
        ex_rem = [v for v in removed if "KW panel" in v][:1]
        out.append(_f("Q12", "Info", "Vintages", "The variable catalogue changed substantially",
                      f"{len(va):,} variables in {old_v}, {len(vb):,} in {new_v}: {len(added):,} added, {len(removed):,} removed. "
                      f"Examples added: {'; '.join(ex_add)}. Example removed: {'; '.join(ex_rem)}.",
                      "Publish a machine-readable changelog (added / removed / renamed variables) with each vintage."))
    return out


def run_all(new: pd.DataFrame, old: pd.DataFrame | None = None, new_v: str = "phase_5", old_v: str = "phase_4") -> pd.DataFrame:
    findings = []
    for check in (scenario_labels, retraction_exposure, channel_dominance, nigem_additivity, duplicate_units,
                  carbon_price_conventions, model_disagreement, coverage, time_grid):
        findings += check(new)
    if old is not None:
        findings += vintage_changes(new, old, new_v, old_v)
    return pd.DataFrame(findings, columns=COLUMNS)


def to_markdown(findings: pd.DataFrame, path: str | Path, title: str) -> None:
    sev_order = {"Issue": 0, "Caution": 1, "Info": 2}
    f = findings.sort_values(by="severity", key=lambda s: s.map(sev_order))
    lines = [f"# {title}", "",
             "Generated by `python -m ngfs_lab report`. Every finding is computed from the data downloaded with pyam.", "",
             f"**{(f.severity == 'Issue').sum()} issue(s), {(f.severity == 'Caution').sum()} caution(s), "
             f"{(f.severity == 'Info').sum()} information note(s).**", ""]
    for r in f.itertuples():
        lines += [f"## {r.id} · {r.severity} · {r.finding}", "", f"*Area:* {r.area}", "",
                  f"*Evidence:* {r.evidence}", "", f"*Suggestion:* {r.suggestion}", ""]
    Path(path).write_text("\n".join(lines))
