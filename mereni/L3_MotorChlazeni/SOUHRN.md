# Měření modelu proti referenci

Generováno `scripts/measure.py` z `dacia-logan.blend` a `reference/*.csv`. Rozdíl = model − reference. OK = v toleranci (výchozí 5 %, min. 5 mm).

| Systém | dílů | dílů s referencí | rozměrů | OK | odchylka | chybí v modelu | průměr \|rozdíl\| % | největší odchylka |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Chlazeni | 51 | 3 | 5 | 5 | 0 | 0 | 0.0 | Chladic dy -0.0 % |
| Motor | 92 | 16 | 21 | 21 | 0 | 0 | 0.4 | Studna_svicky_1 dz +1.3 % |
| **Celkem** | 143 | 19 | 26 | 26 | 0 | 0 | 0.3 | |

Odchylky (seřazeno od největší):

| Díl | rozměr | reference mm | model mm | rozdíl mm | rozdíl % | zdroj |
| --- | --- | --- | --- | --- | --- | --- |
