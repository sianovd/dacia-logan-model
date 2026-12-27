# Interiér a osvětlení L3 – stav po dílech

Skript `scripts/InterierSvetla_L3.py` → `parts/InterierSvetla_L3.blend` (kolekce `Interier` a `Osvetleni`),
náhledy `renders/InterierSvetla_L3*.png`, měření `mereni/L3_InterierSvetla/`, reference
`reference/L3_InterierSvetla.csv`. Stav k 2026-12-13.

Skript je samostatný: tvarové funkce karoserie (převod bokorysu, půdorys předku a zádi, plocha
pátých dveří, střecha, kapota, otvory světel) jsou zkopírované z `KaroserieSkla_L3.py`, aby světla,
palubní deska, pedály, sedadla a obložení kufru seděly v karoserii L3. Když KaroserieSkla změní
obrys, je potřeba ty funkce srovnat.

**Hlavní zdroj:** příručka Dacia Sandero/Logan/Logan MCV NU 993-8 (FR,
https://www.user-manual.dacia.com/sites/dacia/files/Sandero_2_-_993-8_FRA.pdf). Toto vydání je
pro fázi 2 (2016+). Kde se fáze 1 (modelované auto, 2014) může lišit, je to níže napsané.

**Úrovně:** L3 má jen `OBD_zasuvka` (poloha podle klavkarr, tvar podle normy J1962, detail pro
připojení). L2 mají `LPG_prepinac`, `Dvirka_pojistkove_skrine` (poloha podle legendy příručky)
a `Pedal_plynu` (díl podle katalogu OE 180022703R, poloha podle rozhraní), dále `Svetlomet_L/P`
a `Svetlo_zadni_L/P` (obrys = otvor v karoserii odečtený z bokorysu). Všechno ostatní je L1:
detail pro opravu je namodelovaný (šrouby, objímky, konektory, jazýčky), ale rozměr ani poloha
nemají zdroj. Úroveň L3 jsem proto nedal.

## Počty

| Systém | před (L2) | po (L3) | úrovně po |
| --- | --- | --- | --- |
| Interier | 28 (L2: 2) | 39 | L1 35, L2 3, L3 1 |
| Osvetleni | 12 (L2: 0) | 28 | L1 24, L2 4 |

Měření: 7 rozměrů s referencí, 7 OK, průměrná odchylka 4,5 % (dvířka pojistek jsou na Y 0,53,
protože palubní deska končí u obložení dveří na Y ±0,60; reference 0,65 ± 0,15). Model je postavený podle stejných
čísel, takže „OK“ znamená shodu se zdrojem, ne nezávislé ověření.

## Kde co je (pro opravu)

- **OBD zásuvka** `OBD_zasuvka` (−1.06, −0.30, 0.61): dno odkládací schránky spolujezdce, pod
  krytkou `Kryt_OBD_zasuvky`, otvor nahoru. Napájení zásuvky jistí **pojistka 34** („Prise
  diagnostique et radio“) v kabině. Když Vgate nesvítí, kontroluj nejdřív tuhle pojistku.
- **Pojistková skříň v kabině**: za dvířky `Dvirka_pojistkove_skrine` (−1.125, 0.53, 0.78) na vnějším
  konci palubní desky vlevo u nohou řidiče. Je to poslední položka legendy (38 Trappe à fusibles); u pravostranného
  řízení jsou dvířka na opačném konci (12). Na rubu dvířek je pinzeta. Důležité pojistky podle
  příručky (s. 5.29–5.31; obsazení závisí na výbavě):
  - A – přerušení okruhu LPG (nebo LPG + benzín);
  - 19 – vstřikování a palubní deska;
  - 34 – diagnostická zásuvka a rádio;
  - 18 – brzdová světla;
  - 9 – zadní mlhovka;
  - 6/7 – obrysová světla;
  - 13 – stropní světlo;
  - 33 – zapalovač.

  Další pojistka LPG je podle příručky ve skříni B v motorovém prostoru.
- **Kontrolka motoru** `Kontrolka_motoru` v přístrojovém štítu mezi budíky. Přesná pozice ve štítu
  je odhad.
- **Přepínač LPG** `LPG_prepinac` (−1.30, 0.045, 0.47) mezi řadicí pákou a ruční brzdou, zacvaknutý
  v konzole, konektor vespod.
- **Elektronický pedál plynu** `Pedal_plynu`: zavěšený modul na přepážce (2 šrouby), snímač u osy
  a **oválný 6pinový konektor nahoře na modulu**: zásuvka ústí na Z 0.659 pod konektorem RizeniMotoru
  `Konektor_pedal_plynu` (−0.63, 0.29, 0.672). Šlapka je u (−0.95, 0.30, 0.40) podle rozhraní.
- **Žárovky** (příručka, s. 5.15–5.25):

| Světlo | Žárovka | Přístup |
| --- | --- | --- |
| Potkávací + dálkové | H4 anti-UV | pryžové víčko, konektor, pružina |
| Obrysové vpředu | W5W (fáze 1) | fáze 2 má W21/5W LL |
| Směrovka vpředu | PY21W | objímka 1/4 otáčky |
| Mlhovka vpředu | H16LL | zdroj je vydání 2016+, u fáze 1 neověřeno |
| Boční opakovač | W5W | vycvaknout plochým šroubovákem zezadu dopředu |
| Zadní svítilna kombi | P21/5W, PY21W, P21W couvací, P21W mlhovka | zevnitř kufru: dvířka obložení (17), šroub 19, jazýček 20, svítilna ven dozadu |
| Třetí brzdové | P21W | z kufru, jazýčky 27 |
| SPZ | W5W | – |
| Stropní světlo | W5W | – |
| Světlo kufru | W5W | – |

## Díly

| Díl | Úroveň | Zdroj | Ověřeno | Odhad / neznámé |
| --- | --- | --- | --- | --- |
| OBD_zasuvka | L3 | klavkarr (dno schránky), SAE J1962, pojistka 34 z příručky | strana a výška | přesné místo ve schránce, orientace zásuvky |
| Kryt_OBD_zasuvky, Odkladaci_schranka, Vika_odkladaci_schranky | L1 | klavkarr (kryt) | – | rozměry schránky |
| LPG_prepinac | L2 | legenda příručky (25-26-27), pojistky | pořadí mezi pákami | strana konzoly, X |
| Dvirka_pojistkove_skrine | L2 | příručka s. 1.43 + 5.27–5.31 | strana řidiče, vnější konec | výška, přesné místo |
| Pedal_plynu | L2 | winparts Meat&Doria 83700 = OE 180022703R (2 otvory, oválný konektor 6 pinů), rozhraní | typ dílu, poloha šlapky | poloha a tvar modulu |
| Palubni_deska, Pristrojovy_stit, Kontrolka_motoru | L1 | legenda příručky (výdechy, štít) | – | tvar, rozložení budíků |
| Volant | L1 | nepřímo: potahy 37–38 cm | – | průměr 370 mm odhad |
| Sloupek_rizeni, Spinaci_skrinka, Paka_prepinace_svetel/_steracu | L1 | příručka (páka výšky s. 1.13, legenda 3, 6, 30) | – | sklon, konzola |
| Pedalovy_blok, Pedal_spojky, Pedal_brzdy, Spinac_brzdovych_svetel | L1 | rozhraní (posilovač Y 0.36, lanko spojky) | – | geometrie pedálů; šlapka brzdy posunuta na Y 0.43 (rameno lomené), aby nebyla 7 cm od plynu |
| Stredova_konzola, Ovladani_topeni, Radici_paka, Paka_rucni_brzdy | L1 | legenda příručky | pořadí | seřizovací matice ruční brzdy pod konzolou (odhad 10 mm) |
| Packa_otevirani_kapoty | L1 | legenda 34 | – | – |
| Sedadla (sedák, opěradlo, opěrka, kolejnice) | L1 | – | – | H-bod −1.63 (17 cm za B-sloupkem −1.46, rameno pod kotvou pásu), sedák −1.11…−1.64, Y ±0.37 mezi tunelem a obložením dveří; viz rozpor se šlapkami níže |
| Zadni_lavice_sedak, _operadlo, _oprerky | L1 | příručka s. 3.23–3.25 (sklopný sedák A, opěradlo B/C) | funkce | zda je opěradlo dělené a kde je 1/3; střední opěrka |
| Kryt_zavazadloveho_prostoru | L1 | příručka s. 3.31 (pevná deska A + roleta B s madlem 1) | konstrukce | rozměry, výška |
| Oblozeni_kufru, Oblozeni_kufru_dvirka_L/P | L1 | příručka s. 3.27 (oka), s. 5.21 (tapis 17) | – | tvar; kryt podběhu a věžičky tlumiče (−2.709, ±0.60, 0.70) na Y ±0.535, dvířka u přední hrany svítilny X −3.28 |
| Svetlomet_L/P | L2 | obrys = otvor KaroserieSkla_L3 z bokorysu (X 0.35…0.75, Z 0.685…0.92), žárovky příručka s. 5.15–5.16 | obrys, typy žárovek | hloubka pouzdra (0.19 u mřížky, 0.30 venku) |
| Svetlomet_*_vicko_H4, _konektor, _objimka_smerovky, _objimka_obrysoveho, _motorek_sklonu | L1 | příručka s. 5.15–5.16 | typy žárovek | poloha objímek |
| Opakovac_smerovky_L/P | L1 | příručka s. 5.24 | žárovka, uvolnění | poloha na blatníku X −0.30 (za podběhem, mimo spáru −0.415) |
| Mlhovka_predni_L/P | L1 | brožura (jen Laureate), příručka H16LL (2016+) | – | **zda je auto má** |
| Svetlo_zadni_L/P | L2 | obrys = otvor v bočnici KaroserieSkla_L3 z bokorysu (Z 0.811…1.158, přední hrana −3.33…−3.27), příručka s. 5.21, winparts OE 265502081R | obrys, žárovky, postup | hloubka |
| Svetlo_zadni_*_drzak_zarovek, _sroub | L1 | příručka s. 5.21 | žárovky | pořadí žárovek v držáku (shora 1.09 / 1.01 / 0.93 / 0.85) |
| Mlhovka_zadni | L1 | příručka s. 5.21: u kombi je mlhovka žárovka 25 v zadní svítilně, ne v nárazníku | – | jen levá, nebo obě strany |
| Treti_brzdove, Osvetleni_SPZ | L1 | příručka s. 5.22–5.23; poloha = výřezy KaroserieSkla_L3 (spojler (−3.24, 0, 1.445); horní stěna prohlubně SPZ Y ±0.14) | žárovky | tvar |
| Ovladac_sklonu_svetel, Stropni_svetlo, Osvetleni_kufru | L1 | příručka (33, s. 5.25) | žárovky | poloha |

Nové díly: `Kontrolka_motoru`, `Dvirka_pojistkove_skrine`, `Vika_odkladaci_schranky`,
`Kryt_OBD_zasuvky`, `Ovladani_topeni`, `Spinaci_skrinka`, `Paka_prepinace_svetel`,
`Paka_prepinace_steracu`, `Spinac_brzdovych_svetel`, `Oblozeni_kufru_dvirka_L/P`,
`Svetlomet_*_vicko_H4/_konektor/_objimka_smerovky/_objimka_obrysoveho/_motorek_sklonu`,
`Svetlo_zadni_*_drzak_zarovek/_sroub`, `Stropni_svetlo`, `Osvetleni_kufru`.

## Posunute body rozhrani

Žádný bod z `ROZHRANI.md` jsem neposunul. Body OBD (−1.06, −0.30, 0.61), přepínač LPG
(−1.30, 0.045, 0.47), šlapka plynu (−0.95, 0.30, 0.40) i kloub sloupku (−0.59, 0.32, 0.53) platí;
nová palubní deska je nijak neomezuje.

Změny dílů po přestavbě karoserie na KaroserieSkla L3 (důvod: nové obrysy a výřezy karoserie):
- `Palubni_deska`: sahá dopředu k vodnímu kanálu (X −0.325, kanál od −0.312, spodek skla −0.215),
  nad sáním topení (`Sani_vzduchu_topeni`, horní hrana 0.98), šířka Y ±0.60 mezi obložením dveří.
  Dvířka pojistek, ovladač sklonu světel a krajní výdechy se posunuly na konec desky (Y 0.51…0.59).
- `Pedalovy_blok`, `Pedal_plynu`: celé za kabinovou plochou přepážky (X ≤ −0.596); matice
  pedálového bloku na 4 svornících posilovače v otvorech karoserie (Y 0.31/0.41, Z 0.67/0.77);
  pedál spojky v ose lanka Y 0.45, brzdy v ose posilovače Y 0.36. Zásuvka plynu ústí pod konektorem
  RizeniMotoru (−0.63, 0.29, 0.672). Lanko kapoty jde do průchodky karoserie (−0.58, 0.66, 0.62).
- Sedadla: H-bod z −1.72 na −1.63 (sedák −1.11…−1.64).
- Světlomety: vyplňují otvor karoserie (spodek 0.685 + vůle 4 mm, nad baterií ≥ 0.69).
- Zadní svítilny: Z 0.815…1.154, přední hrana −3.334…−3.28, kolem rohu k pátým dveřím (Y ≥ 0.632),
  nad Z 1.065 vně sloupku D (Y ≥ 0.716). Zadní mlhovka (komora ve spodku levé svítilny) Z 0.85.
- Třetí brzdové ve výřezu spojleru (−3.24, 0, 1.445), SPZ ve dvou výřezech prohlubně Y ±0.14,
  opakovače na blatníku X −0.30.
- Kryt kufru Z 1.03 (pod patou sloupku D 1.065); obložení kufru končí před svítilnou (X −3.32)
  a zakrývá věžičky zadních tlumičů.

### Rozpor k rozhodnutí: šlapky × sedadlo

Šlapka plynu na X −0.95 (ROZHRANI.md) a H-bod sedadla řidiče −1.63 dávají vodorovně jen 0.68 m;
běžné je 0.85–0.95 m. H-bod u B-sloupku (−1.46) to ještě zhorší. Obvyklé auto má šlapky zhruba pod
patou sloupku A (přední hrana dveří −0.415); tady je přepážka na −0.58 a šlapka 37 cm za ní. Buď je
přepážka/šlapka v ROZHRANI.md moc vzadu, nebo bokorys posunul kabinu dopředu. Sedadla jsem nechal
jako kompromis; srovnat to má kdo vlastní ROZHRANI.md (fotka nebo rozměr „pedál–opěradlo“).

## Kolize v sestavě (dacia-logan.blend, celé L3 + tento balík)

8 kolizí, všechny záměrné spoje (bod rozhraní nebo svazek končící v dílu):
- `Sloupek_rizeni` × `Kardan_rizeni_horni` – kloub (−0.59, 0.32, 0.53);
- `Paka_rucni_brzdy` × `Vyrovnavac_rucni_brzdy`, `Seriz_matice_rucni_brzdy`, `Lanko_rucni_brzdy_L/P` –
  lanka zavěšená na páce;
- `OBD_zasuvka` × `Svazek_OBD` – svazek končí v zásuvce;
- `LPG_prepinac`, `Stredova_konzola` × `LPG_svazek_prepinac` – svazek vede konzolou k přepínači.

Světlomety, zadní svítilny, SPZ, třetí brzdové, pedály, palubní deska, sedadla a obložení kufru
jsou bez kolize s karoserií i s ostatními balíky.

## Otevřené otázky (rozhodne fotka skutečného auta)

1. Má auto přední mlhovky? (Laureate ano, Ambiance ne.) Jaká je výbava?
2. Přesné místo OBD zásuvky ve schránce a jak se sundává krytka.
3. Pojistková skříň: dvířka na vnějším konci palubky vlevo, ale v jaké výšce? Fotka i štítku
   s obsazením pojistek.
4. Je opěradlo zadní lavice dělené 1/3–2/3? Na které straně je 1/3?
5. Zadní svítilny: svítí mlhovka jen vlevo a couvací jen vpravo, nebo obojí na obou stranách?
6. Kam přesně se přepínač LPG zacvakává (strana konzoly)? Fotka konektoru pod ním.
7. Fáze 1 světlometu: obrysové W5W (bez denního svícení v pouzdru)? Fotka zezadu na levý světlomet
   s baterií, kvůli přístupu k H4.
8. Vzdálenost šlapky plynu od opěradla řidiče (viz rozpor výše).
