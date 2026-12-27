# Měření modelu proti referenci

Generováno `scripts/measure.py` z `dacia-logan.blend` a `reference/*.csv`. Rozdíl = model − reference. OK = v toleranci (výchozí 5 %, min. 5 mm).

| Systém | dílů | dílů s referencí | rozměrů | OK | odchylka | chybí v modelu | průměr \|rozdíl\| % | největší odchylka |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Interier | 26 | 2 | 3 | 1 | 2 | 0 | 105.5 | OBD_zasuvka cy -306.7 % |
| Karoserie | 49 | 11 | 15 | 12 | 3 | 0 | 0.2 | @Karoserie dy -1.1 % |
| Osvetleni | 12 | 0 | 0 | 0 | 0 | 0 | — | — |
| Skla | 11 | 3 | 3 | 3 | 0 | 0 | 0.0 | Stirka_ridic dy +0.0 % |
| **Celkem** | 98 | 16 | 21 | 16 | 5 | 0 | 15.2 | |

Odchylky (seřazeno od největší):

| Díl | rozměr | reference mm | model mm | rozdíl mm | rozdíl % | zdroj |
| --- | --- | --- | --- | --- | --- | --- |
| OBD_zasuvka | cy | -300.0 | 620.0 | 920.0 | -306.7 | https://www.klavkarr.com/location-plug-connector-obd/Dacia-logan-2-1 (The OBD II connector is located on the passenger side / at the bottom of the glove box) |
| @Karoserie | dy | 1994.0 | 1973.0 | -21.0 | -1.1 | https://www.user-manual.dacia.com/sites/dacia/files/Sandero_2_-_993-8_FRA.pdf (s. 6.8, Logan MCV: sirka se zrcatky 1,994) |
| Zrcatko_L | ymax | 997.0 | 986.5 | -10.5 | -1.1 | https://www.user-manual.dacia.com/sites/dacia/files/Sandero_2_-_993-8_FRA.pdf (s. 6.8, sirka se zrcatky 1,994 / 2) |
| Zrcatko_P | ymin | -997.0 | -986.5 | 10.5 | -1.1 | https://www.user-manual.dacia.com/sites/dacia/files/Sandero_2_-_993-8_FRA.pdf (s. 6.8, sirka se zrcatky 1,994 / 2) |
| LPG_prepinac | cy | 0.0 | 200.0 | 200.0 | 0.0 | https://www.user-manual.dacia.com/sites/dacia/files/Sandero_2_-_993-8_FRA.pdf (Poste de conduite direction a gauche: 25 Frein a main, 26 Commande GPL, 27 Levier de vitesses) |
