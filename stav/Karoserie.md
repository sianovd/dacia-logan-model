# Karoserie, skla, osvětlení, interiér – stav po dílech

Auto je **Logan MCV II (kombi K52, 5 dveří, páté dveře vyklopné)**, ne sedan. Skript
`scripts/Karoserie_L2.py` → `parts/Karoserie_L2.blend`, náhledy `renders/Karoserie_L2*.png`
(3/4 zepředu, bok, předek, zadek, zadek 3/4 zleva-zezadu `_zadek_34`, zadek přímo `_zadek_primo`,
shora, zespodu, průhled bez karoserie a skel, místo řidiče, kufr s jamkou rezervy `_kufr`,
detail `LPG_prepinac`, detail `OBD_zasuvka` ve schránce). Hledané díly (OBD zásuvka, přepínač LPG)
jsou v náhledech růžové. Předchozí úroveň `scripts/Karoserie_L1.py` (náhledy `renders/Karoserie_L1*.png`)
zůstává pro srovnání. Měření: `mereni/Karoserie_L1/` (před) a `mereni/Karoserie_L2/` (po).
Stav k 2026-12-13.

**Podle čeho:** příručka Dacia pro Sandero / Logan / Logan MCV (NU 993-8, francouzsky), strana
„DIMENSIONS (3/3)“ s. 6.8 pro Logan MCV a legenda „Poste de conduite direction à gauche“; dále
auto-data.net Logan II MCV (šířka, převisy, kufr), klavkarr.com (OBD zásuvka), prodejce stěračů
(přední lišty) a halfords.ie (zadní lišta Bosch H840 290 mm pro Logan MCV II). Výkres karoserie
s kótami jsem nenašel: tvar boku a zádi – okenní linie, spáry dveří, zadní boční okno, sloupky C
a D, páté dveře, svislé svítilny – je odhad siluety Logan MCV II podle fotografií napasovaný na
ty rozměry, a proto ty díly zůstávají na L1 a říkají to v `source`.

**Pozor při čtení „OK“:** model je postavený podle stejných čísel, kterými se měří, takže „OK“
znamená, že sedí na zdroj, ne že je ověřený nezávisle. Měří se obalová krabice dílu, tvar se
kontroluje náhledy. Nic není změřené na skutečném autě.

## Kde je OBD zásuvka a přepínač LPG

- **OBD zásuvka (pro adaptér Vgate):** na **dně odkládací schránky před spolujezdcem**, za
  krytem (klavkarr.com, Logan 2 2012–2016: „The OBD II port is visible at the bottom of the glove
  box“). V modelu `OBD_zasuvka` (−1.06, −0.30, 0.61), otvor míří nahoru do schránky. Poloha
  uvnitř schránky je odhad. Dřívější odhad v `ROZHRANI.md` (vlevo pod palubní deskou) byl na
  opačné straně – v L1 jsem ho ještě držel, v L2 je zásuvka podle zdroje.
- **Přepínač benzín/LPG:** na **středové konzole mezi řadicí pákou a pákou ruční brzdy**
  (příručka Dacia: 25 Frein à main, 26 Commande GPL, 27 Levier de vitesses). Má ukazatel
  hladiny LPG (4 zelené + 1 červená kontrolka), žlutou kontrolku benzínu a zelenou LPG. V modelu
  `LPG_prepinac` (−1.30, 0.045, 0.47); na kterou stranu konzoly přesně, je odhad – ověřit na autě.
- Pojistka okruhu LPG je podle příručky v pojistkové skříni v motorovém prostoru (skupina Pohon).

## Kudy se do auta dostává voda (pro závady za mokra)

Popsáno v `poruchy` dílů; tady přehled:

1. **Vodní kanál pod čelním sklem** (`Torpedo_vodni_kanal`, `Mrizka_torpeda`): ucpané odtoky
   listím → kanál se naplní, voda přeteče sáním topení do kabiny nebo na svazky a konektory
   u přepážky. Hlavní podezřelý.
2. **Lepení čelního skla** (`Sklo_celni`): voda stéká za palubní desku na pojistky a konektory.
3. **Těsnění dveří a fólie pod čalouněním** (`Dvere_*`): mokrý koberec, pod ním svazky.
4. **Průchodky v přepážce** (`Stena_motoroveho_prostoru`): hlavní svazek, lanko spojky.
5. **Páté dveře, zadní svítilny a zadní boční okna** (`Vyklopne_dvere`, `Svetlo_zadni_*`,
   `Sklo_bocni_zadni_*`, `Sloupek_D_*`): voda v kufru a v jamce rezervy, kde je nádrž LPG
   s multiventilem a čidlem hladiny. Po dešti zvednout podlahu kufru a zkontrolovat jamku.
   Svazek do pátých dveří vede gumovou průchodkou u pantu a otevíráním se láme (zadní stěrač,
   vyhřívání skla, třetí brzdové, osvětlení SPZ).
6. **Kapota** (`Kapota`): netěsné těsnění u kanálu = voda na věžích a konektorech vzadu
   v motorovém prostoru; konektor elektronického plynového pedálu (`Pedal_plynu`) je za přepážkou.

## Souhrn měření (L1 → L2)

| Systém | dílů L1 → L2 | dílů s referencí | rozměrů OK L1 → L2 | průměr \|rozdíl\| % L1 → L2 |
| --- | --- | --- | --- | --- |
| Karoserie | 49 → 56 | 11 (+ celá kolekce) | 12/15 → 15/15 | 0.2 → 0.1 |
| Skla | 11 → 15 | 3 | 3/3 → 3/3 | 0.0 → 0.0 |
| Osvětlení | 12 → 12 | 0 | – | – |
| Interiér | 26 → 28 | 2 | 1/3 → 3/3 | OBD o 0.92 m na špatné straně → 0 |

Rozdíl = model − reference v mm. Na úrovni 2 je 14 dílů. L1 drží starší odhady (zrcátka, OBD,
přepínač LPG), L2 je opravuje. Díly jen v L2: `Lem_blatniku_L/P`, `Mrizka_torpeda`,
`Rameno_sterace_ridic/_spolujezdec/_zadni`, `Motorek_sterace_zadniho`, `Zadni_lavice_oprerky`,
`Madlo_vyklopnych_dveri`, `Plynova_vzpera_L/P`, `Panty_vyklopnych_dveri`, `Oblozeni_kufru`.

## Karoserie (56 objektů)

| díl | úroveň | podle čeho | rozdíl L2 (mm) | co chybí |
| --- | --- | --- | --- | --- |
| celá kolekce `@Karoserie` | – | příručka s. 6.8 (Logan MCV) | dx −6, xmax −4, xmin +2, dy (přes zrcátka 1994) 0, zmax (přes střešní nosiče 1550) −1 | – |
| Naraznik_predni | L2 | příručka (přední převis 818) | xmax −4 | výška 0.19…0.64 odhad; výztuha, otvory mlhovek |
| Naraznik_zadni | L2 | příručka (2634 + 1042 = −3.676) | xmin +2 | výška 0.24…0.64 (= zatěžová hrana) odhad |
| Zrcatko_L/P | L2 | příručka (šířka se zrcátky 1994) | 0 | poloha X a výška odhad; sklíčko, motorek |
| Dvere_predni_L/P | L2 (jen šířka) | auto-data MCV (šířka 1733) | 0 | spáry, okenní linie a rám okna odhad; panty, zámek, stahovačka, těsnění |
| Strecha | L2 (jen výška) | příručka (výška bez nosičů 1519) | 0 | téměř rovná až k pantům pátých dveří X −3.46; průběh odhad |
| Stresni_nosic_L/P | L2 (jen výška) | příručka (výška s nosiči 1550) | −1 | **Modelované auto je má**; poloha Y ±0.50 a patky odhad |
| Vyklopne_dvere | L1 | odhad podle fotografií | – | sklon, prolisy; zámek a svazek jako samostatné díly |
| Madlo_vyklopnych_dveri, Panty_vyklopnych_dveri, Plynova_vzpera_L/P | L1 | odhad | – | způsob odemykání pátých dveří neověřen |
| Dvere_zadni_L/P | L1 | odhad (MCV: okno se svislou zadní hranou až ke střeše) | – | totéž co přední |
| Sloupek_A/B/C/D_L/P, Ram_strechy_L/P | L1 | odhad | – | plechy na ploše skleníku, ne skutečné profily |
| Blatnik_predni_L/P, Lem_blatniku_L/P | L1 | odhad | – | lem podběhu, prolisy |
| Bocnice_zadni_L/P | L1 | odhad | – | lem podběhu; dvířka nádrže jen vpravo |
| Kapota, Zamek_kapoty | L1 | odhad (páčka odjištění podle legendy příručky) | – | prolisy, lanko, pojistný háček |
| Zadni_celo | L1 | odhad | – | zámek pátých dveří |
| Predni_celo, Mrizka_chladice | L1 | odhad | – | tvar mřížky; sloupky čela posunuty vedle chladiče (Y ±0.31) |
| Podlaha_predni, Podlaha_zadni, Podlaha_kufru, Tunel | L1 | odhad (rozhraní) | – | prolisy, zátky; viz „Rozhraní“ |
| Jamka_rezervy | L1 | střed z `ROZHRANI.md` (−3.20, 0), průměr z pneu 185/65 R15 | cx 0 | skutečný tvar jamky |
| Stena_motoroveho_prostoru | L1 | přední plocha X −0.58 (`ROZHRANI.md`) | – | průchodky svazků, hadic topení, lanka spojky |
| Torpedo_vodni_kanal, Mrizka_torpeda | L1 | odhad | – | sání topení s pylovým filtrem, skutečné odtoky |
| Podelnik_predni_L/P, Vnitrni_blatnik_L/P, Vez_tlumice_predni_L/P | L1 | věž podle horní opěry z Podvozek_L2, jinak odhad | – | skutečné průřezy, pomocný rám |
| Prah_L/P, Podbeh_zadni_vnitrni_L/P | L1 | odhad | – | zvedákové body, uzavřený profil |
| Dvirka_nadrze | L1 | poloha podle plnicího hrdla z Pohon_L2 | – | plnicí ventil LPG pod dvířky (Pohon) |

## Skla (15 objektů)

| díl | úroveň | podle čeho | rozdíl před → po (mm) | co chybí |
| --- | --- | --- | --- | --- |
| Stirka_ridic | L2 | prodejce stěračů: 560 mm (22") | 0 → 0 | – |
| Stirka_spolujezdec | L2 | prodejce stěračů: 510 mm (20") | 0 → 0 | – |
| Stirka_zadni | L2 | halfords.ie Bosch H840: 290 mm, Logan MCV II | 0 | jiné obchody uvádějí 11" (280 mm) |
| Sklo_celni | L1 | odhad | – | rozměr skla z katalogu nenalezen |
| Sklo_zadni | L1 | odhad (v pátých dveřích, s vyhříváním) | – | rozměr skla nenalezen |
| Sklo_dveri_predni/zadni_L/P, Sklo_bocni_zadni_L/P | L1 | odhad podle fotografií | – | – |
| Rameno_sterace_ridic/_spolujezdec/_zadni, Motorek_sterace_zadniho | L1 | odhad | – | táhla a motorek předních stěračů (pod mřížkou kanálu) |

## Osvětlení (12 objektů)

Všechny díly L1, odhad: `Svetlomet_L/P`, `Opakovac_smerovky_L/P`, `Mlhovka_predni_L/P` (jen u
některých výbav – ověřit, zda je modelované auto má), `Svetlo_zadni_L/P` (svislé svítilny kombi
v rozích pod sloupky D, Z 0.66…1.13), `Osvetleni_SPZ` (v prohlubni SPZ pátých dveří),
`Mlhovka_zadni`, `Treti_brzdove` (ve spojleru nad zadním sklem), `Ovladac_sklonu_svetel`
(existenci ovladače potvrzuje legenda příručky, poloha odhad). Rozměry světlometů a svítilen
jsem ve zdroji nenašel.

## Interiér (28 objektů)

| díl | úroveň | podle čeho | rozdíl před → po (mm) | co chybí |
| --- | --- | --- | --- | --- |
| OBD_zasuvka | L2 | klavkarr.com | cy +920 → 0, cz −60 → +1 | přesná poloha ve schránce |
| LPG_prepinac | L2 | legenda příručky Dacia | cy +200 → +45 | strana konzoly, přesná poloha X |
| Pedal_plynu | L1 | poloha podle `ROZHRANI.md` | – | elektronický pedál = modul se snímačem na přepážce + šlapka |
| Pedal_spojky, Pedal_brzdy, Pedalovy_blok | L1 | odhad, brzda v ose posilovače (Podvozek) | – | spínač brzdových světel |
| Volant, Sloupek_rizeni | L1 | sloupek končí v horním kloubu mezihřídele z Podvozek_L2 | – | průměr volantu bez zdroje (370 mm odhad) |
| Palubni_deska, Pristrojovy_stit, Odkladaci_schranka, Stredova_konzola | L1 | odhad | – | pojistková skříň v kabině (Pohon), topení, rádio |
| Radici_paka, Paka_rucni_brzdy, Packa_otevirani_kapoty | L1 | pořadí podle legendy příručky, poloha odhad | – | – |
| Sedadla (sedák, opěradlo, opěrka, kolejnice), Zadni_lavice_* | L1 | odhad | – | H-bod a rozměry sedadel bez zdroje; dělení sklopného opěradla (1/3–2/3) podle výbavy |
| Kryt_zavazadloveho_prostoru, Oblozeni_kufru | L1 | odhad | – | roleta kufru: modelované auto ji má; kombi nemá odkládací polici sedanu |

## Rozhraní, která jsem nastavil nebo změnil (pro Pohon a Podvozek)

- **Přepážka:** přední plocha svislé části X −0.58 (Z 0.52…0.92), pod ní šikmá část k podlaze
  X −0.80. Otvor sloupku řízení (−0.59, 0.32, 0.53).
- **Sloupek řízení** končí v horním kloubu mezihřídele z Podvozek_L2 (`Kardan_rizeni_horni`,
  −0.58, 0.32, 0.53).
- **Podlaha:** spodek přední podlahy Z 0.22 (X −0.80…−1.80), tunel uvnitř Y ±0.15 do Z 0.40,
  schod X −1.80, za ním zvýšená podlaha se spodkem Z 0.445; mezi zadními koly zúžená na Y ±0.625,
  nad zadními pružinami kopule (střed X −2.585, Y ±0.50, do Z 0.60), otvory pro horní uchycení
  zadních tlumičů. Místo pro palivovou nádrž pod zvýšenou podlahou X −1.80…−2.45.
- **Věže předních tlumičů** na horních opěrách z Podvozek_L2 (střed Y ±0.561, horní deska
  Z 0.877…0.885).
- **Jamka rezervy** uprostřed podlahy kufru kolem nádrže LPG (střed −3.20, 0, 0.36 podle
  `ROZHRANI.md`): vnitřní průměr 0.71 m, dno Z 0.215…0.23, okraj Z 0.515, podlaha kufru Z 0.50
  od zadní lavice (X −2.70) po zadní čelo (X ≈ −3.62).
- **Záď kombi:** zadní konec X −3.676 (nárazník), zatěžová hrana Z 0.64, páté dveře zavěšené
  u zadní hrany střechy X −3.46 / Z 1.465; střešní nosiče nahoře Z 1.550.
- **Přední čelo** X 0.635…0.695, sloupky vedle chladiče Y ±0.31, spodní příčka pod chladičem.
- **Spodek kapoty** nad motorem: u X 0.42 asi Z 0.87 (filtr vzduchu z Pohon_L1 má vršek 0.855).

## Konflikty, které jsem nespravoval (patří jiné skupině)

Kontrola průniků L2 proti `Pohon_L2` a `Podvozek_L2` (2026-12-13): **žádná karoserie nezasahuje
do kol, zadní nápravy, tlumičů, nádrže LPG ani koncového tlumiče**. Zůstává:

1. **Pohon / Podvozek – věci pod podlahou kabiny:** mezi X −0.80 a −1.80 je spodek podlahy
   Z 0.22. Palivová nádrž, palivové a LPG vedení, lanka ruční brzdy a střední trubka výfuku
   procházejí podlahou, tunelem nebo kolejnicemi sedadel. Mají vést pod Z 0.22 nebo v tunelu.
2. **Pohon – LPG vedení z multiventilu** (`LPG_vedeni`, `LPG_plnici_vedeni`,
   `LPG_svazek_multiventil`, `LPG_odvetrani_krytu`) procházejí stěnou a dnem jamky a podlahou
   kufru bez průchodek; plnicí trubka benzínu a plnicí vedení LPG procházejí pravým vnitřním
   zadním podběhem. U auta vedou průchodkami – na L3.
3. **Pohon – absorbér par** je vně pravého vnitřního blatníku; **LPG svazek k přepínači**
   prochází pravou věží tlumiče a přepážkou.
4. **Podvozek – brzdové potrubí** prochází předním podélníkem.
5. **`reference/celek.csv` `@Dacia_Logan dy 1733`** platí bez zrcátek; zrcátka jsou v kolekci
   Karoserie, takže celé auto změří 1994 (příručka).

L1 (hrubé bloky) má navíc průniky podlahy se zadními pružinami a tlumiči (bez kopulí a otvorů,
ty má až L2); kol se nedotýká.

## Bez reference

Všechny díly kromě `Naraznik_predni`, `Naraznik_zadni`, `Zrcatko_L/P`, `Dvere_predni_L/P`,
`Strecha`, `Stresni_nosic_L/P`, `Stirka_ridic`, `Stirka_spolujezdec`, `Stirka_zadni`,
`OBD_zasuvka`, `LPG_prepinac`, `Jamka_rezervy` (jen poloha podle rozhraní) a celé kolekce.

Hledal jsem a nenašel: kótovaný výkres boku Logan MCV II (blueprinty jsou jen jako obrázky ke
stažení, a ty nestahuji), rozměry čelního skla z katalogu skel, rozměry světlometů a svítilen,
rozměry interiéru (H-bod, prostor na nohy), kontrolní rozměry karoserie z dílenské příručky,
výšku zatěžové hrany a rozměry otvoru pátých dveří MCV II (údaje 564 / 450 mm na autotijd.be jsou
pro první generaci MCV, nepoužity), délku a polohu střešních nosičů.
Rozměrová stránka brožury Dacia (2018) je v PDF obrázek bez textu.

## Rozpory ve zdrojích

| údaj | příručka Dacia (Logan MCV) | jiné | co platí v modelu |
| --- | --- | --- | --- |
| délka | 4494 | Top Gear, auto-data 4492 | příručka |
| přední / zadní převis | 818 / 1042 | auto-data 813 / 1046 | příručka |
| rozchod přední / zadní | 1497 / 1486 | auto-data, largus.fr a common.py 1493 / 1476 | patří Podvozku; doporučuji příručku |
| výška | 1519 bez nosičů, 1550 s nosiči | auto-data 1550 | střecha 1519, nosiče 1550 |
| světlá výška | – | auto-data MCV 142, sedan 155 | měří se k nejnižšímu bodu (výfuk), ne ke karoserii |
| zadní stěrač | – | halfords.ie 290 mm, jiné obchody 280 mm (11") | 290 |

## Zdroje

| Zdroj | Co z něj | Ověřeno |
| --- | --- | --- |
| [Příručka Dacia Sandero/Logan/Logan MCV NU 993-8 (FR)](https://www.user-manual.dacia.com/sites/dacia/files/Sandero_2_-_993-8_FRA.pdf) | DIMENSIONS (3/3) s. 6.8, Logan MCV: 0,818 / 2,634 / 1,042 / 4,494 / 1,994 / 1,519 bez nosičů / 1,550 s nosiči / 1,497 / 1,486; legenda místa řidiče (LPG, ruční brzda, řadicí páka, odjištění kapoty, sklon světel, pojistky), přepínač LPG a jeho kontrolky, pojistka LPG | 2026-12-13 |
| [auto-data.net Logan II MCV 1.2 75hp](https://www.auto-data.net/en/dacia-logan-ii-mcv-1.2-75hp-18335) | délka 4492, šířka 1733, se zrcátky 1994, výška 1550, převisy 813 / 1046, světlá výška 142, kufr 573 / 1518 l | 2026-12-13 |
| Top Gear, Logan MCV 1.2 16V (specifikace) | délka 4492, výška 1519 / 1550 s nosiči, kufr 573 l | předáno zadáním 2026-12-13 |
| [klavkarr.com – OBD Logan 2 (2012–2016)](https://www.klavkarr.com/location-plug-connector-obd/Dacia-logan-2-1) | OBD zásuvka na dně odkládací schránky, strana spolujezdce, za krytem | 2026-12-13 |
| [wiperblades.co.uk – Logan 2012–2015](https://www.wiperblades.co.uk/collections/dacia-logan-2012-to-2015-windscreen-wiper-blades) | přední stěrače 560 mm řidič, 510 mm spolujezdec | 2026-12-13 |
| [halfords.ie – Bosch H840](https://www.halfords.ie/motoring/wiper-blades/bosch-h840-wiper-blade---single-238183.html) | zadní stěrač 290 mm, kompatibilita „Logan MCV II [K8] (03.13-02.15)“ a „(03.15->)“ = MCV II má zadní stěrač | 2026-12-13 |

## Co dodělat na L3

1. Fotky skutečného auta: přesná poloha přepínače LPG na konzole a OBD zásuvky ve schránce,
   zda má přední mlhovky, a jak vypadá vodní kanál pod mřížkou (odtoky).
2. Vodní kanál pod čelním sklem v detailu: sání topení, pylový filtr, odtoky – hlavní cesta vody.
3. Dveře: panty, zámky, stahovačky, těsnění a fólie jako samostatné díly; průchodka svazku
   mezi sloupkem A a dveřmi.
4. Kótovaný výkres boku (blueprint) – pak tvar boku, oken a sloupků na L2.
5. Průchodky v přepážce (svazek, hadice topení, lanko spojky, palivo/LPG).
6. Páté dveře: zámek, svazek v průchodce u pantu (stěrač, vyhřívání, SPZ, třetí brzdové), těsnění
   a odtoky jako samostatné díly; fotka zádi skutečného auta (tvar svítilen, poloha stěrače).
7. Interiér podle měření v autě (H-bod, pedály, volant).
8. Ověřit na autě: má střešní nosiče? roletu kufru? jak se otevírají páté dveře?
