"""What we download from the NGFS Scenario Explorer, and how the pieces are named.

The toolkit never redistributes raw NGFS data (the NGFS licence restricts
redistribution of substantial parts of the dataset). Everything below is
fetched on the user's machine with `pyam`, the access route documented by
the NGFS, and cached locally in data/cache/ (git-ignored).
"""
from __future__ import annotations

# --------------------------------------------------------------- vintages
VINTAGES = {
    "phase_5": {"database": "ngfs_phase_5", "label": "Phase V (Nov 2024)"},
    "phase_4": {"database": "ngfs_phase_4", "label": "Phase IV (Nov 2023)"},
    # "phase_6": {"database": "ngfs_phase_6", "label": "Phase VI"},   # add when published
}
PRIMARY = "phase_5"

SCENARIOS = [
    "Net Zero 2050", "Below 2°C", "Low demand",                    # orderly
    "Delayed transition",                                         # disorderly
    "Fragmented World",                                           # too little, too late
    "Nationally Determined Contributions (NDCs)", "Current Policies",   # hot house world
]
CATEGORY = {
    "Net Zero 2050": "Orderly", "Below 2°C": "Orderly", "Low demand": "Orderly",
    "Delayed transition": "Disorderly", "Fragmented World": "Too little, too late",
    "Nationally Determined Contributions (NDCs)": "Hot house world", "Current Policies": "Hot house world",
}
SHORT = {"Net Zero 2050": "NZ2050", "Below 2°C": "B2C", "Low demand": "LowDem", "Delayed transition": "Delayed",
         "Fragmented World": "Fragmented", "Nationally Determined Contributions (NDCs)": "NDCs",
         "Current Policies": "CurPol", "Baseline": "Baseline"}

# Model families: the version strings change between vintages, the families do not.
FAMILIES = ["GCAM", "MESSAGEix-GLOBIOM", "REMIND-MAgPIE"]

# --------------------------------------------------------------- query blocks
TEMP = "AR6 climate diagnostics|Surface Temperature (GSAT)|MAGICCv7.5.3|{}th Percentile"

BLOCKS = {
    # Global transition pathways from the three integrated assessment models (IAMs)
    "iam_world": dict(
        model=["GCAM*", "MESSAGEix*", "REMIND*"], region="World",
        variable=["Price|Carbon", "Emissions|CO2", "Emissions|CO2|Energy", "Emissions|Kyoto Gases",
                  "Primary Energy", "Primary Energy|Coal", "Primary Energy|Gas", "Primary Energy|Oil",
                  "Secondary Energy|Electricity", "Secondary Energy|Electricity|Solar",
                  "Secondary Energy|Electricity|Wind", "Investment|Energy Supply", "Final Energy",
                  "GDP|PPP|Counterfactual without damage",
                  "GDP|PPP|including medium chronic physical risk damage estimate",
                  TEMP.format("5.0"), TEMP.format("50.0"), TEMP.format("95.0")]),
    # Country-level (downscaled) pathways for France
    "downscaled_fra": dict(
        model="Downscaling*", region="FRA",
        variable=["Price|Carbon", "Emissions|CO2", "Emissions|CO2|Energy", "Emissions|CO2|Energy|Demand",
                  "Emissions|CO2|Energy|Demand|Industry", "Emissions|CO2|Energy|Demand|Transportation",
                  "Emissions|CO2|Energy|Demand|Residential and Commercial", "Emissions|CO2|Energy|Supply",
                  "Emissions|CO2|Industrial Processes", "Final Energy", "Final Energy|Electricity",
                  "Final Energy|Liquids", "Final Energy|Gases", "Final Energy|Solids",
                  "Price|Final Energy|Industry|Electricity", "Price|Final Energy|Industry|Gases",
                  "Price|Final Energy|Transportation|Liquids", "GDP|PPP|Counterfactual without damage"]),
    # Macro-financial impacts from NiGEM (deviations from a no-climate-change baseline)
    "nigem": dict(
        model="NiGEM*", region=["*|France", "*|Europe", "*|World"],
        variable=["Gross Domestic Product (GDP)*", "Inflation rate ; %*", "Unemployment rate ; %*",
                  "Long term interest rate ; %*", "Central bank Intervention rate (policy interest rate) ; %*",
                  "Equity prices*", "House prices (residential)*", "Investment (private sector)*",
                  "Consumption (private)*"]),
}

# NiGEM reports each variable in several "channels" (suffix in the variable name)
NIGEM_CHANNELS = {
    "transition": "Transition risk only",
    "physical": "Chronic physical risk only",
    "combined": "Transition + physical (+ uncertainty shock in disorderly scenarios)",
    "combined(no bus)": "Transition + physical, without the business-confidence shock (disorderly only)",
    "level": "Baseline level",
}

REGION_LABELS = {"World": "World", "FRA": "France"}
