# Ce que disent les scénarios de long terme du NGFS pour la France, et comment les lire

*Note de synthèse générée à partir des données NGFS Phase V (novembre 2024), consultées le 2026-12-19. Les chiffres sont des
médianes des trois modèles (GCAM, MESSAGEix-GLOBIOM, REMIND-MAgPIE) ; les fourchettes vont du modèle le plus bas au plus
haut. Les résultats macroéconomiques viennent de NiGEM et sont des écarts à un scénario de référence théorique, sans
risque de transition ni risque physique.*

## Messages clés

1. **L'ambition fixe le prix du carbone ; les modèles fixent la fourchette.** Dans *Net Zero 2050*, le prix mondial du
   carbone atteint environ **183 $ par tonne de CO2 en 2030** et **749 $ en 2050**. Les trois modèles vont de
   102 à 257 $ en 2030 et de 461 à 1 260 $ en 2050. Pour la France, la fourchette 2030 va de
   81 à 314 $.
2. **Les émissions de CO2 énergétiques de la France baissent d'un tiers d'ici 2030 dans Net Zero 2050** (266 Mt en
   2020, 181 Mt en 2030) et deviennent **nettes négatives en 2050** (-34 Mt), grâce à des émissions négatives
   dans la production d'énergie. Avec les *politiques actuelles*, elles atteignent encore 248 Mt en 2050.
3. **Le risque de transition seul pèse peu sur l'économie française.** En 2050, l'écart de PIB au scénario de référence
   est de **-0,4 %** dans Net Zero 2050 (modèles : -1,3 % à +0,5 %) et de **-0,8 %** dans la
   *transition retardée* (-1,3 % à -0,5 %). Dans ce scénario, l'inflation augmente au plus de 0,3 point
   (2045) et le taux directeur de 0,5 point (2049).
4. **Les pertes « combinées » viennent surtout du risque physique, dont l'estimation en Phase V est provisoire.** Le canal
   physique chronique explique **87 % à 96 %** de l'écart de PIB combiné de la France en 2050. Ces dommages
   reposent sur Kotz et al. (2024), article rétracté par *Nature* en décembre 2025. La perte combinée dans Net Zero 2050 est
   de **-6,8 %** en Phase V, contre -1,2 % en Phase IV, qui utilisait une autre fonction de dommages.
5. **Réchauffement en 2100 :** 1,4 °C dans Net Zero 2050 (5-95 % : 1,0 à 2,1 °C) contre 2,9 °C avec les
   politiques actuelles (2,2 à 4,1 °C), médiane des modèles de l'émulateur climatique MAGICC.

## Comment utiliser ces chiffres

- **Lire des écarts, pas des prévisions.** Le scénario de référence de NiGEM est un monde théorique sans risque climatique.
- **Toujours montrer la fourchette des modèles.** Sur le prix du carbone, un modèle peut s'écarter des autres d'un facteur 2 à 4.
- **Ne pas comparer les niveaux de prix du carbone entre modèles sans nouvelle politique.** Avec les politiques actuelles
  en 2030 : GCAM 0,0 $, MESSAGEix-GLOBIOM 2,4 $, REMIND-MAgPIE 10,3 $ par tonne. Chacun reflète la façon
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
