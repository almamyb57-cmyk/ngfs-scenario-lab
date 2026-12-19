# Methodology

## 1. Data

Source: NGFS Scenario Explorer hosted by IIASA, databases `ngfs_phase_5` (Phase V, November 2024) and `ngfs_phase_4`
(Phase IV, November 2023), read with `pyam.read_iiasa`. Three query blocks are defined in `ngfs_lab/config.py`:

| Block | Models | Region | Variables |
|---|---|---|---|
| `iam_world` | GCAM, MESSAGEix-GLOBIOM, REMIND-MAgPIE (and the REMIND integrated-damage runs) | World | carbon price, CO2 and Kyoto emissions, primary and secondary energy, energy-supply investment, final energy, GDP with and without chronic damages, warming (MAGICC 5th / 50th / 95th percentiles) |
| `downscaled_fra` | Downscaled versions of the three IAMs | France | carbon price, energy CO2 by sector, final energy by carrier, energy prices, GDP |
| `nigem` | NiGEM, driven by each of the three IAMs | France, Europe, World | GDP, inflation, unemployment, long-term rate, policy rate, equity and house prices, private investment and consumption |

Each download is cached in `data/cache/` with its date, pyam version and query. The cache is git-ignored.

## 2. Aggregation across models

The three IAMs are treated as equally plausible. For each scenario and year, the toolkit first averages within a
model family (a family may have several runs), then reports the **median, minimum and maximum across the families**.
With three families the median is the middle model, and the range is the full spread between models. The REMIND-MAgPIE
integrated-damage runs are kept apart and never enter the medians.

## 3. NiGEM results

- NiGEM variables carry the risk channel as a suffix: `(transition)`, `(physical)`, `(combined)`, and
  `(combined(no bus))` (combined without the business-confidence shock, published for disorderly scenarios).
- Results are deviations from a NiGEM baseline without transition or physical risk: `% difference` for levels such as
  GDP, `Abs. difference` (percentage points) for rates such as inflation.
- GDP is published in two units (2017 PPP US$ and 2014 euros). The % deviations are identical (check Q05), so the
  toolkit keeps the PPP version.
- The physical share of the combined impact is `physical / combined` for the same scenario and year. It can differ
  slightly from `physical / (transition + physical)` because of the interaction term (check Q04).

## 4. Retraction of Kotz et al. (2024)

The chronic physical damages in Phase V use the damage function of Kotz, Levermann and Wenz (2024), retracted by
*Nature* in December 2025. Following the NGFS notice to users, `catalog.retraction_flag` marks as affected:
all outputs of the REMIND-MAgPIE `IntegratedPhysicalDamages` runs; NiGEM `physical`, `combined` and `combined(no bus)`
outputs; post-processed damage variables (`Kotz-Wenz`, `chronic physical risk damage estimate`).
Phase IV (which used a different damage function) and transition-only outputs are not flagged.

## 5. France energy CO2 by sector

The downscaled data reports energy CO2 for industry, transport and buildings, but not for energy supply at country level.
"Energy supply & other" is computed for each model as total energy CO2 minus the three demand sectors, before taking the
median. Sector medians therefore do not always add up to the median total.

## 6. Limits

- The subset covers the variables needed for the analysis, not the full database (about 2,000 variables in Phase V).
- IAM results are available every 5 years until 2100, NiGEM results every year until 2050. No interpolation is done.
- The quality checks look at the data as served by the API on the download date. Some findings, such as the scenario
  label encoding, may be fixed later on the server side; rerunning `report` will show it.
- Results are scenarios, not forecasts. They describe consistent "what if" pathways under stylised assumptions.
