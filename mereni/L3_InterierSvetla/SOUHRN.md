# Měření modelu proti referenci

Generováno `scripts/measure.py` z `dacia-logan.blend` a `reference/*.csv`. Rozdíl = model − reference. OK = v toleranci (výchozí 5 %, min. 5 mm).

| Systém | dílů | dílů s referencí | rozměrů | OK | odchylka | chybí v modelu | průměr \|rozdíl\| % | největší odchylka |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Interier | 39 | 4 | 7 | 7 | 0 | 0 | 4.5 | Dvirka_pojistkove_skrine cy -18.5 % |
| Osvetleni | 28 | 0 | 0 | 0 | 0 | 0 | — | — |
| **Celkem** | 67 | 4 | 7 | 7 | 0 | 0 | 4.5 | |

Odchylky (seřazeno od největší):

| Díl | rozměr | reference mm | model mm | rozdíl mm | rozdíl % | zdroj |
| --- | --- | --- | --- | --- | --- | --- |
