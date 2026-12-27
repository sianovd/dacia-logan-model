# Měření modelu proti referenci

Generováno `scripts/measure.py` z `dacia-logan.blend` a `reference/*.csv`. Rozdíl = model − reference. OK = v toleranci (výchozí 5 %, min. 5 mm).

| Systém | dílů | dílů s referencí | rozměrů | OK | odchylka | chybí v modelu | průměr \|rozdíl\| % | největší odchylka |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Karoserie | 105 | 18 | 27 | 27 | 0 | 0 | 0.1 | @Karoserie dy +0.7 % |
| Skla | 17 | 4 | 5 | 5 | 0 | 0 | 0.0 | Stirka_ridic dy +0.0 % |
| **Celkem** | 122 | 22 | 32 | 32 | 0 | 0 | 0.1 | |

Odchylky (seřazeno od největší):

| Díl | rozměr | reference mm | model mm | rozdíl mm | rozdíl % | zdroj |
| --- | --- | --- | --- | --- | --- | --- |
