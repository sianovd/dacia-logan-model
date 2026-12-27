# L4 Výfuk, zapalování a sání (2026-12-25)

Skript: `scripts/L4_Vyfuk.py`, běží poslední z oblastí L4.

**Oprava omylu z 20. 12. 2026:** výfuk je vzadu u přepážky, sací kanály hlavy vpředu. Vzadu nahoře leží jen sběrná část sání s klapkou, ramena vedou přes kryt ventilů dopředu. Důkaz: výkresy renaultbook (obr. 3105, 3163–3168, 3184, 3232) a `photos/IMG_20261220_121308559.jpg`. Záloha předchozího modelu: `zalohy/dacia-logan_2026-12-20.blend`.

| Díl | Zdroj | Stav | Přesnost | Poznámka |
| --- | --- | --- | --- | --- |
| Vyfukove_svody, matice, štít | obr. 3163–3168 | L3 / štít L2 | poloha asi ±3 cm | 5 matic 10 a pak 25 Nm |
| Priruba_katalyzatoru, Vyfuk_srouby_pruziny, kroužek | obr. 3184 | L3 | tvar odhad | 2 svorníky 6,5 Nm, matice 21 Nm; pružný vlnovec v modelu zrušen, na výkresu není |
| Katalyzator, Predni_trubka | obr. 3184, prodejci dílu | L3 / L2 | délka celku 790 mm ze zdroje; těleso ±15 % z obrázku | pod podlahou, ne u motoru; trasa odhad |
| Katalyzator_monolit, _rohoz | krosfou (kordierit) | L2 | tloušťky odhad | pro řez |
| Lambda_horni | fotka, obr. 3184 | L4 | ±3 cm | trčí nahoru za přírubou |
| Lambda_dolni | obr. 3184 | L2 | ±5 cm | za katalyzátorem |
| Zapalovaci_civka | obr. 3231, 3232 | L2 | těleso odhad | zadní strana sání, u rozvodů; pořadí vývodů neověřeno |
| Kabel_VN_1–4 | obr. 3231, fotka 121242952 | L3 | v modelu 329–375 mm, prodávaná sada asi 490 mm | skutečné mají větší oblouk |
| Sani_rameno_1–4 | obr. 3105 | L2 | průřez odhad | |
| Pistni_krouzky, Gufera_ventilu | obecný tvar | L1 | rozměr D4F nenalezen | pro výklad cesty oleje |

Zbývá: ramena sání se protínají se skříní vzduchového filtru, držákem trysek LPG a rukojetí měrky; přední trubka se dotýká hadic posilovače; štít se dotýká posilovače brzd. Porovnání s fotkami 30, 33 a 35 (`kamery/overeni/vyfuk_*.jpg`): kryt filtru, měrka, víčko oleje a baterie sedí jako předtím, kabely VN leží ve dvou párech na místě z fotky. Výfuk z těchto fotek vidět není.
Kontrolní rozměry obou navárků a výšky katalyzátoru v `reference/L3_PrevodovkaVyfuk.csv` jsou zneplatněné: byly odvozené z chybné polohy.
