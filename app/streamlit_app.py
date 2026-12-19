"""NGFS Scenario Lab - interactive explorer.

Run locally:  streamlit run app/streamlit_app.py
Data: local cache (data/cache) if present, otherwise downloaded at runtime with pyam
from the public IIASA NGFS Scenario Explorer. No raw NGFS data is stored in the repository.
"""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from ngfs_lab import analysis as A  # noqa: E402
from ngfs_lab import quality  # noqa: E402
from ngfs_lab.catalog import tidy  # noqa: E402
from ngfs_lab.config import SCENARIOS, SHORT, VINTAGES  # noqa: E402
from ngfs_lab.fetch import cache_path, fetch, load, metadata  # noqa: E402

st.set_page_config(page_title="NGFS Scenario Lab", layout="wide")

COLORS = {
    "Net Zero 2050": "#1b4f9c", "Below 2°C": "#4a90d9", "Low demand": "#7fb3e6",
    "Delayed transition": "#e08a1e", "Fragmented World": "#b8432f",
    "Nationally Determined Contributions (NDCs)": "#8c6bb1", "Current Policies": "#5a5a5a",
}


@st.cache_data(show_spinner="Loading NGFS data (first run downloads it from IIASA, about 1 minute)...")
def get(vintage: str) -> pd.DataFrame:
    if not cache_path(vintage).exists():
        fetch(vintage)
    return tidy(load(vintage), vintage)


def band_chart(s: pd.DataFrame, scenarios, ytitle, show_band=True, zero=False):
    fig = go.Figure()
    for sc in scenarios:
        x = s[s.scenario == sc].sort_values("year")
        if x.empty:
            continue
        c = COLORS[sc]
        if show_band and "low" in x:
            fig.add_trace(go.Scatter(x=pd.concat([x.year, x.year[::-1]]), y=pd.concat([x.high, x.low[::-1]]),
                                     fill="toself", fillcolor=c, opacity=0.12, line=dict(width=0),
                                     hoverinfo="skip", showlegend=False))
        fig.add_trace(go.Scatter(x=x.year, y=x["median"], name=SHORT[sc], line=dict(color=c, width=2.5),
                                 customdata=x[["low", "high", "n_models"]],
                                 hovertemplate="%{x}: %{y:.2f} (models %{customdata[0]:.2f} to %{customdata[1]:.2f})"))
    if zero:
        fig.add_hline(y=0, line_width=1, line_color="black")
    fig.update_layout(height=420, margin=dict(l=10, r=10, t=30, b=10), yaxis_title=ytitle,
                      legend=dict(orientation="h", y=-0.15), template="simple_white")
    return fig


# ---------------------------------------------------------------- sidebar
st.sidebar.title("NGFS Scenario Lab")
vintage = st.sidebar.selectbox("Vintage", ["phase_5", "phase_4"], format_func=lambda v: VINTAGES[v]["label"])
d = get(vintage)
scen = st.sidebar.multiselect("Scenarios", SCENARIOS, default=SCENARIOS, format_func=lambda s: SHORT[s] + " - " + s)
band = st.sidebar.checkbox("Show model range (min-max of 3 models)", value=True)
meta = metadata(vintage)
st.sidebar.caption(f"Source: {meta.get('source', 'IIASA NGFS Scenario Explorer')} - database `{VINTAGES[vintage]['database']}`, "
                   f"downloaded {meta.get('downloaded_utc', '')[:10]} with pyam {meta.get('pyam_version', '')}.")
st.sidebar.caption("Independent student project, not affiliated with the NGFS or the Banque de France.")

st.title("NGFS long-term climate scenarios: explorer and user checks")
if vintage == "phase_5":
    st.warning("**Physical-risk outputs of Phase V rely on Kotz et al. (2024), retracted by Nature in December 2025.** "
               "Series flagged below (NiGEM physical / combined channels, REMIND integrated damages) should be read "
               "with caution until Phase VI. Transition-risk outputs are not affected.", icon="⚠️")

tabs = st.tabs(["Transition pathways", "France macro impacts", "Model uncertainty", "Vintage comparison", "Data checks"])

# ---------------------------------------------------------------- 1. pathways
with tabs[0]:
    region = st.radio("Region", ["World", "France"], horizontal=True)
    block = "iam_world" if region == "World" else "downscaled_fra"
    variables = sorted(d[(d.block == block) & (d.kind.isin(["IAM", "Downscaled IAM"]))]["variable"].unique())
    default = variables.index("Price|Carbon") if "Price|Carbon" in variables else 0
    var = st.selectbox("Variable", variables, index=default)
    until = st.slider("Horizon", 2030, 2100, 2050 if region == "France" or var == "Price|Carbon" else 2100, step=10)
    s = A.series(d, block, var)
    s = s[s.year <= until]
    unit = d[(d.block == block) & (d.variable == var)]["unit"].iloc[0]
    st.plotly_chart(band_chart(s, scen, unit, band), use_container_width=True)
    tab = s[s.year.isin([2030, 2040, 2050]) & s.scenario.isin(scen)].pivot(index="scenario", columns="year", values="median")
    st.dataframe(tab.rename(index=SHORT).round(1), use_container_width=True)

# ---------------------------------------------------------------- 2. France macro
with tabs[1]:
    c1, c2, c3 = st.columns(3)
    nig = d[d.block == "nigem"]
    bases = sorted(nig["base_variable"].unique())
    base = c1.selectbox("Indicator (NiGEM)", bases, index=bases.index(A.GDP) if A.GDP in bases else 0)
    reg = c2.selectbox("Region", ["France", "Europe", "World"])
    channels = [c for c in ["transition", "physical", "combined", "combined(no bus)"]
                if c in nig[nig.base_variable == base]["channel"].unique()]
    ch = c3.selectbox("Risk channel", channels)
    s = A.nigem(d, base, reg, ch)
    if s.empty:
        st.info("No data for this combination (see the coverage checks in the last tab).")
    else:
        flagged = nig[(nig.base_variable == base) & (nig.channel == ch)]["affected_by_retraction"].any()
        if flagged:
            st.error("This channel includes chronic physical damages based on the retracted Kotz et al. (2024) study.")
        unit = nig[(nig.base_variable == base) & (nig.channel == ch)]["measure"].iloc[0]
        st.plotly_chart(band_chart(s, scen, unit, band, zero=True), use_container_width=True)
    st.subheader("How much of the combined GDP impact is physical risk? (2050)")
    dec = A.channel_decomposition(d, reg, 2050)
    if not dec.empty:
        dec = dec.set_index("scenario").rename(index=SHORT)
        st.dataframe(dec.style.format({"transition": "{:.2f}", "physical": "{:.2f}", "combined": "{:.2f}",
                                       "physical_share_of_combined": "{:.0%}"}, na_rep="-"), use_container_width=True)

# ---------------------------------------------------------------- 3. models
with tabs[2]:
    st.markdown("Each line is one integrated assessment model. Differences come from model structure, technology "
                "costs and policy representation, not from the scenario narrative.")
    var = st.selectbox("Variable (World)", ["Price|Carbon", "Emissions|CO2", "Primary Energy|Coal",
                                            "Secondary Energy|Electricity|Solar", "Investment|Energy Supply"])
    sc = st.selectbox("Scenario", scen or SCENARIOS, key="m_sc", format_func=lambda x: SHORT[x])
    x = d[(d.block == "iam_world") & (d.kind == "IAM") & (d.variable == var) & (d.scenario == sc) & (d.year <= 2050)]
    fig = go.Figure()
    for fam, g in x.groupby("family"):
        fig.add_trace(go.Scatter(x=g.year, y=g.value, name=f"{fam} ({g.model.iloc[0]})", mode="lines+markers"))
    fig.update_layout(height=400, template="simple_white", legend=dict(orientation="h", y=-0.2),
                      yaxis_title=x["unit"].iloc[0] if len(x) else "")
    st.plotly_chart(fig, use_container_width=True)
    st.dataframe(A.model_spread(d).round(2), use_container_width=True, hide_index=True)

# ---------------------------------------------------------------- 4. vintages
with tabs[3]:
    other = "phase_4" if vintage == "phase_5" else "phase_5"
    old, new = (get(other), d) if vintage == "phase_5" else (d, get(other))
    vc = A.vintage_comparison(old, new)
    st.dataframe(vc.round(2), use_container_width=True, hide_index=True)
    st.caption("Phase VI is announced for end-2026: add it in `ngfs_lab/config.py` and the comparison updates.")
    img = ROOT / "docs" / "figures" / "vintage_comparison.png"
    if img.exists():
        st.image(str(img))

# ---------------------------------------------------------------- 5. checks
with tabs[4]:
    st.markdown("Automated checks run on the downloaded data. Each finding comes with a suggestion for users or for "
                "the scenario documentation.")
    old = get("phase_4") if vintage == "phase_5" else None
    f = quality.run_all(d, old, vintage, "phase_4")
    counts = f.severity.value_counts()
    k1, k2, k3 = st.columns(3)
    k1.metric("Issues", int(counts.get("Issue", 0)))
    k2.metric("Cautions", int(counts.get("Caution", 0)))
    k3.metric("Information notes", int(counts.get("Info", 0)))
    for r in f.itertuples():
        icon = {"Issue": "🔴", "Caution": "🟠", "Info": "🔵"}[r.severity]
        with st.expander(f"{icon} {r.id} · {r.finding}"):
            st.markdown(f"**Evidence.** {r.evidence}\n\n**Suggestion.** {r.suggestion}")
