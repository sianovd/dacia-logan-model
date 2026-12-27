# Měření modelu proti referenci

Generováno `scripts/measure.py` z `dacia-logan.blend` a `reference/*.csv`. Rozdíl = model − reference. OK = v toleranci (výchozí 5 %, min. 5 mm).

| Systém | dílů | dílů s referencí | rozměrů | OK | odchylka | chybí v modelu | průměr \|rozdíl\| % | největší odchylka |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Brzdy | 96 | 13 | 24 | 24 | 0 | 0 | 0.0 | Brzdovy_kotouc_PL ymax -0.0 % |
| Kola | 20 | 8 | 16 | 16 | 0 | 0 | 0.0 | Disk_kola_PL dz -0.1 % |
| Zadni_naprava | 37 | 4 | 4 | 4 | 0 | 0 | 0.0 | Pistnice_zadni_L dx +0.0 % |
| **Celkem** | 153 | 25 | 44 | 44 | 0 | 0 | 0.0 | |

Odchylky (seřazeno od největší):

| Díl | rozměr | reference mm | model mm | rozdíl mm | rozdíl % | zdroj |
| --- | --- | --- | --- | --- | --- | --- |
