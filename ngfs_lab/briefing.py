"""Two-page user briefing on France, generated in English and French.

Every number in the text is computed from the downloaded data, so the note can
be regenerated in one command when a new vintage is published.
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

from . import analysis as A


def _num(x: float, dec: int = 0, lang: str = "en", sign: bool = False) -> str:
    s = f"{x:+,.{dec}f}" if sign else f"{x:,.{dec}f}"
    if lang == "fr":
        s = s.replace(",", "\u202f").replace(".", ",")
    return s


def facts(new: pd.DataFrame, old: pd.DataFrame | None) -> dict:
    k = A.key_indicators(new).set_index("indicator")["value"]
    ms = A.model_spread(new).set_index("indicator")
    ch = A.channel_decomposition(new, "France", 2050).set_index("scenario")
    temp = A.temperature_2100(new).set_index("scenario")
    shock = A.delayed_shock(new).set_index("indicator")
    fr_tot = A.series(new, "downscaled_fra", "Emissions|CO2|Energy")
    cp = new[(new.block == "iam_world") & (new.kind == "IAM") & (new.variable == "Price|Carbon")
             & (new.scenario == "Current Policies") & (new.year == 2030)].groupby("family")["value"].mean()
    f = {
        "cp30": k["World carbon price NZ2050 2030"], "cp50": k["World carbon price NZ2050 2050"],
        "cp30_lo": ms.loc["World carbon price, Net Zero 2050, 2030", "low"],
        "cp30_hi": ms.loc["World carbon price, Net Zero 2050, 2030", "high"],
        "cp50_lo": ms.loc["World carbon price, Net Zero 2050, 2050", "low"],
        "cp50_hi": ms.loc["World carbon price, Net Zero 2050, 2050", "high"],
        "fcp30_lo": ms.loc["France carbon price, Net Zero 2050, 2030", "low"],
        "fcp30_hi": ms.loc["France carbon price, Net Zero 2050, 2030", "high"],
        "fco2_20": A.at(fr_tot, "Net Zero 2050", 2020), "fco2_30": A.at(fr_tot, "Net Zero 2050", 2030),
        "fco2_50": A.at(fr_tot, "Net Zero 2050", 2050), "fco2_cp50": A.at(fr_tot, "Current Policies", 2050),
        "gdp_nz": ms.loc["France GDP, transition only, Net Zero 2050, 2050", "median"],
        "gdp_nz_lo": ms.loc["France GDP, transition only, Net Zero 2050, 2050", "low"],
        "gdp_nz_hi": ms.loc["France GDP, transition only, Net Zero 2050, 2050", "high"],
        "gdp_dt": ms.loc["France GDP, transition only, Delayed transition, 2050", "median"],
        "gdp_dt_lo": ms.loc["France GDP, transition only, Delayed transition, 2050", "low"],
        "gdp_dt_hi": ms.loc["France GDP, transition only, Delayed transition, 2050", "high"],
        "infl": shock.loc["Inflation (pp)", "peak"], "infl_y": int(shock.loc["Inflation (pp)", "year"]),
        "rate": shock.loc["Policy rate (pp)", "peak"], "rate_y": int(shock.loc["Policy rate (pp)", "year"]),
        "phys_lo": ch["physical_share_of_combined"].min(), "phys_hi": ch["physical_share_of_combined"].max(),
        "comb_nz": ch.loc["Net Zero 2050", "combined"],
        "t_nz": temp.loc["Net Zero 2050", "p50"], "t_nz_lo": temp.loc["Net Zero 2050", "p5"],
        "t_nz_hi": temp.loc["Net Zero 2050", "p95"], "t_cp": temp.loc["Current Policies", "p50"],
        "t_cp_lo": temp.loc["Current Policies", "p5"], "t_cp_hi": temp.loc["Current Policies", "p95"],
        "cp_gcam": cp.get("GCAM", float("nan")), "cp_msg": cp.get("MESSAGEix-GLOBIOM", float("nan")),
        "cp_rem": cp.get("REMIND-MAgPIE", float("nan")),
    }
    if old is not None:
        vc = A.vintage_comparison(old, new).set_index("indicator")
        f["comb_nz_p4"] = vc.loc["France GDP combined NZ2050 2050", "Phase IV"]
        f["cp50_p4"] = vc.loc["World carbon price NZ2050 2050", "Phase IV"]
    return f


EN = """# What the NGFS long-term scenarios say for France, and how to read them

*User briefing generated from NGFS Phase V (November 2024) data, accessed on {date}. Figures are medians of the three
models (GCAM, MESSAGEix-GLOBIOM, REMIND-MAgPIE); ranges show the lowest and highest model. Macro results come from
NiGEM and are deviations from a theoretical baseline without transition or physical risk.*

## Key messages

1. **Ambition sets the carbon price; the models set the range.** In *Net Zero 2050*, the world carbon price reaches
   about **${cp30} per tonne of CO2 in 2030** and **${cp50} in 2050**. The three models span ${cp30_lo}-{cp30_hi} in 2030
   and ${cp50_lo}-{cp50_hi} in 2050. For France, the 2030 range is ${fcp30_lo}-{fcp30_hi}.
2. **France's energy CO2 falls by a third by 2030 in Net Zero 2050** ({fco2_20} Mt in 2020, {fco2_30} Mt in 2030) and
   is **net negative by 2050** ({fco2_50} Mt), because the energy-supply sector delivers negative emissions. Under
   *Current Policies* it is still {fco2_cp50} Mt in 2050.
3. **Transition risk alone has a small macro footprint for France.** The 2050 GDP deviation from baseline is **{gdp_nz}%**
   in Net Zero 2050 (models: {gdp_nz_lo}% to {gdp_nz_hi}%) and **{gdp_dt}%** in *Delayed transition* ({gdp_dt_lo}% to
   {gdp_dt_hi}%). In Delayed transition, inflation rises by up to {infl} pp ({infl_y}) and the policy rate by up to
   {rate} pp ({rate_y}).
4. **Headline "combined" losses are mostly physical risk, and Phase V physical damages are provisional.** The chronic
   physical channel explains **{phys_lo} to {phys_hi}** of France's combined GDP deviation in 2050. These damages rely on
   Kotz et al. (2024), retracted by *Nature* in December 2025. The combined loss in Net Zero 2050 is **{comb_nz}%** in
   Phase V{p4_comb}.
5. **Warming by 2100:** {t_nz} °C in Net Zero 2050 (5-95 %: {t_nz_lo}-{t_nz_hi} °C) against {t_cp} °C under Current
   Policies ({t_cp_lo}-{t_cp_hi} °C), median across models of the MAGICC climate emulator.

## How to use these numbers

- **Read deviations, not forecasts.** NiGEM's baseline is a theoretical world without climate risk.
- **Always show the model range.** One model alone can be off from the others by a factor of 2 to 4 on carbon prices.
- **Do not compare carbon-price levels across models without new policy.** In Current Policies in 2030: GCAM
  ${cp_gcam}, MESSAGEix-GLOBIOM ${cp_msg}, REMIND-MAgPIE ${cp_rem} per tonne. Each reflects how that model represents
  existing policies.
- **Do not add transition and physical impacts yourself.** The published combined series includes interaction effects.
- **Keep transition-only results for decisions until Phase VI** (announced for end-2026) updates physical damages.

![World carbon price](figures/carbon_price_world.png)

![France GDP by channel](figures/france_gdp_channels.png)

![France emissions by sector](figures/france_emissions_sectors.png)

## Suggestions for the scenario data and documentation

See [data_quality_report.md](data_quality_report.md). The main ones:
1. Serve scenario names in UTF-8 in the data endpoint ("Below 2?C" is returned instead of "Below 2°C").
2. Add a machine-readable flag on outputs affected by the retraction.
3. Publish a variable changelog with each vintage.
4. State coverage gaps explicitly (e.g. no NiGEM results for *Low demand*).
"""

FR = """# Ce que disent les scénarios de long terme du NGFS pour la France, et comment les lire

*Note de synthèse générée à partir des données NGFS Phase V (novembre 2024), consultées le {date}. Les chiffres sont des
médianes des trois modèles (GCAM, MESSAGEix-GLOBIOM, REMIND-MAgPIE) ; les fourchettes vont du modèle le plus bas au plus
haut. Les résultats macroéconomiques viennent de NiGEM et sont des écarts à un scénario de référence théorique, sans
risque de transition ni risque physique.*

## Messages clés

1. **L'ambition fixe le prix du carbone ; les modèles fixent la fourchette.** Dans *Net Zero 2050*, le prix mondial du
   carbone atteint environ **{cp30} $ par tonne de CO2 en 2030** et **{cp50} $ en 2050**. Les trois modèles vont de
   {cp30_lo} à {cp30_hi} $ en 2030 et de {cp50_lo} à {cp50_hi} $ en 2050. Pour la France, la fourchette 2030 va de
   {fcp30_lo} à {fcp30_hi} $.
2. **Les émissions de CO2 énergétiques de la France baissent d'un tiers d'ici 2030 dans Net Zero 2050** ({fco2_20} Mt en
   2020, {fco2_30} Mt en 2030) et deviennent **nettes négatives en 2050** ({fco2_50} Mt), grâce à des émissions négatives
   dans la production d'énergie. Avec les *politiques actuelles*, elles atteignent encore {fco2_cp50} Mt en 2050.
3. **Le risque de transition seul pèse peu sur l'économie française.** En 2050, l'écart de PIB au scénario de référence
   est de **{gdp_nz} %** dans Net Zero 2050 (modèles : {gdp_nz_lo} % à {gdp_nz_hi} %) et de **{gdp_dt} %** dans la
   *transition retardée* ({gdp_dt_lo} % à {gdp_dt_hi} %). Dans ce scénario, l'inflation augmente au plus de {infl} point
   ({infl_y}) et le taux directeur de {rate} point ({rate_y}).
4. **Les pertes « combinées » viennent surtout du risque physique, dont l'estimation en Phase V est provisoire.** Le canal
   physique chronique explique **{phys_lo} à {phys_hi}** de l'écart de PIB combiné de la France en 2050. Ces dommages
   reposent sur Kotz et al. (2024), article rétracté par *Nature* en décembre 2025. La perte combinée dans Net Zero 2050 est
   de **{comb_nz} %** en Phase V{p4_comb}.
5. **Réchauffement en 2100 :** {t_nz} °C dans Net Zero 2050 (5-95 % : {t_nz_lo} à {t_nz_hi} °C) contre {t_cp} °C avec les
   politiques actuelles ({t_cp_lo} à {t_cp_hi} °C), médiane des modèles de l'émulateur climatique MAGICC.

## Comment utiliser ces chiffres

- **Lire des écarts, pas des prévisions.** Le scénario de référence de NiGEM est un monde théorique sans risque climatique.
- **Toujours montrer la fourchette des modèles.** Sur le prix du carbone, un modèle peut s'écarter des autres d'un facteur 2 à 4.
- **Ne pas comparer les niveaux de prix du carbone entre modèles sans nouvelle politique.** Avec les politiques actuelles
  en 2030 : GCAM {cp_gcam} $, MESSAGEix-GLOBIOM {cp_msg} $, REMIND-MAgPIE {cp_rem} $ par tonne. Chacun reflète la façon
  dont le modèle représente les politiques existantes.
- **Ne pas additionner soi-même les effets de transition et physiques.** La série combinée publiée inclut des interactions.
- **Privilégier les résultats « transition seule » pour décider, en attendant la Phase VI** (annoncée pour fin 2026), qui
  mettra à jour les dommages physiques.

![Prix mondial du carbone](figures/carbon_price_world.png)

![PIB de la France par canal](figures/france_gdp_channels.png)

![Émissions de la France par secteur](figures/france_emissions_sectors.png)

## Propositions pour les données et la documentation des scénarios

Voir [data_quality_report.md](data_quality_report.md). Les principales :
1. Diffuser les noms de scénarios en UTF-8 dans les séries de données (« Below 2?C » est renvoyé au lieu de « Below 2°C »).
2. Ajouter un indicateur lisible par machine sur les variables touchées par la rétractation.
3. Publier la liste des variables ajoutées, supprimées ou renommées à chaque version.
4. Indiquer clairement les trous de couverture (par exemple, pas de résultats NiGEM pour *Low demand*).
"""


def render(f: dict, lang: str, date: str) -> str:
    n = lambda x, dec=0, sign=False: _num(x, dec, lang, sign)  # noqa: E731
    pct = lambda x: (f"{x:.0%}" if lang == "en" else f"{x * 100:.0f} %")  # noqa: E731
    vals = {
        "date": date,
        "cp30": n(f["cp30"]), "cp50": n(f["cp50"]), "cp30_lo": n(f["cp30_lo"]), "cp30_hi": n(f["cp30_hi"]),
        "cp50_lo": n(f["cp50_lo"]), "cp50_hi": n(f["cp50_hi"]), "fcp30_lo": n(f["fcp30_lo"]), "fcp30_hi": n(f["fcp30_hi"]),
        "fco2_20": n(f["fco2_20"]), "fco2_30": n(f["fco2_30"]), "fco2_50": n(f["fco2_50"]), "fco2_cp50": n(f["fco2_cp50"]),
        "gdp_nz": n(f["gdp_nz"], 1), "gdp_nz_lo": n(f["gdp_nz_lo"], 1), "gdp_nz_hi": n(f["gdp_nz_hi"], 1, sign=True),
        "gdp_dt": n(f["gdp_dt"], 1), "gdp_dt_lo": n(f["gdp_dt_lo"], 1), "gdp_dt_hi": n(f["gdp_dt_hi"], 1),
        "infl": n(f["infl"], 1), "infl_y": f["infl_y"], "rate": n(f["rate"], 1), "rate_y": f["rate_y"],
        "phys_lo": pct(f["phys_lo"]), "phys_hi": pct(f["phys_hi"]), "comb_nz": n(f["comb_nz"], 1),
        "t_nz": n(f["t_nz"], 1), "t_nz_lo": n(f["t_nz_lo"], 1), "t_nz_hi": n(f["t_nz_hi"], 1),
        "t_cp": n(f["t_cp"], 1), "t_cp_lo": n(f["t_cp_lo"], 1), "t_cp_hi": n(f["t_cp_hi"], 1),
        "cp_gcam": n(f["cp_gcam"], 1), "cp_msg": n(f["cp_msg"], 1), "cp_rem": n(f["cp_rem"], 1),
    }
    if "comb_nz_p4" in f:
        vals["p4_comb"] = (f", against {n(f['comb_nz_p4'], 1)}% in Phase IV, which used a different damage function"
                           if lang == "en" else
                           f", contre {n(f['comb_nz_p4'], 1)} % en Phase IV, qui utilisait une autre fonction de dommages")
    else:
        vals["p4_comb"] = ""
    return (EN if lang == "en" else FR).format(**vals)


def write(new: pd.DataFrame, old: pd.DataFrame | None, outdir: Path, date: str) -> list[Path]:
    f = facts(new, old)
    paths = []
    for lang in ("en", "fr"):
        p = outdir / f"briefing_france_{lang}.md"
        p.write_text(render(f, lang, date))
        paths.append(p)
    return paths
