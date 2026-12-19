# NGFS Scenario Lab

**Explore the NGFS long-term climate scenarios from a user's point of view: what they say for France, how uncertain
they are, what changed between vintages, and where the data can be misread.**

The toolkit downloads a curated subset of the official NGFS Phase V and Phase IV scenarios with
[`pyam`](https://pyam-iamc.readthedocs.io), runs 12 automated data-quality and usability checks, and generates
a two-page briefing note on France in English and French. An interactive Streamlit app lets you browse everything.

All figures in this repository come from the real NGFS data (accessed 19 December 2026). The raw data itself is not
committed (see [Data and licence](#data-and-licence)).

![France GDP by risk channel](docs/figures/france_gdp_channels.png)

## What it does

| Module | What it answers |
|---|---|
| `ngfs_lab/fetch.py` | Downloads 3 blocks of variables (world pathways, France downscaled pathways, NiGEM macro results for France, Europe and the world) for each vintage, and caches them locally with metadata (date, pyam version, query). |
| `ngfs_lab/catalog.py` | Tidies the IAMC data: model family, NiGEM risk channel (transition / physical / combined), measure type (level, % or pp deviation from baseline), clean labels, and a **flag on every output affected by the retraction of Kotz et al. (2024)**. |
| `ngfs_lab/analysis.py` | Median and range across the three IAMs, France macro impacts by channel, physical share of the combined GDP impact, sector emissions, model spread and Phase IV vs Phase V comparison. |
| `ngfs_lab/quality.py` | 12 checks with a severity (Issue, Caution, Info), the evidence computed from the data, and a suggestion for users or for the scenario documentation. |
| `ngfs_lab/briefing.py` | A user briefing on France in English and French. Every number is computed, so the note regenerates in one command when a new vintage is published. |
| `app/streamlit_app.py` | Interactive explorer: pathways, France macro impacts, model uncertainty, vintage comparison, data checks. |

## Main findings (Phase V, median of GCAM, MESSAGEix-GLOBIOM and REMIND-MAgPIE)

- **World carbon price, Net Zero 2050:** about $183/t CO2 in 2030 and $749/t in 2050, but the three models range from
  $102 to $257 in 2030 and from $461 to $1,260 in 2050.
- **France's energy CO2, Net Zero 2050:** 266 Mt in 2020, 181 Mt in 2030, -34 Mt in 2050 (net negative thanks to the
  energy-supply sector). Still 248 Mt in 2050 under Current Policies.
- **France GDP, transition risk only:** -0.4% vs baseline in 2050 in Net Zero 2050 (models: -1.3% to +0.5%), -0.8% in
  Delayed transition, with inflation up to +0.3 pp and the policy rate up to +0.5 pp.
- **France GDP, combined:** -6.8% in 2050 in Net Zero 2050, but **87% to 96% of the combined impact comes from the chronic
  physical channel**, which relies on the retracted Kotz et al. (2024) damage function. In Phase IV, the same figure was -1.2%.
- **Warming in 2100:** 1.4 °C in Net Zero 2050 vs 2.9 °C under Current Policies (MAGICC, median).

Full notes: [English](docs/briefing_france_en.md) · [French](docs/briefing_france_fr.md) ·
[Data-quality report](docs/data_quality_report.md) · [Methodology](docs/methodology.md)

## Data-quality checks

| ID | Severity | Finding |
|---|---|---|
| Q01 | Issue | The "Below 2°C" scenario comes back as "Below 2?C" in the timeseries returned by the API (5,545 rows), while the scenario index uses the right name. |
| Q02 | Caution | 57% of the rows in this extract depend on the retracted damage function, and the data itself carries no flag. |
| Q03 | Caution | Headline "combined" GDP losses for France are 87-96% physical risk. |
| Q04 | Caution | Transition + physical does not exactly add up to combined (gap up to 0.33 pp): there is an interaction term. |
| Q05 | Info | GDP deviations are published in two units with identical % values. |
| Q06 | Caution | Under Current Policies, carbon prices follow different model conventions (GCAM $0, MESSAGE $2.4, REMIND $10.3 in 2030). |
| Q07 | Caution | The models disagree by a factor of 2 to 4 on carbon prices. |
| Q08-Q10 | Info | Coverage gaps (no NiGEM results for Low demand, Current Policies only in the physical channel) and different time grids. |
| Q11-Q12 | Info | Model versions and 887 added / 159 removed variable names between Phase IV and Phase V. |

![Data checks in the app](docs/figures/app_data_checks.png)

## Quick start

```bash
pip install -r requirements.txt
python -m ngfs_lab fetch      # downloads the subset from the IIASA NGFS Scenario Explorer (about 1-2 minutes)
python -m ngfs_lab report     # quality report, figures, briefing notes, derived key figures
streamlit run app/streamlit_app.py
pytest -q                     # 11 offline tests on synthetic data, no download needed
```

The app also downloads the data by itself on first launch if the local cache is empty, so it can be deployed on
Streamlit Community Cloud without committing any NGFS data.

When Phase VI is published, add one line in `ngfs_lab/config.py` (`VINTAGES`) and rerun `fetch` and `report`.

## Project structure

```
ngfs_lab/        fetch, catalog, analysis, quality, figures, briefing, CLI
app/             Streamlit explorer
tests/           offline tests on a synthetic IAMC dataset
docs/            briefing notes (EN/FR), data-quality report, methodology, figures
data/derived/    a few aggregated key figures (medians and ranges), no raw data
data/cache/      local download cache (git-ignored)
```

## Data and licence

- Data: NGFS Climate Scenarios, Phase V (November 2024) and Phase IV (November 2023), hosted by IIASA and accessed with
  `pyam.read_iiasa`. The NGFS data licence is adapted from CC BY 4.0: it allows research and commercial use but restricts
  the redistribution of substantial parts of the data. This repository therefore stores no raw NGFS data. Only a few
  aggregated figures derived from it are included, with attribution.
- Phase V physical-risk outputs rely on Kotz, Levermann and Wenz (2024), retracted by *Nature* in December 2025. Following
  the NGFS notice to users, the toolkit flags the REMIND-MAgPIE integrated-damage runs, the NiGEM physical and combined
  channels, and the post-processed damage variables. Transition-risk results and earlier vintages are not affected.
- Code: MIT licence.

This is an independent student project. It is not affiliated with or endorsed by the NGFS, IIASA or any central bank.

## Credits and inspiration

- [pyam](https://github.com/IAMconsortium/pyam) (IIASA and the IAMC community) for data access and the IAMC format.
- The NGFS Scenario Explorer and the NGFS Scenarios Portal, whose documentation guided the variable choices and the
  reading of the NiGEM channels.
- The Climate Impact Explorer by Climate Analytics, for the idea of country-level views.

Developed with the help of an AI coding assistant. The questions, the checks and the interpretation of the results
were reviewed by the author, and every number in the notes is computed from the data by the code in this repository.

---

### Résumé en français

**NGFS Scenario Lab** explore les scénarios climatiques de long terme du NGFS (Phase V et Phase IV) du point de vue d'un
utilisateur. L'outil télécharge un sous-ensemble des données officielles avec `pyam`, réalise 12 contrôles de qualité et
d'usage, compare les deux versions et rédige automatiquement une note de synthèse sur la France en anglais et en
français. Une application Streamlit permet de tout explorer.

Principaux résultats : dans Net Zero 2050, le prix mondial du carbone atteint environ 183 $/t en 2030 (de 102 à 257 $
selon les modèles) ; les émissions de CO2 énergétiques de la France passent de 266 Mt en 2020 à 181 Mt en 2030 ; le
risque de transition seul réduit le PIB français d'environ 0,4 % en 2050 par rapport au scénario de référence, tandis que
87 à 96 % des pertes « combinées » viennent du risque physique, dont l'estimation repose sur une étude rétractée en
décembre 2025. Aucune donnée brute du NGFS n'est publiée dans ce dépôt.
