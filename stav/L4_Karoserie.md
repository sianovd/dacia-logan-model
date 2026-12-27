# L4 Karoserie, Osvětlení, Skla, Kola, Zadní náprava, Interiér: kontrola podle fotek (2026-12-20)

Modul: `scripts/L4_Karoserie.py`. Porovnání: `kamery/overeni/L4_Karoserie_00.jpg`, `_04`, `_05`, `_07`
(před opravou `K0_*.jpg`, světlomety `K0svL_32/33.jpg`). Pomocný skript `kamery/overeni/Karoserie/plane.py`
spočítá průsečík paprsku z fotky s rovinou.

Kamery venkovních fotek jsou v `kamery/pozy_extra.json` a byly spočítané příkazem `overeni.py pose`, ohnisko 2540 px
(EXIF: všech 40 fotek má 5,88 mm). Body byly středy puklic, vrcholy pneu, kliky dveří a zrcátko.

| Fotka | Kamera | Průměrná chyba |
| --- | --- | --- |
| 00 | pravý bok | 12 px |
| 04 | levý bok | 10 px |
| 05 | zadní 3/4 zleva | 31 px |
| 07 | zadní 3/4 zprava | 19 px |

Fotky 01, 02, 03 a 06 kameru nemají. Fotky 01 a 02 byly jen prohlédnuté, z fotky 06 je změřená délka tyčí (viz tabulka).

## Rozměry celku
Model odpovídá údajům výrobce (auto-data.net, parkers.co.uk): délka 4,489 m (výrobce 4,492), rozvor 2,634 m,
převis vpředu 0,815 m (0,813) a vzadu 1,040 m (1,046), šířka 1,732 m (1,733), rozchod 1,49 m.
Na fotkách 00 a 04 sedí rozvor, výška střechy, okenní linie, kliky a zrcátka na 1–3 cm. Konce auta se v kamerách
00 a 04 promítají až o ~5 cm dál než na fotce. Model má vpředu i vzadu hranaté rohy, skutečné auto je má zaoblené.
Délku proto neměním.

## Díly

| díl | fotky | stav | přesnost | poznámka |
| --- | --- | --- | --- | --- |
| Příčné střešní tyče `Pricna_tyc_1/2` + patky | 00, 04, 06 | opraveno: přední o 41 cm dozadu (x −1,55 → −1,96), zadní o 15 cm dozadu (−2,45 → −2,60); délka 1,06 → 1,30 m | ±5 cm | patky triangulované na lištách (y ±0,52) z fotek 00 a 04; délka z fotky 06 (tyč 745 px, patky 595 px od sebe) |
| Podélné lišty `Stresni_nosic_L/P` | 00, 04 | sedí | ±5 cm | |
| Puklice `Puklice_*` | 04, 00 | opraveno: průměr 0,368 → 0,40 m | ±1 cm | poměr poloměru puklice k poloměru pneu z fotky 04 je 0,634–0,66 |
| Pneu `Pneu_*` | 04 | sedí (Ø 0,622 m) | ±1 cm | na boku je čitelné „R15“, šířka a profil ne; 185/65 R15 odpovídá |
| Dvířka nádrže + miska hrdla | 00, 07 | opraveno: střed o +26 cm v X a +20 cm v Z (na −2,68 / 0,975); velikost 0,13 × 0,12 → 0,22 × 0,185 m | ±3 cm | jsou nad zadním kolem hned za zadními dveřmi, na dvířkách je nálepka LPG |
| Tažné zařízení: koule a krk | 05, 07 (06 jen pohled) | opraveno: koule o 14 cm dozadu a 8 cm výš, na (−3,89; 0; 0,51); krk znovu postavený od nosníku | ±6 cm | triangulace 05 + 07 (odchylka paprsku 2 cm), ale kamery mají chybu 20–30 px. Nosník je beze změny |
| Zadní světla `Svetlo_zadni_*` | 00, 04, 06, 07 | sedí | ±5 cm | vzdálenost vnitřních hran z fotky 06 (podle SPZ 520 mm) je 1,22 m, model 1,26 m; výška 0,33 m |
| Zrcátka, kliky dveří | 00, 04, 05, 07 | sedí | ±2 cm | jsou to body, ze kterých jsou spočítané kamery |
| Okna (boční, zadní, čelní) | 00, 04, 07 | sedí | ±3 cm | |
| `Svetlomet_L` (originál) | 32, 33, 35 | sedí, beze změny | ±2 cm | hloubka do x 0,37–0,38 je správně, viz níže |
| `Svetlomet_P` | 33, 37 | sedí, beze změny | ±3 cm | **je to náhradní TYC**, viz níže |
| Mlhovky, blinkry, 3. brzdové světlo, osvětlení SPZ | 01–07 | nejde ověřit přesně | — | jsou vidět, ale bez měření; na první pohled sedí |
| Karoserie kolem motorového prostoru (věže, blatníky, čelo, torpédo) | 32, 33, 35 | neměněno (reference kamer) | — | viz „Otevřené“ |
| Přístrojový štít `Pristrojovy_stit` | 38, 39 | rozložení potvrzeno, polohu nejde ověřit | — | tři budíky: otáčkoměr, rychloměr 0–210 km/h a LCD s palivoměrem. Na fotkách není kamera ani měřítko |
| Ostatní interiér (sedadla, volant, konzola, pedály) | — | nejde ověřit | — | na fotkách není |
| Zadní náprava (`Zadni_naprava`) | 00, 04 | nejde ověřit | — | kryje ji kolo a nárazník. Sedí jen poloha nábojů (rozvor a rozchod) |

### Světlomety (známý problém „Svetlomet_L do x = 0,38“)
- Na fotkách 32, 33 a 35 jsou na horní straně pouzdra levého světlometu vidět dva sloupky a šroub plastového držáku
  na čele. Triangulace (odchylka paprsků 1–2 cm) dává:
  - sloupky (0,39; 0,59; 0,81) a (0,42; 0,55; 0,81);
  - šroub (0,37; 0,53; 0,83).
- Pouzdro tedy opravdu sahá dozadu k x ≈ 0,37–0,38. Hloubka modelu je správná. Od baterie (x 0,30) zbývá 8 cm.
- Rozdíl, který zůstal: skutečný zadní konec pouzdra je asi o 6–8 cm širší směrem k ose (do y ≈ 0,53, model od 0,618).
  Neměnil jsem to, protože ta část leží pod čelem karoserie, které je pevná reference.
- Štítek z fotky 37 říká „TYC, H4, E4 24082, 20-E611 R“. Na fotce 33 je stejný bílý štítek na **pravém** světlometu
  (v obrázku vlevo, u expanzní nádržky). Levý má jen lisovaný nápis bez štítku TYC.
  Náhradní TYC je tedy pravý (`Svetlomet_P`).

## Otevřené a co je potřeba od jiných oblastí
- **Hlavní session / `Fotky_L4.notes()`**: po modulech L4 přepisuje `Svetlomet_P["foto_L4"]` textem „který, z fotky
  nevíme“. Můj nález je proto uložený i v `Svetlomet_P["foto_L4_karoserie"]`. Prosím opravit text v `notes()`
  na „pravý světlomet je TYC 20-E611 R“.
- **Podvozek / výfuk**: na renderu z fotky 07 vyčnívá koncovka výfuku vpravo za nárazníkem, na fotkách 05, 06 a 07
  žádná koncovka vidět není. Stojí za kontrolu (koncovka bývá skrytá pod nárazníkem).
- Výška koule tažného (0,51 m) je na horní hranici. Přesnější bude kamera pro fotku 06 nebo fotka zboku zezadu.
- Rohy karoserie v půdorysu jsou hranaté (nárazníky, páté dveře). Na fotkách to dělá rozdíl obrysu ~5 cm. Kdyby
  na tom záleželo, chce to zaoblit tvar, ne posunout díly.
- Vnitřní zadní část pouzdra světlometů (viz výše) a poloha víčka H4 a konektoru nejsou na fotkách vidět.
