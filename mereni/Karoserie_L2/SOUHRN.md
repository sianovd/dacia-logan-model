# Měření modelu proti referenci

Generováno `scripts/measure.py` z `dacia-logan.blend` a `reference/*.csv`. Rozdíl = model − reference. OK = v toleranci (výchozí 5 %, min. 5 mm).

| Systém | dílů | dílů s referencí | rozměrů | OK | odchylka | chybí v modelu | průměr \|rozdíl\| % | největší odchylka |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Interier | 28 | 2 | 3 | 3 | 0 | 0 | 0.1 | OBD_zasuvka cz +0.2 % |
| Karoserie | 56 | 11 | 15 | 15 | 0 | 0 | 0.1 | @Karoserie xmax -0.5 % |
| Osvetleni | 12 | 0 | 0 | 0 | 0 | 0 | — | — |
| Skla | 15 | 3 | 3 | 3 | 0 | 0 | 0.0 | Stirka_ridic dy -0.0 % |
| **Celkem** | 111 | 16 | 21 | 21 | 0 | 0 | 0.1 | |

Odchylky (seřazeno od největší):

| Díl | rozměr | reference mm | model mm | rozdíl mm | rozdíl % | zdroj |
| --- | --- | --- | --- | --- | --- | --- |
