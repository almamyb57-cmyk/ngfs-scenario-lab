"""Offline tests on a small synthetic dataset shaped like the IAMC data returned by pyam.

No network access and no NGFS data are needed to run them: `pytest -q`.
"""
import numpy as np
import pandas as pd
import pytest

from ngfs_lab import analysis as A
from ngfs_lab import quality
from ngfs_lab.catalog import family, kind, measure, retraction_flag, split_channel, tidy

IAMS = ["GCAM 6.0 NGFS", "MESSAGEix-GLOBIOM 2.0-M-R12-NGFS", "REMIND-MAgPIE 3.3-4.8"]
NIGEM = [f"NiGEM NGFS v1.24.2[{m}]" for m in IAMS]
YEARS_IAM = list(range(2020, 2105, 5))
YEARS_NG = list(range(2022, 2051))


def _rows(model, scenario, region, variable, unit, years, values, block):
    return pd.DataFrame({"model": model, "scenario": scenario, "region": region, "variable": variable,
                         "unit": unit, "year": years, "value": values, "block": block})


@pytest.fixture(scope="module")
def raw():
    parts = []
    # Carbon price: models 100 / 200 / 300 in 2030 under Net Zero; GCAM 0, MESSAGE 2, REMIND 10 under Current Policies
    for i, m in enumerate(IAMS):
        nz = np.interp(YEARS_IAM, [2020, 2030, 2050, 2100], [0, 100 * (i + 1), 400 * (i + 1), 1000 * (i + 1)])
        parts.append(_rows(m, "Net Zero 2050", "World", "Price|Carbon", "US$2010/t CO2", YEARS_IAM, nz, "iam_world"))
        parts.append(_rows(m, "Below 2?C", "World", "Price|Carbon", "US$2010/t CO2", YEARS_IAM, nz / 2, "iam_world"))
        parts.append(_rows(m, "Current Policies", "World", "Price|Carbon", "US$2010/t CO2", YEARS_IAM,
                           [0, 2, 10][i], "iam_world"))
        # France energy CO2: sectors 50 / 30 / 20 and total 120 (supply & other = 20)
        for var, v in [("Emissions|CO2|Energy|Demand|Industry", 50), ("Emissions|CO2|Energy|Demand|Transportation", 30),
                       ("Emissions|CO2|Energy|Demand|Residential and Commercial", 20), ("Emissions|CO2|Energy", 120)]:
            parts.append(_rows(f"Downscaling[{m}]", "Net Zero 2050", "FRA", var, "Mt CO2/yr", YEARS_IAM, v,
                               "downscaled_fra"))
    # Retracted-damage run, must be excluded from IAM medians
    parts.append(_rows("REMIND-MAgPIE 3.3-4.8 IntegratedPhysicalDamages (median)", "Net Zero 2050", "World",
                       "Price|Carbon", "US$2010/t CO2", YEARS_IAM, 99999, "iam_world"))
    # NiGEM France GDP: transition -1, physical -4, combined -5.2 (interaction -0.2); two units with identical values
    for i, m in enumerate(NIGEM):
        for ch, v in [("transition", -1.0), ("physical", -4.0), ("combined", -5.2)]:
            for unit in ["% difference,  2017 PPP ; US$ Bn", "% difference,  2014 prices; Euro Bn"]:
                parts.append(_rows(m, "Net Zero 2050", "NiGEM NGFS v1.24.2|France",
                                   f"Gross Domestic Product (GDP)({ch})", unit, YEARS_NG,
                                   np.linspace(0, v * (1 + 0.1 * i), len(YEARS_NG)), "nigem"))
        parts.append(_rows(m, "Current Policies", "NiGEM NGFS v1.24.2|France", "Gross Domestic Product (GDP)(physical)",
                           "% difference,  2017 PPP ; US$ Bn", YEARS_NG, np.linspace(0, -9, len(YEARS_NG)), "nigem"))
    return pd.concat(parts, ignore_index=True)


@pytest.fixture(scope="module")
def d(raw):
    return tidy(raw, "phase_5")


# ------------------------------------------------------------------ catalog
def test_family_and_kind():
    assert family("NiGEM NGFS v1.24.2[REMIND-MAgPIE 3.3-4.8]") == "REMIND-MAgPIE"
    assert family("Downscaling[GCAM 6.0 NGFS]") == "GCAM"
    assert kind("Downscaling[GCAM 6.0 NGFS]") == "Downscaled IAM"
    assert kind("REMIND-MAgPIE 3.3-4.8 IntegratedPhysicalDamages (median)").startswith("IAM with")


def test_split_channel_handles_nested_parentheses():
    assert split_channel("Gross Domestic Product (GDP)(combined(no bus))") == ("Gross Domestic Product (GDP)", "combined(no bus)")
    assert split_channel("Inflation rate ; %(transition)") == ("Inflation rate ; %", "transition")
    assert split_channel("Price|Carbon") == ("Price|Carbon", "level")


def test_measure():
    assert measure("% difference,  2017 PPP ; US$ Bn") == "% deviation from baseline"
    assert measure("Abs. difference") == "pp deviation from baseline"
    assert measure("Mt CO2/yr") == "level"


def test_retraction_flag_only_phase_5():
    assert retraction_flag("phase_5", NIGEM[0], "GDP(physical)", "physical")
    assert retraction_flag("phase_5", NIGEM[0], "GDP(transition)", "transition") == ""
    assert retraction_flag("phase_4", NIGEM[0], "GDP(physical)", "physical") == ""


def test_scenario_label_fixed(d):
    assert "Below 2°C" in set(d.scenario) and "Below 2?C" not in set(d.scenario)
    assert "Below 2?C" in set(d.scenario_raw)


# ------------------------------------------------------------------ analysis
def test_across_models_excludes_damage_run(d):
    s = A.series(d, "iam_world", "Price|Carbon")
    assert A.at(s, "Net Zero 2050", 2030) == pytest.approx(200)
    assert A.at(s, "Net Zero 2050", 2030, "low") == pytest.approx(100)
    assert A.at(s, "Net Zero 2050", 2030, "high") == pytest.approx(300)
    assert A.at(s, "Net Zero 2050", 2030, "n_models") == 3


def test_nigem_keeps_one_gdp_unit(d):
    s = A.nigem(d, A.GDP, "France", "transition")
    assert s.groupby(["scenario", "year"]).size().max() == 1
    assert A.at(s, "Net Zero 2050", 2050) == pytest.approx(-1.1)


def test_channel_decomposition(d):
    t = A.channel_decomposition(d, "France", 2050).set_index("scenario")
    assert t.loc["Net Zero 2050", "physical_share_of_combined"] == pytest.approx(4.4 / 5.72, rel=1e-6)


def test_sector_residual(d):
    t = A.france_sector_emissions(d, "Net Zero 2050", [2030])
    assert t.loc["Energy supply & other", 2030] == pytest.approx(20)


# ------------------------------------------------------------------ quality checks
def test_quality_findings(d):
    f = quality.run_all(d).set_index("id")
    assert f.loc["Q01", "severity"] == "Issue"                    # degree sign lost
    assert "Below 2?C" in f.loc["Q01", "evidence"]
    assert "Q02" in f.index                                       # retraction exposure
    assert "GCAM 0.0" in f.loc["Q06", "evidence"]                 # carbon-price conventions
    assert "100 to 300" in f.loc["Q07", "evidence"]               # model disagreement, ratio 3
    assert "max difference" in f.loc["Q05", "evidence"]           # duplicate units
    gap = f.loc["Q04", "evidence"]                                # interaction term detected
    assert "Net Zero 2050 (combined): max gap 0.2" in gap
    assert "physical" in f.loc["Q09", "evidence"]                 # Current Policies coverage


def test_no_false_alarm_on_clean_labels(raw):
    clean = tidy(raw.assign(scenario=raw.scenario.replace({"Below 2?C": "Below 2°C"})), "phase_5")
    assert quality.scenario_labels(clean) == []
