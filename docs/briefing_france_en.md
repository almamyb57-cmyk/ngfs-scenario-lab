# What the NGFS long-term scenarios say for France, and how to read them

*User briefing generated from NGFS Phase V (November 2024) data, accessed on 2026-12-19. Figures are medians of the three
models (GCAM, MESSAGEix-GLOBIOM, REMIND-MAgPIE); ranges show the lowest and highest model. Macro results come from
NiGEM and are deviations from a theoretical baseline without transition or physical risk.*

## Key messages

1. **Ambition sets the carbon price; the models set the range.** In *Net Zero 2050*, the world carbon price reaches
   about **$183 per tonne of CO2 in 2030** and **$749 in 2050**. The three models span $102-257 in 2030
   and $461-1,260 in 2050. For France, the 2030 range is $81-314.
2. **France's energy CO2 falls by a third by 2030 in Net Zero 2050** (266 Mt in 2020, 181 Mt in 2030) and
   is **net negative by 2050** (-34 Mt), because the energy-supply sector delivers negative emissions. Under
   *Current Policies* it is still 248 Mt in 2050.
3. **Transition risk alone has a small macro footprint for France.** The 2050 GDP deviation from baseline is **-0.4%**
   in Net Zero 2050 (models: -1.3% to +0.5%) and **-0.8%** in *Delayed transition* (-1.3% to
   -0.5%). In Delayed transition, inflation rises by up to 0.3 pp (2045) and the policy rate by up to
   0.5 pp (2049).
4. **Headline "combined" losses are mostly physical risk, and Phase V physical damages are provisional.** The chronic
   physical channel explains **87% to 96%** of France's combined GDP deviation in 2050. These damages rely on
   Kotz et al. (2024), retracted by *Nature* in December 2025. The combined loss in Net Zero 2050 is **-6.8%** in
   Phase V, against -1.2% in Phase IV, which used a different damage function.
5. **Warming by 2100:** 1.4 °C in Net Zero 2050 (5-95 %: 1.0-2.1 °C) against 2.9 °C under Current
   Policies (2.2-4.1 °C), median across models of the MAGICC climate emulator.

## How to use these numbers

- **Read deviations, not forecasts.** NiGEM's baseline is a theoretical world without climate risk.
- **Always show the model range.** One model alone can be off from the others by a factor of 2 to 4 on carbon prices.
- **Do not compare carbon-price levels across models without new policy.** In Current Policies in 2030: GCAM
  $0.0, MESSAGEix-GLOBIOM $2.4, REMIND-MAgPIE $10.3 per tonne. Each reflects how that model represents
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
