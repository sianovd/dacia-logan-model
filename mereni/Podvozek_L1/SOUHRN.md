# Měření modelu proti referenci

Generováno `scripts/measure.py` z `dacia-logan.blend` a `reference/*.csv`. Rozdíl = model − reference. OK = v toleranci (výchozí 5 %, min. 5 mm).

| Systém | dílů | dílů s referencí | rozměrů | OK | odchylka | chybí v modelu | průměr \|rozdíl\| % | největší odchylka |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Brzdy | 42 | 12 | 24 | 12 | 12 | 0 | 9.2 | Brzdovy_kotouc_PL dy -26.8 % |
| Kola | 8 | 4 | 12 | 12 | 0 | 0 | 0.0 | Pneu_PL cy +0.0 % |
| Predni_naprava | 32 | 4 | 4 | 2 | 2 | 0 | 17.2 | Tlumic_predni_PL dx +24.4 % |
| Rizeni | 18 | 2 | 2 | 2 | 0 | 0 | 9.1 | Spojovaci_tyc_PL dy -9.1 % |
| Zadni_naprava | 17 | 4 | 4 | 0 | 4 | 0 | 30.6 | Pistnice_zadni_L dx +45.5 % |
| **Celkem** | 117 | 26 | 46 | 28 | 18 | 0 | 9.3 | |

Odchylky (seřazeno od největší):

| Díl | rozměr | reference mm | model mm | rozdíl mm | rozdíl % | zdroj |
| --- | --- | --- | --- | --- | --- | --- |
| Pistnice_zadni_L | dx | 11.0 | 16.0 | 5.0 | 45.5 | https://spareto.com/products/trw-shock-absorber/jgt1340t (Piston rod diameter 11) |
| Pistnice_zadni_P | dx | 11.0 | 16.0 | 5.0 | 45.5 | https://spareto.com/products/trw-shock-absorber/jgt1340t (Piston rod diameter 11) |
| Brzdovy_kotouc_PL | dy | 41.0 | 30.0 | -11.0 | -26.8 | https://www.bremboparts.com/europe/en/catalogue/dacia-logan-ii-1-2/000058614-1 (09.5802.21 Height 41) |
| Brzdovy_kotouc_PP | dy | 41.0 | 30.0 | -11.0 | -26.8 | https://www.bremboparts.com/europe/en/catalogue/dacia-logan-ii-1-2/000058614-1 (09.5802.21 Height 41) |
| Tlumic_predni_PL | dx | 45.0 | 56.0 | 11.0 | 24.4 | https://spareto.com/products/trw-shock-absorber/jgm1152t (přední tlumič Logan 2012-: průměr 45, délky 350/503, pístnice 20, nahoře čep) |
| Tlumic_predni_PP | dx | 45.0 | 56.0 | 11.0 | 24.4 | https://spareto.com/products/trw-shock-absorber/jgm1152t (přední tlumič Logan 2012-: průměr 45, délky 350/503, pístnice 20, nahoře čep) |
| Brzdovy_buben_ZL | dy | 76.0 | 60.0 | -16.0 | -21.1 | https://spareto.com/products/delphi-brake-drum/bfr624 (Total brake drum height 76) |
| Brzdovy_buben_ZP | dy | 76.0 | 60.0 | -16.0 | -21.1 | https://spareto.com/products/delphi-brake-drum/bfr624 (Total brake drum height 76) |
| Desticka_vnejsi_PL | dy | 18.0 | 15.0 | -3.0 | -16.7 | https://www.bremboparts.com/europe/en/catalogue/dacia-logan-mcv-ii-1-2-lpg/000059720-1 (P 68 059: 140 x 18, Teves, do 04/2015) |
| Desticka_vnejsi_PP | dy | 18.0 | 15.0 | -3.0 | -16.7 | https://www.bremboparts.com/europe/en/catalogue/dacia-logan-mcv-ii-1-2-lpg/000059720-1 (P 68 059: 140 x 18, Teves, do 04/2015) |
| Desticka_vnitrni_PL | dy | 18.0 | 15.0 | -3.0 | -16.7 | https://www.bremboparts.com/europe/en/catalogue/dacia-logan-mcv-ii-1-2-lpg/000059720-1 (P 68 059: 140 x 18, Teves, do 04/2015) |
| Desticka_vnitrni_PP | dy | 18.0 | 15.0 | -3.0 | -16.7 | https://www.bremboparts.com/europe/en/catalogue/dacia-logan-mcv-ii-1-2-lpg/000059720-1 (P 68 059: 140 x 18, Teves, do 04/2015) |
| Tlumic_zadni_L | dx | 38.0 | 44.0 | 6.0 | 15.8 | https://spareto.com/products/trw-shock-absorber/jgt1340t (zadní tlumič Logan 2012-: průměr 38, délky 362/607, pístnice 11, nahoře čep, dole oko) |
| Tlumic_zadni_P | dx | 38.0 | 44.0 | 6.0 | 15.8 | https://spareto.com/products/trw-shock-absorber/jgt1340t (zadní tlumič Logan 2012-: průměr 38, délky 362/607, pístnice 11, nahoře čep, dole oko) |
| Brzdovy_kotouc_PL | dx | 259.0 | 240.0 | -19.0 | -7.3 | https://www.bremboparts.com/europe/en/catalogue/dacia-logan-ii-1-2/000058614-1 (09.5802.21: 259 x 20,6, výška 41, min. 17,7, větraný) |
| Brzdovy_kotouc_PP | dx | 259.0 | 240.0 | -19.0 | -7.3 | https://www.bremboparts.com/europe/en/catalogue/dacia-logan-ii-1-2/000058614-1 (09.5802.21: 259 x 20,6, výška 41, min. 17,7, větraný) |
| Brzdovy_kotouc_PL | dz | 259.0 | 240.0 | -19.0 | -7.3 | https://www.bremboparts.com/europe/en/catalogue/dacia-logan-ii-1-2/000058614-1 (09.5802.21) |
| Brzdovy_kotouc_PP | dz | 259.0 | 240.0 | -19.0 | -7.3 | https://www.bremboparts.com/europe/en/catalogue/dacia-logan-ii-1-2/000058614-1 (09.5802.21) |
