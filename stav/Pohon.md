# Pohon (motor, chlazení, palivo a sání, LPG, zapalování, řízení motoru, elektrika, spojka a převodovka, výfuk) – úroveň L2

Skript `scripts/Pohon_L2.py` → `parts/Pohon_L2.blend` (219 objektů, z toho 40 na L2).
Předchozí úroveň `scripts/Pohon_L1.py` → `parts/Pohon_L1.blend` (88 objektů, všechny L1) zůstává pro srovnání.
Reference: `reference/Pohon.csv`; měření před `mereni/Pohon_L1/`, po `mereni/Pohon_L2/`. Stav k 2026-12-13.

Náhledy (`renders/`):

| Soubor | Co ukazuje |
| --- | --- |
| `Pohon_L2.png` | celá skupina od motoru po nádrž LPG |
| `Pohon_L2_motorovy_prostor.png` | motorový prostor zepředu zprava |
| `Pohon_L2_zleva.png` | motorový prostor zepředu zleva (baterie, pojistky, ECU) |
| `Pohon_L2_zezadu.png` | motor od přepážky (výfukové svody, katalyzátor) |
| `Pohon_L2_bez_filtru.png` | motor shora bez skříně vzduchového filtru: cívka, VN kabely, svíčky, konektory |
| `Pohon_L2_LPG.png`, `Pohon_L2_LPG_motorovy_prostor.png` | celý systém LPG a jeho část pod kapotou |

**Co znamená L2 v této skupině.** Díl je na L2, když jeho velikost nebo místo určuje zdroj: číslo z katalogu
(chladič, baterie, vrtání, škrticí klapka, objem nádrží) nebo postup z dílenské příručky, ze kterého plyne,
kde díl je (např. „snímač klepání: odpojit nasávání od předního panelu, vytáhnout měrku“). U L2 dílů podle
postupu je přesná poloha v rámci určené strany odhad (v Blenderu `source`/`note` končí „presna poloha odhad“).
Nic není změřené na skutečném autě.

Barvy: každý systém svou barvou (`common.SYSTEMS`); navíc **purpurové** = konektory (všechny), **zelené** =
kostřicí pásky a body, **černé** = hadice, pryž a svazky, **tmavě šedé** = VN kabely, **měděné** = vedení LPG.

## Uspořádání motoru (a podle čeho)

- Motor D4F 732/734 (734 = verze LPG): 1149 cm³, vrtání 69, zdvih 76,8 mm ([auto-data](https://www.auto-data.net/en/dacia-logan-ii-1.2-75hp-23608)),
  **jeden vačkový hřídel (SOHC), 16 ventilů, vahadla bez hydraulických zdvihátek** – vůle se seřizuje ručně;
  litinový blok, hliníková hlava, kolizní motor (prasklý řemen ohne ventily) ([motorreviewer](https://www.motorreviewer.com/engine.php?engine_id=47)).
- Napříč, osa kliky X = 0,22, Z = 0,40 (rozhraní, nezměněno); rozvodový řemen vpravo (−Y), setrvačník,
  spojka a převodovka JH3 vlevo (+Y). **Válec 1 je u setrvačníku** ([oscaro, D4F Twingo](https://tutoriels.oscaro.com/Guide/Changing+the+ignition+coil+and+harness+on+Renault+Twingo+1/4425?lang=fr)).
- **Sání vpředu (k chladiči), výfuk vzadu (k přepážce)** – odvozeno z postupů renaultbook: snímač klepání se
  odkryje odpojením nasávání od předního panelu a vytažením měrky, měrka a VN kabely jsou přichycené
  k sacímu potrubí; při sundání výfukových svodů se odpojuje podtlak posilovače brzd (ten je u přepážky)
  a katalyzátor se odšroubuje zespodu.
- **Skříň vzduchového filtru sedí na víku hlavy** a sundává se skoro na všechno (cívka, svíčky, snímač PMH,
  startér, klapka, snímač teploty kapaliny). **Vzduch se nasává zpředu z předního panelu za maskou**
  ([renaultbook](https://www.renaultbook.ru/en/Logan/2/power/exhaust/blok-vozdushnogo-filtra-dvigatel-d4f-1-2-l)) – při jízdě sněhem tam jde sníh.
- Baterie a motorová skříň pojistek a relé jsou **vlevo vpředu vedle sebe** ([fuseandrelay](https://fuseandrelay.com/?p=2606)).

## Snímače a akční členy tohoto motoru

Podle seznamu součástí řídicího systému D4F ([renaultbook](https://www.renaultbook.ru/en/Logan/2/power/fuel/komponenty-sistemy-upravleniya-dvigatelem-d4f-1-2-l)):
snímač tlaku v sání (MAP), škrticí klapka, řídicí jednotka, nádobka s aktivním uhlím, zapalovací cívka,
horní a dolní lambda sonda, snímač teploty nasávaného vzduchu, snímač klepání, snímač teploty chladicí
kapaliny, snímač otáček (klikového hřídele), spínač tlaku oleje.

- **Snímač vačkového hřídele D4F nemá** – v seznamu není a renaultbook má článek o snímači vačky jen pro
  diesel K9K. (Jeden obchod sice nabízí „snímač vačky“ pro Logan II 1.2, to je ale katalogová nepřesnost.)
- **Škrticí klapka je motorizovaná (elektronická)**: Pierburg 7.03703.00.0, otvor 40 mm, 12 V
  ([winparts](https://www.winparts.co.uk/engine-parts-accessories/valves-regulators/throttle-body/c1186/throttle-body-7-03703-00-0-pierburg/p270697.html));
  po montáži kalibrace diagnostikou ([renaultbook](https://www.renaultbook.ru/en/Logan/2/power/exhaust/drosselnaya-zaslonka)).
  Pedál plynu je elektronický se dvěma potenciometry.
- **MAP a teplota vzduchu jsou dva samostatné snímače** na sacím potrubí – mají každý svůj konektor
  ([renaultbook, sací potrubí](https://www.renaultbook.ru/en/Logan/2/power/exhaust/vpusknoy-kollektor)).
- Dvě lambda sondy (horní řídicí, dolní za katalyzátorem) – seznam renaultbook; klíč na lambdu 22 mm.
- Zapalování: **jeden blok cívek se 4 VN kabely** ke 4 svíčkám (ne cívky na svíčkách) ([renaultbook, cívka D4F](https://www.renaultbook.ru/en/Logan/2/power/electrics/snyatie-i-ustanovka-katushki-zazhiganiya-dvigatelya-d4f-1-2-l)).
- Snímač rychlosti: na převodovce v modelu jako odhad; vůz s ABS může rychlost brát z ABS – neověřeno.
- Řídicí jednotka: typ ani místo zdroje neuvádějí; renaultbook jen postup (matice 8 Nm, kalibrace).

## Souhrn měření

| Systém | dílů L1 → L2 | na L2 | s číselnou referencí | rozměry OK L1 → L2 | průměr \|odchylka\| L1 → L2 |
| --- | --- | --- | --- | --- | --- |
| Motor | 21 → 26 | 8 | 4 (válce) | 0/8 → 8/8 | 1,4 % → 0,0 % |
| Chlazení | 8 → 14 | 1 | 1 | 0/3 → 3/3 | 35,2 % → 0,0 % |
| Palivo a sání | 17 → 28 | 13 | 0 (objem nádrže) | – | – |
| LPG | 7 → 30 | 1 | 0 (objem nádrže) | – | – |
| Zapalování | 9 → 19 | 0 | 0 | – | – |
| Řízení motoru | 9 → 59 | 10 | 1 (klapka) | 0/2 (díl chyběl) → 2/2 | – → 0,0 % |
| Elektrika | 5 → 14 | 5 | 1 | 2/3 → 3/3 | 5,6 % → 0,0 % |
| Spojka a převodovka | 5 → 16 | 1 | 0 | – | – |
| Výfuk | 7 → 13 | 1 | 0 | – | – |
| **Celkem** | **88 → 219** | **40** | 7 dílů, 16 rozměrů | **2/16 → 16/16** | **9,5 % → 0,0 %** |

Objemy (skript je vypisuje při každém běhu): benzínová nádrž **50,1 l** (zdroj 50 l), nádrž LPG geometricky
41,2 l = při plnění na 80 % ~33 l (zdroj: 32 l užitných). Měří se obalová krabice, ne tvar; tvar kontrolují
náhledy. Model byl stavěn podle stejných referencí, kterými se měří.

## Motor (26 objektů)

| Díl | Úroveň | Podle čeho | Odchylka L1 → L2 | Co chybí |
| --- | --- | --- | --- | --- |
| Blok válců | L1 | motorreviewer (litina), rozměr odhad | – | skutečný obrys, žebrování |
| Válce 1–4 (`Valec_*`) | **L2** | vrtání 69 mm (auto-data) | Ø 70 → 69 mm | rozteč válců odhad (75,5 mm) |
| Hlava válců | L1 | SOHC 16V, vahadla, ruční seřízení vůle (motorreviewer) | – | vačka, vahadla, ventily uvnitř |
| Kryt vahadel (víko) | **L2** (role) | skříň filtru se z víka vypáčí (renaultbook) | – | tvar víka |
| Studny svíček 1–4 | L1 | odhad | – | – |
| Plnicí hrdlo oleje | L1 | držené šroubem, sundává se se sáním (renaultbook) | nový díl | – |
| Odvětrání klikové skříně | **L2** | hadice olejových par u cívky, odsouvá se (renaultbook) | nový díl | – |
| Olejová vana, výpustný šroub | L1 | odhad; pod vanou ochranný kryt (renaultbook) | – | – |
| Kryt rozvodů | L1 | řemen pohání jednu vačku a čerpadlo (motorreviewer) | – | řemen a kola uvnitř |
| Řemenice kliky, řemen příslušenství | L1 | odhad | – | napínák |
| Setrvačník | L1 | odhad | nový díl | – |
| Olejový filtr | L1 | odhad (vpředu) | – | strana neověřena |
| Měrka oleje | **L2** (strana) | vpředu, přichycená k sání, kryje snímač klepání (renaultbook) | trasa pod skříní filtru dopředu | – |
| Štítek motoru | **L2** | na bloku pod sacím potrubím, písmeno B = LPG (renaultbook) | nový díl | – |
| Uložení pravé, levé, zadní táhlo | L1 | typy podle renaultbook (držák na hlavě, převodovka, táhlo) | – | polohy odhad |

## Chlazení (14 objektů)

| Díl | Úroveň | Podle čeho | Odchylka L1 → L2 | Co chybí |
| --- | --- | --- | --- | --- |
| Chladič | **L2** | jádro 510 × 398 × 16 mm, hrdla 35 mm ([Nissens 637627](https://spareto.com/products/nissens-radiator-engine-cooling/637627)) | dy +30 → 0, dz −48 → 0, dx +14 → 0 mm | – |
| Komory chladiče, ventilátor, difuzor | L1 | odhad | komory a difuzor nové | – |
| Vodní komora s termostatem | L1 | termostat je ve vodní komoře (renaultbook) | – | strana a tvar odhad |
| Vodní čerpadlo | L1 | pod krytem rozvodů, pohon řemenem rozvodů | nový díl | – |
| Expanzní nádržka + víčko | L1 | odhad (vpravo vpředu) | – | strana neověřena |
| Hadice horní, dolní, expanzní, topení (2) | L1 | trasy odhad, průměr podle hrdel 35 mm | expanzní nová | – |

## Palivo a sání (28 objektů)

| Díl | Úroveň | Podle čeho | Odchylka L1 → L2 | Co chybí |
| --- | --- | --- | --- | --- |
| Skříň filtru, vložka, výstup na klapku | **L2** (skříň) | na víku hlavy, sponou na klapce, odvětrání oleje a převodovky do ní (renaultbook) | skříň zvednuta o 5 mm kvůli VN kabelům; vložka a výstup nové | rozměr skříně odhad |
| Sací šnorchl + vstup | **L2** (konec) | „breather“ do předního panelu (renaultbook) | vstup nový | přesný tvar |
| Sací potrubí + 4 ramena | **L2** (strana) | vpředu, šroubované k hlavě i víku, nese MAP, teplotu vzduchu, lištu, měrku (renaultbook) | – | tvar plastového potrubí |
| Palivová lišta, vstřikovače 1–4 | **L2** | 3,5 bar, 80–120 l/h, spony, nové kroužky ([renaultbook](https://www.renaultbook.ru/en/Logan/2/power/fuel/sistema-pitaniya-dvigatelya-d4f-1-2-l)) | – | – |
| Palivová nádrž (2 díly) | **L2** (objem) | 50 l (auto-data); demontáž přes pravé zadní kolo (renaultbook) | objem ~47 → 50,1 l; spodek zvednut na Z 0,215 (brzdové vedení Podvozku pod ní v Z 0,195), X −2,42…−1,78 | skutečný tvar |
| Modul čerpadla, poklop | **L2** (místo) | pod sedákem zadní lavice, servisní otvor (renaultbook) | – | – |
| Palivový filtr | L1 | odhad (pod podlahou) | nový | zda je vnější, nebo jen v modulu |
| Palivové vedení | L1 | jen přívod, zpátečku renaultbook neuvádí | – | trasa |
| Plnicí trubka a hrdlo | **L2** (strana) | vpravo (renaultbook) | trubka nová | – |
| Absorbér par, ventil odvětrání, hadice | **L2** (absorbér) | za pravým předním blatníkem ([renaultbook](https://www.renaultbook.ru/en/Logan/2/power/fuel/sistema-ulavlivaniya-parov-topliva)) | ventil a hadice nové | místo ventilu |
| Podtlaková hadice k posilovači | L1 | existuje, vede kolem svodů (renaultbook) | nový | – |

## LPG (30 objektů)

Tovární instalace **Landi Renzo** ([automarket.ro](https://www.automarket.ro/stiri/oficial-dacia-logan-12-16v-cu-gpl-costa-8300-de-euro-in-romania-38046.html)).
Rozmístění dílů pod kapotou zdroj pro Logan nemá; pravidla instalace (dva elektromagnetické ventily – v nádrži
a u reduktoru; filtr max. 70 cm od reduktoru a 25 cm od rampy; ECU svisle, mimo teplo a vodu) jsou z příručky
Landi Renzo OMEGAS ([lpgtech.ua](https://lpgtech.ua/assets/uploads/files/42296-Instruktsiya-po-oborudovaniyu-propan-3,4-tsilindra.pdf), čteno jen přes výsledek vyhledávání).
Reduktor ohřívá chladicí kapalina motoru.

| Díl | Úroveň | Podle čeho | Co chybí |
| --- | --- | --- | --- |
| Toroidní nádrž | **L2** (objem, místo) | 32 l ([auto-data](https://www.auto-data.net/en/dacia-logan-ii-1.2-75hp-lpg-17987)), v místě rezervy (L'argus, ROZHRANÍ) | rozměr (Ø 600 × 210 mm odhad) |
| Multiventil, plynotěsný kryt, odvětrání | L1 | příručka Landi Renzo (funkce) | poloha na nádrži |
| Plnicí hrdlo a vedení | L1 | **předpoklad: pod klapkou paliva** – neověřeno | místo hrdla |
| Vedení plynu pod podlahou | L1 | trasa odhad (vpravo) | – |
| Elektromagnetický ventil, reduktor + snímač teploty, 2 vodní hadice | L1 | příručka; reduktor vpravo vzadu v motorovém prostoru je odhad | skutečné místo a typ reduktoru |
| Filtr plynné fáze, snímač tlaku, hadice | L1 | příručka (vzdálenosti) | – |
| Rampa vstřikovačů, 4 trysky, 4 hadičky | L1 | odhad (na sacím potrubí) | – |
| LPG ECU, konektor, svazky (vstřikovače, multiventil, přepínač) | L1 | příručka (mimo teplo a vodu) | místo ECU, poloha `LPG_prepinac` |

## Zapalování (19 objektů)

| Díl | Úroveň | Podle čeho | Co chybí |
| --- | --- | --- | --- |
| Blok cívek + 4 výstupy + konektor | L1 (postup podle zdroje) | pod skříní filtru, u hadice odvětrání; konektor (1), šrouby (3) (renaultbook); na Twingu D4F 3× Torx T30 (oscaro) | **který konec hlavy** – v modelu levý (u převodovky), neověřeno |
| Svíčky 1–4 | L1 (údaje L2) | klíč 14 mm, 23 Nm, mezera NGK 0,65 ± 0,05 mm ([renaultbook](https://www.renaultbook.ru/en/Logan/2/power/electrics/snyatie-i-ustanovka-svechey-zazhiganiya-dvigatel-d4f-1-2-l)) | typ svíčky |
| Koncovky VN 1–4 | L1 | fluorová vazelína 82 00 168 855 (renaultbook) | – |
| VN kabely 1–4 + držák | L1 | pořadí na cívce: 1→v.1, 2→v.2 (červený), 3→v.4 (zelený), 4→v.3 (žlutý) (oscaro, Twingo D4F) | trasa po víku odhad |

## Řízení motoru (59 objektů)

| Díl | Úroveň | Podle čeho | Co chybí |
| --- | --- | --- | --- |
| ECU + 2 konektory | L1 | postup renaultbook (8 Nm, kalibrace) | **místo** (model: vlevo u baterie, odhad), počet konektorů |
| Škrticí klapka, otvor, motorek, konektor | **L2** | Pierburg 40 mm elektrická; na sacím potrubí, 9 Nm (renaultbook) | konec sání (model: levý) |
| Snímač PMH + konektor + kabel + větev | L1 | postup renaultbook (přístup shora po sundání filtru, svazek z držáku) | **místo rozporné**: model na zvonu spojky nahoře vpředu (čte setrvačník); GoodMecano ho u D4F klade k řemenu rozvodů |
| MAP + konektor | **L2** | na sacím potrubí (renaultbook) | – |
| Teplota vzduchu + konektor | **L2** | samostatný, na sacím potrubí (renaultbook) | – |
| Teplota kapaliny + konektor | L1 | zašroubovaný v bloku, přístup po sundání filtru (renaultbook) | přesné místo |
| Snímač klepání + konektor | **L2** | vpředu za měrkou a nasáváním, hlavice 24 mm, 20 Nm (renaultbook) | mezi kterými válci |
| Spínač tlaku oleje + konektor | L1 | v seznamu renaultbook | místo |
| Lambda horní + konektor + kabel | L1 | kabel po hlavě, konektor u hlavy (renaultbook) | přesné místo závitu |
| Lambda dolní + konektor + kabel | L1 | v seznamu renaultbook | místo za katalyzátorem |
| Snímač rychlosti + konektor | L1 | odhad | zda vůbec existuje (ABS) |
| Konektory vstřikovačů 1–4, ventilu absorbéru | L1 | renaultbook (sací potrubí) | – |
| Relé Er5 (hlavní, 35 A), Er3 (čerpadlo, 20 A), pojistky Ef11 25 A, Ef13 15 A | **L2** | motorová skříň pojistek vlevo vedle baterie ([fuseandrelay](https://fuseandrelay.com/?p=2606)) | pozice v rámci skříně |
| Svazek motoru (kmen, zadní větev, 14 větví), průchodka, svazky do kabiny, k pedálu, OBD, čerpadlu + konektory pedálu a čerpadla | L1 | trasy odhad; koncové body podle ROZHRANÍ (`Pedal_plynu`, `OBD_zasuvka`) | skutečné trasy |

## Elektrika (14 objektů)

| Díl | Úroveň | Podle čeho | Odchylka L1 → L2 | Co chybí |
| --- | --- | --- | --- | --- |
| Baterie | **L2** | L1 50 Ah / 420 A, 207 × 175 × 190 (Dacia OE seznam, [PDF](https://cdn.group.renault.com/dac/ro/promotii-service/BateriiOEDacia.pdf.asset.pdf/a3a1f8731c.pdf) jen přes vyhledávač); vlevo u pojistek (fuseandrelay) | dx 242 → 207 mm | Baterie v autě může být i 60 Ah 242 mm – rozhodne štítek |
| Svorky, kabel mínus → karoserie (bod ML) | **L2** (kabel) | seznam kostřicích bodů ([renaultbook](https://www.renaultbook.ru/en/Logan/2/electrics/device/perechen-soedineniy-s-massoy)) | nové | – |
| Kostřicí pásek motoru + bod MHD | **L2** | „kostra motoru na levém předním podélníku“ (renaultbook) | bod nový | místo pásku na motoru |
| Kostřicí pásek převodovky | L1 | odhad | nový | zda existuje zvlášť |
| Kabel startéru, kabel alternátoru | L1 | matice 8 Nm (renaultbook) | nové | – |
| Pojistková skříň motor | **L2** | vlevo vedle baterie (fuseandrelay) | – | – |
| Pojistky v kabině | L1 | odhad | nová | – |
| Alternátor | L1 | odhad (vpředu vpravo dole) | – | strana neověřena |
| Startér + elektromagnet | L1 (strana podle zdroje) | přístup shora po sundání filtru, 44 Nm; svorka se odpojuje i při sundání sání (renaultbook) → vpředu | solenoid nový | – |

## Spojka a převodovka (16 objektů)

Zvon spojky, lamela (Ø 180 odhad), přítlačný talíř, převodovka JH3, diferenciál (X 0,04, Z 0,30 podle
ROZHRANÍ), vidlička, lanko spojky (do bodu na přepážce z ROZHRANÍ), 2 lanka řazení, poloosy s vnitřními
a vnějšími klouby – vše L1 odhad. **Odvětrání převodovky vede do skříně vzduchového filtru** (renaultbook) – L2.

## Výfuk (13 objektů)

Pořadí podle renaultbook ([výfuk D4F](https://www.renaultbook.ru/en/Logan/2/power/exhaust/vyhlopnoy-truboprovod)):
těsnicí kroužek → katalyzátor → expanzní komora → „tlumič“ (damper, co přesně je, nejasné) → koncový tlumič, pryžové
závěsy. **Výfukové svody jsou vzadu u přepážky a katalyzátor je přišroubovaný přímo pod nimi** (renaultbook,
svody D4F) – svody L2, ostatní L1. Přední trubka je zvednutá nad zadní příčku pomocného rámu z Podvozku
(X −0,29…−0,20 nad Z 0,22). Délka katalyzátoru: katalogy uvádějí 790 i 990 mm (spor, nepoužito).

## Bez reference (všechno ostatní je odhad)

Rozměry: blok, hlava, víko, vana, kryt rozvodů, alternátor, startér, olejový filtr, skříň filtru, sací potrubí,
cívka, ECU, LPG reduktor, filtr, rampa, LPG ECU, převodovka, lamela, katalyzátor, tlumiče.
Polohy: ECU, cívka (konec hlavy), snímač PMH, teplota kapaliny, lambda sondy, alternátor, expanzní nádržka,
celé LPG pod kapotou, plnicí hrdlo LPG, palivový filtr, trasy všech svazků, hadic a výfuku.

## Podezřelí z chcípání – kde jsou

Většina je pod **skříní vzduchového filtru**, která leží na motoru: povolit sponu u škrticí klapky, odpojit
nasávání vpředu a hadičky odvětrání oleje a převodovky, skříň vypáčit z víka a posunout doprava.

| Podezřelý | Kde je (obyčejnými slovy) | Objekt v modelu |
| --- | --- | --- |
| Cívka zapalování + konektor | na motoru pod skříní filtru, na konci hlavy (model: u převodovky, neověřeno), vedle hadice odvětrání | `Zapalovaci_civka`, `Konektor_civky` |
| VN kabely + koncovky | po víku motoru od cívky ke 4 svíčkám uprostřed víka | `Kabel_VN_1..4`, `Koncovka_VN_1..4` |
| Svíčky | uprostřed víka motoru ve studnách, válec 1 na straně převodovky; klíč 14 mm, 23 Nm | `Svicka_1..4`, `Studna_svicky_1..4` |
| Snímač PMH (otáček) + konektor | pod skříní filtru, podle modelu nahoře vpředu na zvonu spojky mezi motorem a převodovkou (místo sporné) | `Snimac_PMH`, `Konektor_snimace_PMH` |
| Škrticí klapka + konektor | levý konec sacího potrubí vpředu, kam ústí výstup ze skříně filtru | `Skrtici_klapka`, `Konektor_skrtici_klapky` |
| MAP a teplota vzduchu | nahoře na plastovém sacím potrubí vpředu | `Snimac_tlaku_sani`, `Snimac_teploty_vzduchu` |
| Teplota kapaliny | v bloku u vodní komory (model: vlevo u převodovky), pod skříní filtru | `Snimac_teploty_kapaliny` |
| Lambda horní | vzadu u přepážky, na výstupu výfukových svodů nad katalyzátorem; konektor nahoře u hlavy | `Lambda_horni`, `Konektor_lambda_horni` |
| Lambda dolní | pod autem hned za katalyzátorem za motorem | `Lambda_dolni` |
| Vstřikovače + konektory | vpředu na sacím potrubí u hlavy, pod palivovou lištou | `Vstrikovac_1..4`, `Konektor_vstrikovace_1..4` |
| Palivové čerpadlo + konektor | v nádrži pod sedákem zadní lavice (zvednout sedák, koberec, poklop) | `Palivove_cerpadlo_modul`, `Konektor_palivove_cerpadlo` |
| Relé čerpadla Er3, hlavní relé Er5, pojistky | v pojistkové skříni vlevo vpředu vedle baterie pod plastovým víkem | `Rele_cerpadla_Er3`, `Rele_hlavni_Er5`, `Pojistka_Ef11`, `Pojistka_Ef13` |
| ECU + konektory | podle modelu vlevo vpředu za baterií u blatníku (místo neověřené) | `ECU`, `Konektor_ECU_A/B` |
| Kostřicí pásky | od motoru/převodovky na levý přední podélník pod baterií; mínus baterie na karoserii | `Kostrici_pasek_motor`, `Kostrici_bod_MHD`, `Kostrici_pasek_prevodovka`, `Kabel_baterie_minus` |
| LPG reduktor + 2 vodní hadice | vpravo vzadu v motorovém prostoru u přepážky (odhad) | `LPG_reduktor`, `LPG_hadice_chlazeni_*` |
| LPG elektromagnetický ventil | před reduktorem na vedení plynu (odhad) | `LPG_elektromagneticky_ventil` |
| LPG filtr plynné fáze | vpředu vpravo mezi reduktorem a rampou vstřikovačů (odhad) | `LPG_filtr` |
| LPG ECU | na pravém vnitřním blatníku (odhad) | `LPG_ECU`, `LPG_konektor_ECU` |
| Multiventil LPG | v kufru v jamce rezervy na nádrži pod krytem | `LPG_multiventil` |
| Sání se sněhem | vstup nasávání v předním panelu za maskou nad chladičem → šnorchl → skříň filtru | `Sani_vstup_mrizka`, `Sani_snorchl`, `Vzduchovy_filtr_vlozka` |

## Co dodělat dál

1. Fotky motorového prostoru: konec hlavy s cívkou, místo ECU, snímač PMH, expanzní nádržka, celé LPG
   pod kapotou (reduktor, ventil, filtr, LPG ECU), štítek baterie a štítek motoru (732 nebo 734).
2. Ověřit místo snímače PMH (zvon spojky, nebo u řemene) – rozhoduje, kde ho hledat.
3. Rozměry reduktoru a cívky z katalogu (Beru ZS325 / OE 8200702693).
4. Výfuk: délky a průměry ze zdroje; spor 790/990 mm u katalyzátoru.

## Zdroje

| Zdroj | Co z něj | Ověřeno |
| --- | --- | --- |
| [renaultbook – Logan 2](https://www.renaultbook.ru/en/Logan/2/) (cívka, svíčky, startér, součásti řízení, palivo, ECU, PMH, teplota kapaliny, klepání, odvětrání nádrže, nádrž, skříň filtru, klapka, sání, svody, výfuk, termostat, kostřicí body, štítek) | postupy, momenty, klíče, seznam snímačů, z postupů strany dílů | 2026-12-13 |
| [auto-data – Logan II 1.2](https://www.auto-data.net/en/dacia-logan-ii-1.2-75hp-23608) | vrtání 69, zdvih 76,8, nádrž 50 l, olej 4 l | 2026-12-13 |
| [auto-data – Logan II 1.2 LPG](https://www.auto-data.net/en/dacia-logan-ii-1.2-75hp-lpg-17987) | D4F 734, LPG nádrž 32 l, chladicí kapalina 4,5 l | 2026-12-13 |
| [motorreviewer – D4F](https://www.motorreviewer.com/engine.php?engine_id=47) | SOHC 16V, litinový blok, bez hydraulických zdvihátek, kolizní | přes koordinátora |
| [Pierburg 7.03703.00.0 (winparts)](https://www.winparts.co.uk/engine-parts-accessories/valves-regulators/throttle-body/c1186/throttle-body-7-03703-00-0-pierburg/p270697.html) | elektrická klapka 40 mm, D4F 732/734 | 2026-12-13 |
| [Nissens 637627 (spareto)](https://spareto.com/products/nissens-radiator-engine-cooling/637627) | jádro chladiče 510 × 398 × 16, hrdla 35 | 2026-12-13 |
| [Dacia OE baterie (PDF)](https://cdn.group.renault.com/dac/ro/promotii-service/BateriiOEDacia.pdf.asset.pdf/a3a1f8731c.pdf) | L1 50 Ah 207 × 175 × 190; L2 60 Ah S&S 242 × 175 × 190 | jen výsledek vyhledávání |
| [fuseandrelay – Logan 2](https://fuseandrelay.com/?p=2606) | skříň pojistek vlevo vedle baterie, Er3, Er5, Ef11, Ef12, Ef13 | 2026-12-13 |
| [oscaro – cívka D4F Twingo](https://tutoriels.oscaro.com/Guide/Changing+the+ignition+coil+and+harness+on+Renault+Twingo+1/4425?lang=fr) | válec 1 u setrvačníku, pořadí kabelů, 3× Torx T30 | 2026-12-13 |
| [automarket.ro](https://www.automarket.ro/stiri/oficial-dacia-logan-12-16v-cu-gpl-costa-8300-de-euro-in-romania-38046.html) | tovární LPG Landi Renzo na 1.2 16V | 2026-12-13 |
| [Landi Renzo OMEGAS příručka](https://lpgtech.ua/assets/uploads/files/42296-Instruktsiya-po-oborudovaniyu-propan-3,4-tsilindra.pdf) | 2 elektromagnety, vzdálenosti filtru, umístění ECU | jen výsledek vyhledávání |
| [L'argus – Dacia GPL](https://www.largus.fr/actualite-automobile/prix-de-la-gamme-dacia-gpl-10218397.html) | nádrž LPG v místě rezervy, přepínač na palubní desce | jen výsledek vyhledávání |
| [GoodMecano – snímač PMH](https://www.goodmecano.com/reparation-automobile-par-marque/renault/clio-iii/remplacement-capteur-pmh-1409256) | tvrdí, že u D4F je PMH u řemenu rozvodů (rozpor) | jen výsledek vyhledávání |
