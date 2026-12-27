# Měření modelu proti referenci

Generováno `scripts/measure.py` z `dacia-logan.blend` a `reference/*.csv`. Rozdíl = model − reference. OK = v toleranci (výchozí 5 %, min. 5 mm).

| Systém | dílů | dílů s referencí | rozměrů | OK | odchylka | chybí v modelu | průměr \|rozdíl\| % | největší odchylka |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Spojka_Prevodovka | 35 | 5 | 8 | 8 | 0 | 0 | 1.0 | Kloub_vnitrni_prava ymax +5.4 % |
| Vyfuk | 23 | 5 | 6 | 6 | 0 | 0 | 0.6 | Vyfuk_navarek_lambda_horni cx -2.0 % |
| **Celkem** | 58 | 10 | 14 | 14 | 0 | 0 | 0.8 | |

Odchylky (seřazeno od největší):

| Díl | rozměr | reference mm | model mm | rozdíl mm | rozdíl % | zdroj |
| --- | --- | --- | --- | --- | --- | --- |
