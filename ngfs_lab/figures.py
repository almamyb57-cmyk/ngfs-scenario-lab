"""Static charts for the README and the briefing note (matplotlib, PNG)."""
from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

from . import analysis as A  # noqa: E402
from .config import SCENARIOS, SHORT  # noqa: E402

COLORS = {
    "Net Zero 2050": "#1b4f9c", "Below 2°C": "#4a90d9", "Low demand": "#7fb3e6",
    "Delayed transition": "#e08a1e", "Fragmented World": "#b8432f",
    "Nationally Determined Contributions (NDCs)": "#8c6bb1", "Current Policies": "#5a5a5a",
}
FAMILY_COLORS = {"GCAM": "#2a9d8f", "MESSAGEix-GLOBIOM": "#e76f51", "REMIND-MAgPIE": "#264653"}
SOURCE = "Source: NGFS Phase V long-term scenarios (IIASA Scenario Explorer), accessed with pyam. Own calculations."


def _style(ax, title, ylabel):
    ax.set_title(title, loc="left", fontsize=11.5, fontweight="bold")
    ax.set_ylabel(ylabel, fontsize=9)
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="y", alpha=0.25)
    ax.tick_params(labelsize=8.5)


def _save(fig, path, note=SOURCE):
    fig.text(0.01, 0.005, note, fontsize=7, color="#666666")
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(path, dpi=160)
    plt.close(fig)


def carbon_price(d: pd.DataFrame, path: Path, until: int = 2050):
    s = A.series(d, "iam_world", "Price|Carbon")
    s = s[s.year <= until]
    fig, ax = plt.subplots(figsize=(8, 4.4))
    for sc in SCENARIOS:
        x = s[s.scenario == sc]
        ax.plot(x.year, x["median"], color=COLORS[sc], lw=2, label=SHORT[sc])
        if sc in ("Net Zero 2050", "Delayed transition"):
            ax.fill_between(x.year, x.low, x.high, color=COLORS[sc], alpha=0.12)
    _style(ax, "World carbon price: median of 3 models (bands: model range)", "US$2010 per t CO2")
    ax.legend(ncol=4, fontsize=8, frameon=False, loc="upper left")
    _save(fig, path)


def france_gdp(d: pd.DataFrame, path: Path):
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.2), sharey=False)
    for ax, ch, title in [(axes[0], "transition", "Transition risk only"),
                          (axes[1], "combined", "Combined, incl. physical risk*")]:
        s = A.nigem(d, A.GDP, "France", ch)
        if ch == "combined":
            s = pd.concat([s, A.nigem(d, A.GDP, "France", "physical").query("scenario == 'Current Policies'")])
        for sc in SCENARIOS:
            x = s[s.scenario == sc]
            if x.empty:
                continue
            ax.plot(x.year, x["median"], color=COLORS[sc], lw=2, label=SHORT[sc])
            ax.fill_between(x.year, x.low, x.high, color=COLORS[sc], alpha=0.08)
        ax.axhline(0, color="black", lw=0.6)
        _style(ax, f"France GDP - {title}", "% deviation from NiGEM baseline")
    axes[0].legend(ncol=2, fontsize=8, frameon=False, loc="lower left")
    axes[1].text(0.02, 0.04, "* Relies on Kotz et al. (2024) damages,\n   retracted in Dec. 2025: read with caution",
                 transform=axes[1].transAxes, fontsize=8, color="#b8432f")
    _save(fig, path)


def france_emissions(d: pd.DataFrame, path: Path):
    years = [2020, 2030, 2040, 2050]
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.2), sharey=True)
    colors = {"Transport": "#e9c46a", "Industry": "#e76f51", "Buildings": "#2a9d8f", "Energy supply & other": "#264653"}
    for ax, sc in zip(axes, ["Net Zero 2050", "Current Policies"]):
        t = A.france_sector_emissions(d, sc, years)
        bottom_pos = [0.0] * len(years)
        bottom_neg = [0.0] * len(years)
        for sector in ["Transport", "Industry", "Buildings", "Energy supply & other"]:
            vals = t.loc[sector, years].tolist()
            bars_b = [bp if v >= 0 else bn for v, bp, bn in zip(vals, bottom_pos, bottom_neg)]
            ax.bar([str(y) for y in years], vals, bottom=bars_b, color=colors[sector], label=sector, width=0.6)
            bottom_pos = [bp + max(v, 0) for v, bp in zip(vals, bottom_pos)]
            bottom_neg = [bn + min(v, 0) for v, bn in zip(vals, bottom_neg)]
        tot = A.series(d, "downscaled_fra", "Emissions|CO2|Energy")
        ax.plot([str(y) for y in years], [A.at(tot, sc, y) for y in years], "k_", ms=28, mew=2, label="Total (median)")
        ax.axhline(0, color="black", lw=0.6)
        _style(ax, f"France energy CO2 by sector - {SHORT[sc]}", "Mt CO2 per year (median of 3 models)")
    axes[0].legend(fontsize=8, frameon=False)
    _save(fig, path, SOURCE + " 'Energy supply & other' = total minus demand sectors; sector medians need not add up to the median total.")


def vintages(old: pd.DataFrame, new: pd.DataFrame, path: Path):
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.2))
    for d, lab, ls in [(old, "Phase IV (2023)", "--"), (new, "Phase V (2024)", "-")]:
        s = A.series(d, "iam_world", "Price|Carbon").query("scenario == 'Net Zero 2050' and year <= 2050")
        axes[0].plot(s.year, s["median"], ls, color="#1b4f9c", lw=2, label=lab)
        g = A.nigem(d, A.GDP, "France", "combined").query("scenario == 'Net Zero 2050'")
        axes[1].plot(g.year, g["median"], ls, color="#b8432f", lw=2, label=lab)
    _style(axes[0], "World carbon price - Net Zero 2050", "US$2010 per t CO2 (median of 3 models)")
    _style(axes[1], "France GDP, combined impact - Net Zero 2050", "% deviation from baseline (median)")
    axes[1].axhline(0, color="black", lw=0.6)
    for ax in axes:
        ax.legend(fontsize=8, frameon=False)
    _save(fig, path, "Source: NGFS Phase IV and Phase V scenarios (IIASA), accessed with pyam. Phase V combined GDP uses the retracted Kotz et al. (2024) damages.")


def model_uncertainty(d: pd.DataFrame, path: Path):
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.2))
    cp = d[(d.block == "iam_world") & (d.kind == "IAM") & (d.variable == "Price|Carbon")
           & (d.scenario == "Net Zero 2050") & (d.year <= 2050)]
    for fam, g in cp.groupby("family"):
        axes[0].plot(g.year, g.value, color=FAMILY_COLORS.get(fam), lw=2, label=fam)
    gd = d[(d.block == "nigem") & (d.base_variable == A.GDP) & (d.region_label == "France") & (d.channel == "transition")
           & (d.unit == A.PPP_GDP_UNIT) & (d.scenario == "Delayed transition")]
    for fam, g in gd.groupby("family"):
        axes[1].plot(g.year, g.value, color=FAMILY_COLORS.get(fam), lw=2, label=f"NiGEM driven by {fam}")
    axes[1].axhline(0, color="black", lw=0.6)
    _style(axes[0], "World carbon price - Net Zero 2050, by model", "US$2010 per t CO2")
    _style(axes[1], "France GDP, transition only - Delayed transition", "% deviation from baseline")
    for ax in axes:
        ax.legend(fontsize=8, frameon=False)
    _save(fig, path)


def build_all(new: pd.DataFrame, old: pd.DataFrame | None, outdir: Path) -> list[Path]:
    outdir.mkdir(parents=True, exist_ok=True)
    jobs = [("carbon_price_world.png", carbon_price, (new,)), ("france_gdp_channels.png", france_gdp, (new,)),
            ("france_emissions_sectors.png", france_emissions, (new,)),
            ("model_uncertainty.png", model_uncertainty, (new,))]
    if old is not None:
        jobs.append(("vintage_comparison.png", vintages, (old, new)))
    paths = []
    for name, fn, args in jobs:
        p = outdir / name
        fn(*args, p)
        paths.append(p)
    return paths
