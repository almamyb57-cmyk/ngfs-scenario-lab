"""Indicators for users of the NGFS scenarios: transition pathways, macro impacts
for France, model uncertainty and what changed between vintages.

Conventions
- Statistics across models use the three IAM families (GCAM, MESSAGEix-GLOBIOM,
  REMIND-MAgPIE) and exclude the REMIND 'Integrated Physical Damages' runs.
- NiGEM results are deviations from NiGEM's theoretical baseline without
  transition or physical risk (NGFS FAQ).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from .config import SCENARIOS

GDP = "Gross Domestic Product (GDP)"
PPP_GDP_UNIT = "% difference,  2017 PPP ; US$ Bn"
TEMP50 = "AR6 climate diagnostics|Surface Temperature (GSAT)|MAGICCv7.5.3|50.0th Percentile"


def _iam(d: pd.DataFrame, block: str) -> pd.DataFrame:
    return d[(d["block"] == block) & (d["kind"].isin(["IAM", "Downscaled IAM"]))]


def across_models(d: pd.DataFrame, by=("scenario", "year")) -> pd.DataFrame:
    """Median, min and max across model families."""
    g = d.groupby(list(by) + ["family"])["value"].mean().reset_index()
    s = g.groupby(list(by))["value"].agg(median="median", low="min", high="max", n_models="count").reset_index()
    return s


def series(d: pd.DataFrame, block: str, variable: str) -> pd.DataFrame:
    sel = _iam(d, block)
    return across_models(sel[sel["variable"] == variable])


def nigem(d: pd.DataFrame, base: str, region: str = "France", channel: str = "transition",
          unit_contains: str | None = None) -> pd.DataFrame:
    sel = d[(d["block"] == "nigem") & (d["base_variable"] == base) & (d["region_label"] == region)
            & (d["channel"] == channel)]
    if unit_contains:
        sel = sel[sel["unit"].str.contains(unit_contains, regex=False)]
    elif base == GDP:
        sel = sel[sel["unit"] == PPP_GDP_UNIT]
    return across_models(sel)


def at(df: pd.DataFrame, scenario: str, year: int, col: str = "median") -> float:
    r = df[(df["scenario"] == scenario) & (df["year"] == year)]
    return float(r[col].iloc[0]) if len(r) else float("nan")


def channel_decomposition(d: pd.DataFrame, region: str = "France", year: int = 2050) -> pd.DataFrame:
    """GDP deviation by channel and scenario (median across models), with the share
    of the combined deviation explained by the physical channel."""
    rows = []
    for sc in SCENARIOS:
        row = {"scenario": sc}
        for ch in ["transition", "physical", "combined"]:
            row[ch] = at(nigem(d, GDP, region, ch), sc, year)
        rows.append(row)
    t = pd.DataFrame(rows).dropna(subset=["physical"], how="all")
    t["physical_share_of_combined"] = np.where(t["combined"].abs() > 1e-9, t["physical"] / t["combined"], np.nan)
    return t


def temperature_2100(d: pd.DataFrame) -> pd.DataFrame:
    sel = _iam(d, "iam_world")
    out = []
    for p in ["5.0", "50.0", "95.0"]:
        v = TEMP50.replace("50.0th", f"{p}th")
        s = across_models(sel[(sel["variable"] == v) & (sel["year"] == 2100)], by=("scenario",))
        out.append(s[["scenario", "median"]].rename(columns={"median": f"p{p.split('.')[0]}"}))
    t = out[0].merge(out[1], on="scenario").merge(out[2], on="scenario")
    return t.set_index("scenario").reindex(SCENARIOS).reset_index()


def model_spread(d: pd.DataFrame) -> pd.DataFrame:
    """How much the three IAM families disagree on headline numbers."""
    cp = series(d, "iam_world", "Price|Carbon")
    co2 = series(d, "iam_world", "Emissions|CO2")
    fr_cp = series(d, "downscaled_fra", "Price|Carbon")
    gdp = nigem(d, GDP, "France", "transition")
    items = [
        ("World carbon price, Net Zero 2050, 2030", "US$2010/t CO2", cp, "Net Zero 2050", 2030),
        ("World carbon price, Net Zero 2050, 2050", "US$2010/t CO2", cp, "Net Zero 2050", 2050),
        ("World carbon price, Delayed transition, 2035", "US$2010/t CO2", cp, "Delayed transition", 2035),
        ("World CO2 emissions, Net Zero 2050, 2030", "Mt CO2/yr", co2, "Net Zero 2050", 2030),
        ("France carbon price, Net Zero 2050, 2030", "US$2010/t CO2", fr_cp, "Net Zero 2050", 2030),
        ("France GDP, transition only, Net Zero 2050, 2050", "% vs baseline", gdp, "Net Zero 2050", 2050),
        ("France GDP, transition only, Delayed transition, 2050", "% vs baseline", gdp, "Delayed transition", 2050),
    ]
    rows = []
    for label, unit, s, sc, y in items:
        rows.append({"indicator": label, "unit": unit, "low": at(s, sc, y, "low"), "median": at(s, sc, y),
                     "high": at(s, sc, y, "high"), "n_models": at(s, sc, y, "n_models")})
    t = pd.DataFrame(rows)
    t["range"] = t["high"] - t["low"]
    t["high_to_low_ratio"] = np.where(t["low"] > 0, t["high"] / t["low"], np.nan)
    return t


def key_indicators(d: pd.DataFrame) -> pd.DataFrame:
    """Headline numbers used for the vintage comparison and the briefing note."""
    cp = series(d, "iam_world", "Price|Carbon")
    co2 = series(d, "iam_world", "Emissions|CO2")
    fr_co2 = series(d, "downscaled_fra", "Emissions|CO2|Energy")
    fr_cp = series(d, "downscaled_fra", "Price|Carbon")
    t = temperature_2100(d).set_index("scenario")
    gdp_t = nigem(d, GDP, "France", "transition")
    gdp_c = nigem(d, GDP, "France", "combined")
    infl = nigem(d, "Inflation rate ; %", "France", "transition")
    rate = nigem(d, "Central bank Intervention rate (policy interest rate) ; %", "France", "transition")
    rows = [
        ("World carbon price NZ2050 2030", "US$2010/t", at(cp, "Net Zero 2050", 2030)),
        ("World carbon price NZ2050 2050", "US$2010/t", at(cp, "Net Zero 2050", 2050)),
        ("World carbon price Delayed 2035", "US$2010/t", at(cp, "Delayed transition", 2035)),
        ("World CO2 NZ2050 2030", "Mt CO2", at(co2, "Net Zero 2050", 2030)),
        ("World CO2 Current Policies 2030", "Mt CO2", at(co2, "Current Policies", 2030)),
        ("Warming 2100 Current Policies (median)", "°C", float(t.loc["Current Policies", "p50"])),
        ("Warming 2100 NZ2050 (median)", "°C", float(t.loc["Net Zero 2050", "p50"])),
        ("France carbon price NZ2050 2030", "US$2010/t", at(fr_cp, "Net Zero 2050", 2030)),
        ("France energy CO2 NZ2050 2030", "Mt CO2", at(fr_co2, "Net Zero 2050", 2030)),
        ("France energy CO2 NZ2050 2050", "Mt CO2", at(fr_co2, "Net Zero 2050", 2050)),
        ("France GDP transition NZ2050 2050", "% vs baseline", at(gdp_t, "Net Zero 2050", 2050)),
        ("France GDP transition Delayed 2050", "% vs baseline", at(gdp_t, "Delayed transition", 2050)),
        ("France GDP combined NZ2050 2050", "% vs baseline", at(gdp_c, "Net Zero 2050", 2050)),
        ("France GDP physical-only Current Policies 2050", "% vs baseline",
         at(nigem(d, GDP, "France", "physical"), "Current Policies", 2050)),
        ("France inflation transition Delayed peak", "pp", float(infl[infl.scenario == "Delayed transition"]["median"].max())),
        ("France policy rate transition Delayed peak", "pp", float(rate[rate.scenario == "Delayed transition"]["median"].max())),
    ]
    return pd.DataFrame(rows, columns=["indicator", "unit", "value"])


def vintage_comparison(old: pd.DataFrame, new: pd.DataFrame, old_label="Phase IV", new_label="Phase V") -> pd.DataFrame:
    a = key_indicators(old).rename(columns={"value": old_label})
    b = key_indicators(new).rename(columns={"value": new_label})
    t = a.merge(b, on=["indicator", "unit"])
    t["change"] = t[new_label] - t[old_label]
    t["change_pct"] = np.where(t[old_label].abs() > 1e-9, t["change"] / t[old_label].abs(), np.nan)
    return t


SECTORS = {"Industry": "Emissions|CO2|Energy|Demand|Industry",
           "Transport": "Emissions|CO2|Energy|Demand|Transportation",
           "Buildings": "Emissions|CO2|Energy|Demand|Residential and Commercial"}


def france_sector_emissions(d: pd.DataFrame, scenario: str, years=(2020, 2030, 2040, 2050)) -> pd.DataFrame:
    """Median across models of each sector. Energy supply is not published at country
    level, so it is derived per model as total energy CO2 minus the demand sectors."""
    sel = _iam(d, "downscaled_fra")
    sel = sel[(sel["scenario"] == scenario) & (sel["year"].isin(years))]
    w = sel.pivot_table(index=["family", "year"], columns="variable", values="value")
    out = pd.DataFrame(index=w.index)
    for name, var in SECTORS.items():
        out[name] = w.get(var)
    out["Energy supply & other"] = w.get("Emissions|CO2|Energy") - out[list(SECTORS)].sum(axis=1, min_count=3)
    return out.groupby("year").median().T[list(years)]


def delayed_shock(d: pd.DataFrame, region: str = "France") -> pd.DataFrame:
    """Peak of the transition shock in the Delayed transition scenario (median of models)."""
    items = {"Inflation (pp)": "Inflation rate ; %", "Policy rate (pp)": "Central bank Intervention rate (policy interest rate) ; %",
             "Long-term rate (pp)": "Long term interest rate ; %", "Unemployment (pp)": "Unemployment rate ; %",
             "GDP (%)": GDP}
    rows = []
    for label, base in items.items():
        s = nigem(d, base, region, "transition").query("scenario == 'Delayed transition'")
        if s.empty:
            continue
        i = s["median"].abs().idxmax()
        rows.append({"indicator": label, "peak": float(s.loc[i, "median"]), "year": int(s.loc[i, "year"]),
                     "low": float(s.loc[i, "low"]), "high": float(s.loc[i, "high"])})
    return pd.DataFrame(rows)
