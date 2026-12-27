# Měření modelu proti referenci

Generováno `scripts/measure.py` z `dacia-logan.blend` a `reference/*.csv`. Rozdíl = model − reference. OK = v toleranci (výchozí 5 %, min. 5 mm).

| Systém | dílů | dílů s referencí | rozměrů | OK | odchylka | chybí v modelu | průměr \|rozdíl\| % | největší odchylka |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| (nenalezeno) | 0 | 0 | 2 | 0 | 0 | 2 | — | — |
| Chlazeni | 8 | 1 | 3 | 0 | 3 | 0 | 35.2 | Chladic dx +87.5 % |
| Elektrika | 5 | 1 | 3 | 2 | 1 | 0 | 5.6 | Baterie dx +16.9 % |
| LPG | 7 | 0 | 0 | 0 | 0 | 0 | — | — |
| Motor | 21 | 4 | 8 | 0 | 8 | 0 | 1.4 | Valec_1 dx +1.4 % |
| Palivo_Sani | 17 | 0 | 0 | 0 | 0 | 0 | — | — |
| Rizeni_motoru | 9 | 0 | 0 | 0 | 0 | 0 | — | — |
| Spojka_Prevodovka | 5 | 0 | 0 | 0 | 0 | 0 | — | — |
| Vyfuk | 7 | 0 | 0 | 0 | 0 | 0 | — | — |
| Zapalovani | 9 | 0 | 0 | 0 | 0 | 0 | — | — |
| **Celkem** | 88 | 6 | 16 | 2 | 12 | 2 | 9.5 | |

Odchylky (seřazeno od největší):

| Díl | rozměr | reference mm | model mm | rozdíl mm | rozdíl % | zdroj |
| --- | --- | --- | --- | --- | --- | --- |
| Chladic | dx | 16.0 | 30.0 | 14.0 | 87.5 | https://spareto.com/products/nissens-radiator-engine-cooling/637627 |
| Baterie | dx | 207.0 | 242.0 | 35.0 | 16.9 | https://cdn.group.renault.com/dac/ro/promotii-service/BateriiOEDacia.pdf.asset.pdf/a3a1f8731c.pdf (Dacia OE L1 50 Ah 420 A 207x175x190, Logan II |
| Chladic | dz | 398.0 | 350.0 | -48.0 | -12.1 | https://spareto.com/products/nissens-radiator-engine-cooling/637627 |
| Chladic | dy | 510.0 | 540.0 | 30.0 | 5.9 | https://spareto.com/products/nissens-radiator-engine-cooling/637627 (Nissens 637627, Logan II 1.2 od 10.2012, 55 kW) |
| Valec_1 | dx | 69.0 | 70.0 | 1.0 | 1.4 | https://www.auto-data.net/en/dacia-logan-ii-1.2-75hp-23608 (vrtani 69 mm, zdvih 76.8 mm) |
| Valec_2 | dx | 69.0 | 70.0 | 1.0 | 1.4 | https://www.auto-data.net/en/dacia-logan-ii-1.2-75hp-23608 (vrtani 69 mm, zdvih 76.8 mm) |
| Valec_3 | dx | 69.0 | 70.0 | 1.0 | 1.4 | https://www.auto-data.net/en/dacia-logan-ii-1.2-75hp-23608 (vrtani 69 mm, zdvih 76.8 mm) |
| Valec_4 | dx | 69.0 | 70.0 | 1.0 | 1.4 | https://www.auto-data.net/en/dacia-logan-ii-1.2-75hp-23608 (vrtani 69 mm, zdvih 76.8 mm) |
| Valec_1 | dy | 69.0 | 70.0 | 1.0 | 1.4 | https://www.auto-data.net/en/dacia-logan-ii-1.2-75hp-23608 |
| Valec_2 | dy | 69.0 | 70.0 | 1.0 | 1.4 | https://www.auto-data.net/en/dacia-logan-ii-1.2-75hp-23608 |
| Valec_3 | dy | 69.0 | 70.0 | 1.0 | 1.4 | https://www.auto-data.net/en/dacia-logan-ii-1.2-75hp-23608 |
| Valec_4 | dy | 69.0 | 70.0 | 1.0 | 1.4 | https://www.auto-data.net/en/dacia-logan-ii-1.2-75hp-23608 |
