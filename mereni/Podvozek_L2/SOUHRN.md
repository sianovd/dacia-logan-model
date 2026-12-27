# Měření modelu proti referenci

Generováno `scripts/measure.py` z `dacia-logan.blend` a `reference/*.csv`. Rozdíl = model − reference. OK = v toleranci (výchozí 5 %, min. 5 mm).

| Systém | dílů | dílů s referencí | rozměrů | OK | odchylka | chybí v modelu | průměr \|rozdíl\| % | největší odchylka |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Brzdy | 64 | 12 | 24 | 24 | 0 | 0 | 0.0 | Brzdovy_kotouc_PL ymax -0.0 % |
| Kola | 8 | 4 | 12 | 12 | 0 | 0 | 0.0 | Pneu_PL cy +0.0 % |
| Predni_naprava | 32 | 4 | 4 | 4 | 0 | 0 | 0.0 | Tlumic_predni_PL dx +0.0 % |
| Rizeni | 18 | 2 | 2 | 2 | 0 | 0 | 6.1 | Spojovaci_tyc_PL dy +6.1 % |
| Zadni_naprava | 23 | 4 | 4 | 4 | 0 | 0 | 0.0 | Tlumic_zadni_L dx +0.0 % |
| **Celkem** | 145 | 26 | 46 | 46 | 0 | 0 | 0.3 | |

Odchylky (seřazeno od největší):

| Díl | rozměr | reference mm | model mm | rozdíl mm | rozdíl % | zdroj |
| --- | --- | --- | --- | --- | --- | --- |
