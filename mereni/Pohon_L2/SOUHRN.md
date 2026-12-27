# Měření modelu proti referenci

Generováno `scripts/measure.py` z `dacia-logan.blend` a `reference/*.csv`. Rozdíl = model − reference. OK = v toleranci (výchozí 5 %, min. 5 mm).

| Systém | dílů | dílů s referencí | rozměrů | OK | odchylka | chybí v modelu | průměr \|rozdíl\| % | největší odchylka |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Chlazeni | 14 | 1 | 3 | 3 | 0 | 0 | 0.0 | Chladic dy -0.0 % |
| Elektrika | 14 | 1 | 3 | 3 | 0 | 0 | 0.0 | Baterie dx +0.0 % |
| LPG | 30 | 0 | 0 | 0 | 0 | 0 | — | — |
| Motor | 26 | 4 | 8 | 8 | 0 | 0 | 0.0 | Valec_1 dx +0.0 % |
| Palivo_Sani | 28 | 0 | 0 | 0 | 0 | 0 | — | — |
| Rizeni_motoru | 59 | 1 | 2 | 2 | 0 | 0 | 0.0 | Skrtici_klapka_hrdlo dx +0.0 % |
| Spojka_Prevodovka | 16 | 0 | 0 | 0 | 0 | 0 | — | — |
| Vyfuk | 13 | 0 | 0 | 0 | 0 | 0 | — | — |
| Zapalovani | 19 | 0 | 0 | 0 | 0 | 0 | — | — |
| **Celkem** | 219 | 7 | 16 | 16 | 0 | 0 | 0.0 | |

Odchylky (seřazeno od největší):

| Díl | rozměr | reference mm | model mm | rozdíl mm | rozdíl % | zdroj |
| --- | --- | --- | --- | --- | --- | --- |
