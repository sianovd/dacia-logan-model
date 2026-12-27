# L4 Sání, LPG, Výfuk: kontrola podle fotek (2026-12-20)

Modul `scripts/L4_Sani.py` (`apply()`, běží po `L4_Motor`). Body a pixely: `kamery/overeni/Sani/body.txt`.
Porovnání po úpravě (oba moduly, `--module L4_Motor,L4_Sani`): `kamery/overeni/L4_Sani_30.jpg`, `_31.jpg`, `_33.jpg`,
`_34.jpg`, `_35.jpg` (motorový prostor), `_05.jpg`, `_07.jpg` (výfuk zezadu). Jen sání: `sani_only_31.jpg`, `sani_only_34.jpg`.
Před úpravou: `pred_33.jpg`, `pred_sani_34.jpg`, `pred_lpg_30.jpg`.

Body jsou triangulované příkazem `overeni.py tri` z kamer 19, 28, 30–35. Kontrola přesnosti: víčko brzdové
nádobky vychází na 0,5 cm v X a Y a 2 cm v Z od změřené polohy.
Všechny kamery fotí zepředu shora, takže hloubka podél paprsku je nejistá. Na pravé straně (−Y) pomáhají strmé
kamery 19 a 30 a přesnost je asi 2 cm. Vzadu vlevo (+Y) žádná strmá kamera není a přesnost v X a Z je asi ±5 cm.
Y je všude přesné na 1–2 cm.

## Tabulka po dílech

| Díl | Fotky | Stav | Přesnost | Poznámka |
| --- | --- | --- | --- | --- |
| Kryt filtru, `Vzduchovy_filtr_skrin` + `_viko` | 19, 28, 30–35 (detail 14) | **opraveno**: šířka 38 → 46 cm (y −0,285…0,175, střed o 5 cm k −Y), spodní hrana 0,765 → 0,705, horní plocha je šikmá (vpředu 0,735, vzadu 0,83, dřív rovná 0,855). Přední hrana x 0,27–0,32 (dřív 0,355), zadní hrana 0,115 (dřív 0,085). | 2 cm vpravo a vpředu, 4 cm vzadu vlevo | Obrys teď sedí na fotkách 30, 31, 33, 34, 35. Rozdíl 7–14 cm v `KONTROLA.md` byl skutečný: kryt byl úzký, posunutý k +Y a vysoko. |
| Výřez pro měrku | 30, 31, 33, 34, 35 | **opraveno**: y −0,13…−0,01 → −0,197…−0,112 (střed −0,155), dno x 0,274 | 1 cm | Souhlasí s L4_Motor (měrka y −0,15). Pravá část krytu (−Y) vyčnívá dopředu víc (x 0,318) než levá (0,296). |
| Vyvýšený díl vlevo vzadu, `_viko_vystupek` | 28, 31, 32, 33, 34, 35 | **opraveno**: prodloužen dozadu z x 0,085 na −0,045, nad škrticí klapku. Vrch 0,883 → 0,842, šikmá přední hrana od (0,138, 0,082) k (0,175, 0,175). | Y 1 cm, X a Z ±4 cm | Je to kanál z filtru dozadu dolů ke klapce. Potvrzuje výstup vzduchu u klapky. |
| Šroub Torx `_sroub_1` | 26, 30, 33 | **opraveno**: (0,097, −0,166) → (0,150, −0,300, 0,800) | 2 cm | Bod z L4_Motor, sedí na nový roh krytu. |
| Vložka, úchyty, hrdla odvětrání a převodovky pod krytem | – | posunuto s novým dnem krytu | nejde ověřit | Nejsou vidět. Vložka má obrys krytu zmenšený o 2,5 cm. |
| Šnorchl `Sani_snorchl` | 15, 29, 31, 33 | **opraveno**: tlustší (r 32 → 42 mm). Vede vodorovně před krytem v x ≈ 0,38 a z ≈ 0,71, od kolena vpravo (−Y) doleva. Do krytu vstupuje zespodu u y 0,04 (dřív předním čelem v z 0,78). | 2 cm | Vroubkovaná hadice obalená textilií. Koleno a úsek k nasávání za maskou jsou odhad, jdou dolů a nejsou vidět. |
| Hrdlo šnorchlu `Vzduchovy_filtr_hrdlo_snorchlu` | 31, 33 | **opraveno**: (0,367, 0,055, 0,785) → (0,305, 0,04, 0,70) | 2 cm | Černý nástavec pod levou částí krytu. |
| Sací potrubí `Sani_plenum` (+ víčko, šrouby, těsnění klapky) | 14, 26, 30, 31, 33, 34, 35 | **opraveno**: o (+3,7, −5,5, +13,5) cm a prodlouženo o 3 cm k −Y. Horní plocha je v z 0,79, konec u MAP v y −0,29. | 3 cm v Y, ±4 cm v X a Z | Na fotkách je horní plocha potrubí hned za zadní hranou krytu, ve výšce krytu. V modelu bylo o 13 cm níž (horní plocha 0,655). |
| Sací ramena `Sani_rameno_1–4` | – | konec u hlavy posunut s motorem o −4 cm, konec u potrubí s potrubím | nejde ověřit | Pod krytem. Tvar je odhad. |
| Příruba, těsnění a šrouby u hlavy, benzínové vstřikovače | – | posunuto s motorem o −4 cm | nejde ověřit | Podle L4_Motor. |
| Škrticí klapka (+ motorek, hrdlo, konektor, šrouby, spona) | 14, 26, 28, 31–35 | **opraveno** stejně jako potrubí, o +13,5 cm v Z. Střed teď (0,04, 0,044, 0,735). | 3 cm | Stříbrná klapka se sponou vlevo za krytem, hned u vyvýšeného dílu. Ve fotkách 31 a 34 sedí na 1–2 cm. Spona je ze 6 fotek v (−0,01, 0,054, 0,78). Díly patří do kolekce `Rizeni_motoru`, ale zadání je přidělilo sem. |
| Snímač MAP + konektor + šroub | 14, 26, 30, 31, 33, 34, 35 | **opraveno**: z (−0,04, −0,06, 0,60) na pravý konec potrubí (0,065, −0,262, 0,81) | 3 cm | Konektor Delphi je na fotkách v (0,09, −0,26, 0,83). Díly jsou v `Rizeni_motoru`. |
| Snímač teploty vzduchu + konektor | – | posunuto s potrubím | nejde ověřit | |
| Výstup z filtru `Vzduchovy_filtr_vystup` | 14, 26, 31 | **opraveno**: z 20 cm trubky je krátké hrdlo z vyvýšeného dílu do klapky | odhad | |
| Palivová lišta benzín (`Palivova_lista*`) | – | **opraveno**: zrcadleno dozadu nad vstřikovače (x 0,355 → 0,085) a posunuto s motorem o −4 cm. Konec `Palivove_vedeni` je přitažen k nové přípojce. | nejde ověřit | Prohození sání ji minulo, zůstala vpředu u výfuku 25 cm od vstřikovačů. |
| LPG trysky v sání `LPG_tryska_1–4` | 14, 26, 31, 34 | **opraveno**: z x 0,41 (předek, stará poloha sání) do horní strany ramen za krytem, (0,07, y válce, 0,755) | 3 cm | Na fotkách vedou čtyři tenké hadičky shora do potrubí hned za krytem. |
| LPG hadičky `LPG_hadicka_1–4` | 14, 26 | nová trasa: oblouk shora od vstřikovače LPG k trysce | odhad | |
| LPG rampa, vstřikovače, konektory, svazek u nich | – | posunuto s potrubím (+13,5 cm), teď z 0,82–0,85 za potrubím | nejde ověřit | Na fotkách není rampa jasně vidět. Hadičky přicházejí zezadu shora, to poloze odpovídá. |
| Snímač tlaku LPG + konektor | – | přesunuto z x 0,52 (předek) na pravý konec rampy LPG | odhad | Zbytek po prohození sání. |
| Hadice filtr → rampa LPG | – | nová trasa od filtru vpravo kolem krytu k rampě vzadu | odhad | |
| LPG filtr, reduktor, elektroventil, ECU LPG, nádrž, multiventil, vedení | 19, 30 | beze změny | nejde ověřit | Na místě filtru (0,40, −0,33) je na fotkách potrubí klimatizace a hrdlo oleje, filtr vidět není. Reduktor u přepážky vpravo zakrývají hadice. |
| Hadička k ventilu absorbéru `Hadice_purge_sani`, ventil | – | posunuto se sáním | odhad | |
| Výfukové svody, matice, tepelný štít, katalyzátor, příruba, těsnění, horní lambda (+ konektor a držák) | – | posunuto s motorem o −4 cm | nejde ověřit | Na fotkách shora jsou pod krytem a za šnorchlem. Ve fotce 15 pod šnorchlem žádný lesklý štít vidět není, je ale zakrytý. |
| Svodová trubka `Vyfuk_svodove_potrubi` | – | konec u katalyzátoru −4 cm, konec u pružné spojky beze změny | odhad | |
| Kabel horní lambdy | – | konec u sondy posunut o −4 cm | odhad | Je v `Rizeni_motoru`. |
| Koncovka výfuku `Koncovka` | 05, 07 | **opraveno**: zkrácena o 19 cm dopředu, teď končí v zadní části tlumiče (x −3,455, dřív −3,647) | 3 cm | Na fotkách 05 a 07 pod nárazníkem žádná koncovka není. V modelu trčela pod pravým rohem nárazníku. |
| Zadní tlumič + závěsy 4, 5 | 07 | posunuto o 5 cm dopředu, zadní konec trubky přitažen | odhad | Na fotce 07 vykukuje zadní spodní hrana tlumiče v modelu pořád trochu pod nárazníkem (`L4_Sani_07.jpg`). Model karoserie ale na této fotce sedí jen na 2–3 cm a pod nárazníkem je stín. Víc jsem neměnil. |
| Zbytek výfuku, palivová nádrž, čerpadlo, plnicí hrdla | – | beze změny | nejde ověřit | Na fotkách nejsou. |

## Sání vzadu, výfuk vpředu: ověření rozhodnutí

**Neplatí pro výfuk a ramena sání, vyvráceno 2026-12-25: viz [L4_Vyfuk.md](L4_Vyfuk.md). Sběrná část sání vzadu platí.**

Fotky rozhodnutí podporují, žádná ho nevyvrací:
- Za krytem u přepážky je černé plastové sací potrubí. Na jeho pravém konci (−Y) je snímač s konektorem Delphi,
  na levém konci stříbrná škrticí klapka se sponou (14, 26, 31, 34).
- Do horní strany potrubí vedou čtyři tenké hadičky LPG (14, 26), tedy trysky plynu jsou v sání vzadu.
- Vyvýšený díl krytu vede dozadu přímo nad klapku, je to výstup vzduchu z filtru.
- Šnorchl vstupuje do krytu zepředu zespodu. Filtr má tedy vstup vpředu a výstup vzadu ke klapce.
- Podle L4_Motor vedou kabely VN dozadu přes sací potrubí (renaultbook: kabely jsou připnuté na sání).

Výfuk sám na žádné fotce shora vidět není, proto potvrzení výfuku vpředu je jen nepřímé.
Fotka 27 (lambda sonda na trubce s tepelnou izolací vedle brzdových trubek na karoserii) nemá kameru.
Nedá se z ní určit, jestli je to dolní sonda pod motorem (jak předpokládá `Fotky_L4`), nebo něco jiného.
Proti rozhodnutí ale nesvědčí.

## Co zůstalo otevřené

1. Zadní a levá část krytu a celé sání mají nejistotu ±4–5 cm v X a Z (chybí strmá kamera z levé strany).
   Pomohla by fotka shora nad přepážkou nebo zleva.
2. LPG rampa, reduktor, filtr a jejich hadice nejsou na fotkách vidět. Polohy jsou z L3 a po prohození sání jen přenesené.
3. Šnorchl od kolena dolů k nasávání za maskou není vidět.
4. Výfuk pod autem, katalyzátor a obě lambdy nejsou vidět. Pomohla by fotka zespodu nebo zboku pod nárazník.
5. Zadní tlumič: jeho výšku a polohu podél auta fotky 05 a 07 přesně neurčí.

## Co je potřeba od jiných oblastí

- **Řízení motoru (`Rizeni_motoru`)**: v tomto modulu se pohnuly škrticí klapka (`Skrtici_klapka*`,
  `Konektor_skrtici_klapky`, `RM_Sroub_skrtici_klapky_*`), MAP (`Snimac_tlaku_sani`, `Konektor_MAP`, `RM_Sroub_MAP`),
  snímač teploty vzduchu a horní lambda s konektorem a držákem. Pokud je posouvá i modul Řízení, musí se domluvit,
  aby se posun nesečetl.
  Jejich svazky nejsou přitažené: `Svazek_k_skrtici_klapce`, `Svazek_k_MAP`, `Svazek_k_teplote_vzduchu`,
  `Svazek_k_lambda_horni`. Konce svazků teď visí asi 13–20 cm pod díly.
- **Brzdy / Palivo_Sani**: `Hadice_podtlak_posilovac` jsem neměnil. Její konec u sacího potrubí je nejspíš pořád ve staré výšce, asi 13 cm pod potrubím. Neověřil jsem to.
- **Motor / Zapalování**: kabely VN vedou podle fotek přes sací potrubí v z ≈ 0,78. Potrubí je teď v této výšce, takže to sedí s triangulací v `L4_Motor.md`.
- **Karoserie**: na fotce 07 sedí zadní nárazník modelu asi o 2–3 cm níž než na fotce.
