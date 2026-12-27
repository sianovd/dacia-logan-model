# Měření modelu proti referenci

Generováno `scripts/measure.py` z `dacia-logan.blend` a `reference/*.csv`. Rozdíl = model − reference. OK = v toleranci (výchozí 5 %, min. 5 mm).

| Systém | dílů | dílů s referencí | rozměrů | OK | odchylka | chybí v modelu | průměr \|rozdíl\| % | největší odchylka |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Brzdy | 96 | 13 | 32 | 30 | 2 | 0 | 2.2 | Posilovac_brzd cx -58.4 % |
| Chlazeni | 54 | 3 | 8 | 8 | 0 | 0 | 0.0 | Chladic dy -0.0 % |
| Dacia_Logan | 0 | 1 | 3 | 1 | 2 | 0 | 2.6 | @Dacia_Logan dx +5.3 % |
| Elektrika | 67 | 1 | 6 | 0 | 6 | 0 | 30.1 | Baterie dy +58.9 % |
| Interier | 39 | 4 | 10 | 10 | 0 | 0 | 3.6 | Dvirka_pojistkove_skrine cy -18.5 % |
| Karoserie | 114 | 18 | 42 | 36 | 6 | 0 | 0.8 | @Karoserie xmin +6.5 % |
| Kola | 20 | 8 | 28 | 28 | 0 | 0 | 0.0 | Disk_kola_PL dz -0.1 % |
| LPG | 77 | 2 | 8 | 8 | 0 | 0 | 0.0 | LPG_nadrz dx -0.0 % |
| Motor | 104 | 16 | 29 | 29 | 0 | 0 | 0.3 | Studna_svicky_1 dz +1.3 % |
| Osvetleni | 28 | 0 | 0 | 0 | 0 | 0 | — | — |
| Palivo_Sani | 77 | 0 | 0 | 0 | 0 | 0 | — | — |
| Predni_naprava | 63 | 12 | 24 | 24 | 0 | 0 | 0.1 | Horni_ulozeni_PL cy +0.6 % |
| Rizeni | 38 | 2 | 8 | 8 | 0 | 0 | 0.4 | Spojovaci_tyc_PL dy +0.9 % |
| Rizeni_motoru | 86 | 4 | 9 | 9 | 0 | 0 | 0.6 | Konektor_pedal_plynu cy -3.6 % |
| Skla | 17 | 4 | 8 | 8 | 0 | 0 | 0.0 | Stirka_ridic dy +0.0 % |
| Spojka_Prevodovka | 35 | 5 | 8 | 7 | 1 | 0 | 2.6 | Diferencial cz -13.3 % |
| Vyfuk | 26 | 2 | 2 | 0 | 2 | 0 | 3.4 | Koncovka xmin -5.2 % |
| Zadni_naprava | 37 | 6 | 8 | 8 | 0 | 0 | 0.0 | Pistnice_zadni_L dx +0.0 % |
| Zapalovani | 30 | 4 | 12 | 12 | 0 | 0 | 0.0 | Svicka_zavit_1 dx -0.0 % |
| **Celkem** | 1008 | 105 | 245 | 226 | 19 | 0 | 1.5 | |

Odchylky (seřazeno od největší):

| Díl | rozměr | reference mm | model mm | rozdíl mm | rozdíl % | zdroj |
| --- | --- | --- | --- | --- | --- | --- |
| Baterie | dy | 175.0 | 278.0 | 103.0 | 58.9 | https://cdn.group.renault.com/dac/ro/promotii-service/BateriiOEDacia.pdf.asset.pdf/a3a1f8731c.pdf |
| Baterie | dy | 175.0 | 278.0 | 103.0 | 58.9 | https://cdn.group.renault.com/dac/ro/promotii-service/BateriiOEDacia.pdf.asset.pdf/a3a1f8731c.pdf |
| Posilovac_brzd | cx | -450.0 | -187.0 | 263.0 | -58.4 | ROZHRANI.md (střed posilovače) |
| Baterie | dz | 190.0 | 160.0 | -30.0 | -15.8 | https://cdn.group.renault.com/dac/ro/promotii-service/BateriiOEDacia.pdf.asset.pdf/a3a1f8731c.pdf |
| Baterie | dz | 190.0 | 160.0 | -30.0 | -15.8 | https://cdn.group.renault.com/dac/ro/promotii-service/BateriiOEDacia.pdf.asset.pdf/a3a1f8731c.pdf |
| Baterie | dx | 207.0 | 175.0 | -32.0 | -15.5 | https://cdn.group.renault.com/dac/ro/promotii-service/BateriiOEDacia.pdf.asset.pdf/a3a1f8731c.pdf (Dacia OE L1 50 Ah 420 A 207x175x190, Logan II |
| Baterie | dx | 207.0 | 175.0 | -32.0 | -15.5 | https://cdn.group.renault.com/dac/ro/promotii-service/BateriiOEDacia.pdf.asset.pdf/a3a1f8731c.pdf (Dacia OE L1 50 Ah 420 A 207x175x190, Logan II |
| Diferencial | cz | 300.0 | 260.0 | -40.0 | -13.3 | ROZHRANI.md |
| Posilovac_brzd | cz | 720.0 | 630.0 | -90.0 | -12.5 | ROZHRANI.md (střed posilovače) |
| @Karoserie | xmin | -3676.0 | -3915.0 | -239.0 | 6.5 | https://www.user-manual.dacia.com/sites/dacia/files/Sandero_2_-_993-8_FRA.pdf (s. 6.8, Logan MCV: rozvor 2,634 + zadni previs 1,042) |
| @Karoserie | xmin | -3676.0 | -3915.0 | -239.0 | 6.5 | https://www.user-manual.dacia.com/sites/dacia/files/Sandero_2_-_993-8_FRA.pdf (s. 6.8, Logan MCV): rozvor 2,634 + zadni previs 1,042 |
| @Karoserie | dx | 4494.0 | 4730.2 | 236.2 | 5.3 | https://www.user-manual.dacia.com/sites/dacia/files/Sandero_2_-_993-8_FRA.pdf (DIMENSIONS 3/3 s. 6.8, Logan MCV: delka 4,494) |
| @Karoserie | dx | 4494.0 | 4730.2 | 236.2 | 5.3 | https://www.user-manual.dacia.com/sites/dacia/files/Sandero_2_-_993-8_FRA.pdf (s. 6.8, Logan MCV): delka 4,494 |
| @Dacia_Logan | dx | 4494.0 | 4730.2 | 236.2 | 5.3 | https://www.user-manual.dacia.com/sites/dacia/files/Sandero_2_-_993-8_FRA.pdf (DIMENSIONS 3/3, s. 6.8, Logan MCV: 0,818 + 2,634 + 1,042 = 4,494) |
| Koncovka | xmin | -3645.0 | -3455.0 | 190.0 | -5.2 | prirucka Dacia s. 6.8 (zadni konec auta X -3.676) |
| @Karoserie | zmax | 1550.0 | 1577.5 | 27.5 | 1.8 | https://www.user-manual.dacia.com/sites/dacia/files/Sandero_2_-_993-8_FRA.pdf (s. 6.8, Logan MCV: vyska 1,550 se stresnimi nosici, prazdne) |
| @Karoserie | zmax | 1550.0 | 1577.5 | 27.5 | 1.8 | https://www.user-manual.dacia.com/sites/dacia/files/Sandero_2_-_993-8_FRA.pdf (s. 6.8, Logan MCV): vyska 1,550 se stresnimi nosici |
| @Dacia_Logan | dz | 1550.0 | 1577.6 | 27.6 | 1.8 | https://www.user-manual.dacia.com/sites/dacia/files/Sandero_2_-_993-8_FRA.pdf (DIMENSIONS 3/3, s. 6.8: 1,550 a vide, avec barres de toit) |
| Koncovy_tlumic | cx | -3300.0 | -3250.0 | 50.0 | -1.5 | zadani L3 (koncovy tlumic X -3.30 vpravo) |
