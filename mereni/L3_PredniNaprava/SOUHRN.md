# Měření modelu proti referenci

Generováno `scripts/measure.py` z `dacia-logan.blend` a `reference/*.csv`. Rozdíl = model − reference. OK = v toleranci (výchozí 5 %, min. 5 mm).

| Systém | dílů | dílů s referencí | rozměrů | OK | odchylka | chybí v modelu | průměr \|rozdíl\| % | největší odchylka |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Predni_naprava | 63 | 12 | 20 | 20 | 0 | 0 | 0.1 | Horni_ulozeni_PL cy +0.6 % |
| Rizeni | 38 | 2 | 6 | 6 | 0 | 0 | 0.3 | Spojovaci_tyc_PL dy +0.9 % |
| **Celkem** | 101 | 14 | 26 | 26 | 0 | 0 | 0.1 | |

Odchylky (seřazeno od největší):

| Díl | rozměr | reference mm | model mm | rozdíl mm | rozdíl % | zdroj |
| --- | --- | --- | --- | --- | --- | --- |
