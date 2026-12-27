# L4 Elektrika: kontrola podle fotek (2026-12-20)

Modul `scripts/L4_Elektrika.py` (`apply()`), kolekce `Elektrika` a `Rizeni_motoru`. Baterie (`Baterie*`, `Svorka_*`,
`Kryt_svorky_plus`) se nemění. Porovnání jsou v `kamery/overeni/L4_Elektrika_32.jpg`, `_33.jpg`, `_35.jpg` (celý model,
`--module L4_Elektrika,L4_Motor`) a v `L4_Elektrika_detail_32.jpg` (jen tato oblast). Pomocné skripty a výpisy:
`kamery/overeni/Elektrika/`.

Fotky (index z `overeni.py fotky`): 08 baterie, 10 a 12 pojistková skříň, 11 ECU, 32, 33 a 35 přehled s kamerou.

| Díl | Fotky | Stav | Přesnost | Poznámka |
| --- | --- | --- | --- | --- |
| Pojistková skříň motoru (`Pojistkova_skrin_motor`, `_viko`) | 32, 33, 35, 10, 12 | opraveno: střed z (0.12, 0.60, 0.65) na (0.17, 0.59, 0.76), tedy o 5 cm dopředu a o 11 cm výš. Skříň je užší a mělčí: 13,5 × 12,5 cm, výška vzadu 14 cm a vpředu 6 cm. Víko se svažuje dopředu, zadní hrana je ve výšce 0.84, přední ve výšce 0.76. | obrys ve snímku 1–2 cm, hloubka ±3 cm | Rohy víka jsou proložené obdélníkem ze tří fotek (rms 30 px, stejně jako chyba kamer). Všechny kamery míří zepředu shora, takže sklon víka a výška dna (0.70) jsou nejméně jisté. Dno určuje kabel minus, který vede pod přední hranou skříně. |
| Pojistky a relé ve skříni (`Pojistka_*`, `Patice_*`, `Rele_hlavni_Er5`, `Rele_cerpadla_Er3`) | 33, 35 | opraveno: patice a relé visely ve vzduchu na staré poloze před baterií (x 0.30–0.40). Teď jsou o (−0.225, +0.10) dál a se skříní přepočtené dovnitř. | podle skříně | Uvnitř skříně nejsou vidět. |
| ECU (`ECU`, `RM_ECU_*`) | 11, 32, 33, 35 | sedí | do 2 cm | Obrys stříbrné krabice se servisním štítkem sedí ve všech třech pohledech. |
| Konektory ECU (`Konektor_ECU_A/B`) | 10, 11, 32, 33, 35 | opraveno: z horní strany (z 0.79) na vnější bok u předního konce ECU (z 0.62–0.77, y o 6 cm ven), pootočené svisle | ~2 cm | Na fotkách jsou nahoře jen rezavý držák a štítek. Černé konektory s fialovými pojistkami jsou na boku směrem ke skříni. |
| Kabel minus (`Kabel_baterie_minus`) | 08, 32, 33, 35 | opraveno: od svorky vede ven k blatníku pod přední hranou pojistkové skříně, potom dopředu dolů. Dřív vedl za baterií. | 2 cm ve viditelné části | Vzdálený konec (kostřicí bod vpředu) se nemění, je odhad. |
| Kostřicí pásek k převodovce (`Kostrici_pasek_prevodovka`) | 08, 32 | opraveno: od minus svorky vede ven a pak dolů vedle baterie a jejího držáku (y 0.566). Konec u převodovky je o 4 cm níž (L4_Podvozek). Baterií neprochází. | horní část 2 cm, spodek odhad | |
| Kabel plus k pojistkové skříni (`Kabel_plus_pojistkova_skrin`) | 08, 32, 35 | opraveno: vede za baterií pod úrovní víka do spodku nové skříně | odhad | Na fotkách není vidět. V renderu 32/35 je za baterií vidět červený kabel, na fotce tam není. Kabel může být černý nebo vést níž. |
| Kabel startéru (`Kabel_starteru`) | 32, 08 | opraveno: končil ve vzduchu na staré poloze baterie (0.45, 0.45, 0.71). Teď vede od plus svorky podél vnitřní strany baterie dolů ke startéru. | odhad | Spodní část na fotkách není. |
| Buzení startéru (`Kabel_buzeni_starteru`) | 32 | opraveno: končilo ve vzduchu před baterií, teď vede do pojistkové skříně (relé startu, Renault UPC) | odhad | |
| Svazek motoru (`Svazek_motoru`, `RM_Spona_svazku_1–3`) | 32, 33, 10 | opraveno: začínal ve vzduchu na staré poloze ECU (0.16, 0.52, 0.82). Teď vede od spodního konektoru ECU za baterii a podél její vnitřní strany k motoru. Spony 1–3 jsou přesunuté na novou trasu (spona 2 byla uvnitř baterie). | odhad, za baterií není vidět | Část svazku na motoru se nemění, je jen o 4 cm níž. |
| Svazek do kabiny (`Svazek_do_kabiny`) | 32, 33 | opraveno: začínal ve vzduchu (0.24, 0.52, 0.82). Teď vede od horního konektoru ECU podél jejího boku dozadu k průchodce. | odhad | |
| Držák baterie (`Baterie_drzak`) | 08, 32 | sedí | – | Vanička pod baterií. |
| Přidržná patka (`Baterie_patka`, `Baterie_sroub_patky`) | 08 | opraveno: z vnějšího boku na přední lištu uprostřed (x 0.30–0.33, y 0.32–0.41) | nejisté | Na 08 je šroub vidět jen částečně, pod přední hranou baterie u jejího středu. |
| Díly na motoru: startér, alternátor, snímače, konektory vstřikovačů, svazky na motoru | – | posunuto o 4 cm níž s motorem (L4_Motor). Svazky a kabely, které vedou z motoru na karoserii, mají níž jen konec u motoru (váha podle \|y\|). | – | Z fotek se tu nic neověřovalo, díly jsou pod krytem motoru. |
| Snímač rychlosti a jeho konektor | – | posunuto o 4,5 cm níž s převodovkou (L4_Podvozek), takže je pod vaničkou baterie. Svazek ke snímači je nově veden pod vaničkou až ke konektoru, dřív u něj nekončil. | – | |
| Lambda dolní (sonda) | – | beze změny (je na výfuku), níž je jen konec kabelu u konektoru na motoru | – | |
| Houkačka | – | v modelu není | – | Na fotkách motorového prostoru ji nevidím (bude za maskou). |
| Pojistková skříň v kabině, OBD, palivové čerpadlo, pedál plynu | – | nejde ověřit | – | Nejsou na fotkách. |

## Otevřené

- Sklon víka a výška dna pojistkové skříně: chybí pohled z boku nebo shora s kamerou. Pomohla by kamera pro fotku 10
  nebo 12. Pokus o pózu fotky 08 jen z bodů baterie nevyšel (body leží skoro v rovině), proto jsem ho z
  `kamery/pozy_extra.json` smazal.
- Trasy plusového kabelu, kabelu startéru, buzení a svazků za baterií jsou odhad. Na fotkách shora je zakrývá baterie a ECU.
- Barva plusového kabelu k pojistkové skříni: v modelu je červený, na fotkách za baterií žádný červený kabel není.

## Potřeba od jiných oblastí

- Karoserie: věž tlumiče `Vez_tlumice_predni_L` je zjednodušená do širokého válce (x −0.115..0.115 až do z 0.64).
  Pojistková skříň (x od 0.10) do ní zasahuje asi 1,5 cm. Skutečná věž je pod deskou uložení užší.
- Převodovka (Podvozek): snímač rychlosti je pod vaničkou baterie, sedí na víku převodovky z L4_Podvozek. Kontrola
  kolize stojí za to.
