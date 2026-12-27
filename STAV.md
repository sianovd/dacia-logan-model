# Dacia Logan – 3D model: co je nakreslené, podle čeho a jak kvalitně

Model konkrétního auta: Dacia Logan MCV II kombi (K52, 2014), motor Renault
D4F 732/734 1.2 16V 1149 cm³, 55 kW na benzín / 53 kW na LPG, tovární LPG, Euro 5, pneu
185/65 R15.
Účel: naučit se, co kde v autě je, a hlavně jak to opravit. Přednost má to, co může
způsobovat ztrátu výkonu a chcípání.
Stav k 2026-12-13 (L3).

## Jak to funguje

Stejný postup jako u modelu Lady 2112 ([lada-2112-model](https://github.com/sianovd/lada-2112-model)):

- Rozděl a panuj: úroveň L0 je celé auto v blocích, každá další úroveň zpřesní skupinu a v sestavě nahradí tu předchozí.
- Úrovně L1–L2 stavějí skupiny skripty `scripts/<Skupina>_L<n>.py`, úroveň L3 balíky skripty `scripts/<Balík>_L3.py`. Každý skript vyrobí svůj `parts/*.blend` a náhledy v `renders/`.
- `scripts/assemble.py` složí `dacia-logan.blend`, a to za každý systém z nejvyšší dostupné úrovně. Při tom hlásí:
  - `CIZI`, když skupina postaví systém, který nevlastní;
  - `DUPLICITA`, když dvě skupiny postaví stejně pojmenovaný díl.
- Každý objekt nese vlastnosti `system`, `level`, `source`, `note` a `poruchy`. V `poruchy` jsou česky typické závady a příznaky. V Blenderu je najdeš v Object Properties → Custom Properties.
- Souřadnice: metry, X dopředu, Y doleva, Z nahoru, počátek na zemi pod středem přední nápravy (`scripts/common.py`). Auto má volant vlevo, řidič sedí na +Y.
- Spuštění (PowerShell):
  `& "C:\Program Files (x86)\Steam\steamapps\common\Blender\blender.exe" -b --factory-startup --python scripts\assemble.py`
- Měření: `blender -b dacia-logan.blend --python scripts\measure.py` zapíše `mereni/SOUHRN.md`.
- L4 (podle fotek auta v `photos/`): `scripts/Fotky_L4.py` volá `assemble.py` až po složení L3. Kamery fotek: `scripts/Kamery_fotky.py` (`cams --save`, `compare`) a data v `kamery/`. Popis je v `stav/L4_Fotky.md`, porovnání v `renders/Fotky_L4_porovnani.jpg`.

## Stupnice kvality

| Úroveň | Co znamená |
| --- | --- |
| L0 | hrubý blok nebo válec na přibližném místě; jen „kde to je“ |
| L1 | správný obrys a rozměr dílu, rozdělený na hlavní poddíly |
| L2 | tvar, rozměr nebo poloha podle zdroje (katalog, příručka, manuál) |
| L3 | detail pro opravu: šrouby, konektory, hadice, přípojky |
| L4 | podle změřeného skutečného auta |

## Přehled po systémech

Sestava má 974 dílů a všechny systémy jsou postavené na L3, tedy z balíků `scripts/<Balík>_L3.py`. Číslo L3 u systému říká, jakou nejvyšší úroveň mají jeho díly, ne že ji mají všechny. Každý díl má vlastní úroveň: L3 jen tam, kde je modelovaný detail pro opravu a hlavní rozměr nebo poloha má zdroj, L2 tam, kde má zdroj rozměr nebo poloha, ostatní díly jsou L1. Celkem je 63 dílů na L3, 329 na L2 a 582 na L1.

Na L3 to dotáhlo devět subagentů, jeden na balík. Každý prošel díly svého balíku proti katalogům, příručkám a fotkám na internetu. Rozpis po dílech, tedy co bylo ověřeno, co je odhad a co zůstává otevřené, je v `stav/L3_<Balík>.md`.

| Balík | Systém | Dílů (L1 / L2 / L3) | Co se ověřilo ze zdrojů |
| --- | --- | --- | --- |
| KaroserieSkla | Karoserie | 105 (51 / 48 / 6) | proporce podle bokorysu MCV II (rozvor jako měřítko), příručka s. 6.8, výška prahu kufru 600 mm; přepážka s průchodkami, odtoky vody, podběhy a věže tlumičů |
| | Skla | 17 (6 / 11 / 0) | stěrače 560/510 a zadní 290 mm |
| InterierSvetla | Interier | 39 (35 / 3 / 1) | OBD zásuvka (L3), pojistky v kabině za dvířky na kraji palubní desky u řidiče (A = odpojení LPG, 19 = vstřikování a přístrojová deska, 34 = diagnostika), pedál plynu OE 180022703R |
| | Osvetleni | 28 (24 / 4 / 0) | typy žárovek podle příručky; zadní svítilny kombi se vyndávají z kufru po povolení jednoho šroubu |
| MotorChlazeni | Motor | 92 (52 / 38 / 2) | ventilový rozvod: vahadla se seřizovacím šroubem a pojistnou maticí (10 Nm); vůle za studena sání 0,10 / výfuk 0,15 mm (Renault 6004A); řemen s excentrickým napínákem, olejový filtr vzadu na bloku |
| | Chlazeni | 51 (38 / 9 / 4) | vodní komora s termostatem, hadice s odbočkami T k reduktoru LPG |
| PalivoLPG | Palivo_Sani | 82 (24 / 44 / 14) | sání od masky, škrticí klapka, sací potrubí s pořadím utahování, modul čerpadla OE 172022377R (3 bar) |
| | LPG | 77 (36 / 41 / 0) | systém Landi Renzo Omegas, filtr plynné fáze FL-ONE (OE 169191877R), reduktor zřejmě LI10, toroidní nádrž s multiventilem v jamce rezervy |
| ZapalovaniElektrika | Zapalovani | 32 (20 / 8 / 4) | svíčky NGK LZKAR7B (OE 8200662185), M12×1,25, klíč 14, 23 Nm, mezera 0,65 mm; cívka na 3 šroubech Torx T30 |
| | Elektrika | 53 (34 / 18 / 1) | baterie 207 × 175 × 190, pojistky a relé motoru (Er1–Er5, Ef1–Ef13), kostřicí body, startér a alternátor s utahovacími momenty |
| RizeniMotoru | Rizeni_motoru | 86 (62 / 21 / 3) | škrticí klapka a snímač klepání na L3; snímač PMH Hella 6PU 009 110-871 se 2 piny; u každého konektoru zapsáno, kudy se k němu dostane voda |
| PrevodovkaVyfuk | Spojka_Prevodovka | 35 (31 / 4 / 0) | převodovka JH3, kotouč spojky 180 mm, výpustná zátka čtyřhran 8 mm (25 Nm) |
| | Vyfuk | 23 (11 / 9 / 3) | katalyzátor 790 mm (OE 200288788R), zadní díl 1400 mm (OE 200104223R), značky pro řez P1/P2 |
| PredniNaprava | Predni_naprava | 63 (39 / 16 / 8) | rameno Delphi TC3920, ložisko 37 × 72 × 37 s ABS |
| | Rizeni | 38 (22 / 11 / 5) | hřeben JTEKT 1011 mm, spojovací tyč 210 mm, čerpadlo TRW JPR1039 |
| ZadekBrzdyKola | Brzdy | 96 (60 / 32 / 4) | přední kotouč 258 × 22 větraný (TRW DF6534 pro MCV II 1.2); vzadu buben 9" 228 mm s válečkem 19 mm (jiný než u sedanu); destičky 140 × 18 do 04/2015 |
| | Zadni_naprava | 37 (29 / 8 / 0) | tlumič MCV II KYB 343418 (OE 8200742812); pružina pro D4F nenalezena |
| | Kola | 20 (8 / 4 / 8) | 185/65 R15 na 6J × 15 ET40, rozteč 4 × 100, středicí otvor 60,1, šrouby M12 × 1,5 na 105 Nm |

**Měření, stav k 2026-12-13** (`mereni/SOUHRN.md`; pro každý balík zvlášť `mereni/L3_<Balík>/`): 249 rozměrů se zdrojem, všech 249 v toleranci, průměrná odchylka 0,3 %. Reference ze sedanu, které MCV nahradil (buben 203 mm, čelisti, kotouč 259 × 20,6), jsou v `reference/Podvozek.csv` zakomentované s odkazem na nové hodnoty.

Co měření znamená:
- Model je postavený podle stejných referencí, kterými se měří. „OK“ tedy znamená „odpovídá katalogu nebo příručce“, ne nezávislé ověření.
- Měří se obalová krabice dílu, ne jeho tvar. Tvar je kontrolovaný na náhledech (`renders/sestava*.png` a `renders/<Balík>_L3*.png`).
- Střety mezi balíky prověřili subagenti testem překryvu sítí (BVH). Zbylé překryvy jsou záměrné spoje, třeba šroub v závitu nebo snímač v otvoru.
- Nic není změřené na skutečném autě.

**Známé rozpory a nejistoty:**
- Kód motoru je **D4F 734** ; skripty uvádějí „D4F 732/734“, což ho zahrnuje. Válec 1 je u převodovky, v modelu na straně +Y (`Svicka_1` až `Svicka_4` jdou od převodovky k rozvodům).
- Snímač teploty chladicí kapaliny sedí v nálitku vodní komory přímo pod cívkou a protíná ji. Strana hlavy s cívkou je neověřená. Katalogy délek VN kabelů si odporují: Beru uvádí délky skoro stejné, jiný obchod odstupňované. Rozhodne až fotka.
- Vzdálenost pedálu plynu (X −0,95) od bodu kyčle sedadla vychází 0,68 m; obvykle bývá 0,85–0,95 m. Buď je přepážka s pedály v modelu moc vzadu, nebo kabina moc vpředu. Rozhodne změření na autě.
- Poloha ECU motoru, čerpadla posilovače, jednotky ABS, reduktoru LPG a LPG ECU jsou odhady.
- Snímač PMH: zdroje se rozcházejí mezi zvonem spojky a stranou rozvodů.
- Rozchod kol: largus.fr uvádí 1493/1476 mm, příručka Dacia 1497/1486 mm; model drží 1493/1476.

## Kde je co důležitého pro opravu

- **OBD zásuvka** je dole v odkládací schránce spolujezdce, za krytkou, tedy vpravo ([klavkarr](https://www.klavkarr.com/location-plug-connector-obd/Dacia-logan-2-1)). Tam se připojuje Vgate iCar Pro.
- **Přepínač LPG s ukazatelem hladiny** je na středové konzoli mezi řadicí pákou a ruční brzdou (příručka Dacia).
- **Pod skříní vzduchového filtru**, která leží na motoru, je většina podezřelých: blok cívky, kabely VN, svíčky, snímač otáček (PMH), škrticí klapka, MAP, vstřikovače. Polohy jednotlivých dílů jsou v `stav/L3_ZapalovaniElektrika.md`, `stav/L3_RizeniMotoru.md` a `stav/L3_PalivoLPG.md`.
- **Pojistky a relé motoru** (hlavní relé Er5, relé čerpadla Er3) jsou v pojistkové skříni vlevo vpředu vedle baterie.
- **Kostra motoru** vede na levý přední podélník pod baterií. Zkorodovaná kostra umí dělat náhodné výpadky.
- Snímač vačky tento motor podle zdroje nemá. Škrticí klapka je motorová (elektronická) a po sundání potřebuje kalibraci.
- **Multiventil LPG a jeho konektor** jsou v jamce rezervy pod podlahou kufru. Když těsnění pátých dveří propouští vodu, stéká právě sem.
- **Pojistky v kabině** jsou za dvířky na kraji palubní desky u řidiče: A = odpojení LPG, 19 = vstřikování a přístrojová deska, 34 = diagnostická zásuvka (příručka Dacia).

## Kdo co vlastní (hranice mezi balíky)

Body rozhraní s čísly jsou v [ROZHRANI.md](ROZHRANI.md). Úrovně L1–L2 stavěly tři skupiny (`common.GROUPS`: Karoserie, Pohon, Podvozek). L3 staví devět balíků (`common.PACKAGES`); každý vlastní jen své systémy a své soubory: `scripts/<Balík>_L3.py`, `parts/<Balík>_L3.blend`, `reference/L3_<Balík>.csv`, `stav/L3_<Balík>.md`. `assemble.py` hlásí `CIZI`, když balík postaví systém, který mu nepatří, a spouští ho jen hlavní session.


## Zdroje

| Zdroj | Co z něj | Ověřeno |
| --- | --- | --- |
| [auto-data.net – Logan II MCV 1.2 75](https://www.auto-data.net/en/x-23637) | šířka 1733, kufr 573 l, nádrž 50 l | 2026-12-13 |
| [Top Gear – Logan MCV 1.2 16V Laureate](https://www.topgear.com/car-reviews/dacia/12-16v-laureate-5dr/spec) | délka 4492, výška 1519 / 1550 s lištami, rozvor 2634 | 2026-12-13 |
| [largus.fr – Logan II 2014 1.2 16v 75 (sedan; podvozek je u MCV stejný – předpoklad)](https://www.largus.fr/fiche-technique/Dacia/Logan/II+L52/2014/Berline+4+Portes/12+16v+75ch-1106475.html) | rozchod 1493/1476, světlá výška 155, hydraulický posilovač | 2026-12-13 |
| [příručka Dacia Sandero/Logan/Logan MCV](https://www.user-manual.dacia.com/sites/dacia/files/Sandero_2_-_993-8_FRA.pdf) | s. 6.8 Logan MCV: 0,818 + 2,634 + 1,042 = 4,494 m, šířka 1,994 se zrcátky, výška 1,519 / 1,550; poloha přepínače LPG | 2026-12-13 |
| [renaultbook.ru – Logan 2, D4F](https://www.renaultbook.ru/en/Logan/2/power/fuel/komponenty-sistemy-upravleniya-dvigatelem-d4f-1-2-l) | seznam snímačů a akčních členů, postupy, kostřicí body | 2026-12-13 |
| [klavkarr – OBD Logan 2](https://www.klavkarr.com/location-plug-connector-obd/Dacia-logan-2-1) | poloha OBD zásuvky | 2026-12-13 |
| `reference/*.csv` a `stav/*.md` | všechny další zdroje po dílech (Brembo, Pierburg, Nissens, katalogy) | 2026-12-13 |
| `stav/L3_*.md` a `reference/L3_*.csv` | zdroje L3 po dílech: renaultbook, Renault Technical Note 6004A, Delphi, TRW, Meyle, KYB, Brembo, NGK, Hella, Landi Renzo Omegas, Magneti Marelli, Walker, bokorys MCV II, příručka Dacia NU 993-8 | 2026-12-13 |

## Co dodělat dál (podle priority závady)

1. **Přečíst chybové kódy** Vgate adaptérem. Podle kódu dotáhnout příslušný díl dál.
2. **Fotky** (L4 = podle skutečného auta). Prvních 40 fotek (2026-12-20) je zapracovaných (`stav/L4_Fotky.md`). Výfuk je vzadu u přepážky, ramena sání vedou přes motor dopředu (`stav/L4_Vyfuk.md`, 2026-12-25). Dál nejvíc rozhodne:
   - pohled pod kryt filtru nebo zespodu: potvrdí polohu cívky na zadní straně sání;
   - motor shora: na kterém konci hlavy je cívka a kudy vedou kabely VN; kde je snímač teploty a olejový filtr;
   - poloha ECU motoru a její štítek (Continental EMS3125, nebo Valeo V42?);
   - snímač PMH: na zvonu spojky, nebo u rozvodů;
   - LPG pod kapotou: štítek reduktoru (LI10, nebo IG1), filtr FL-ONE, lišta vstřikovačů, LPG ECU a její pojistka;
   - jamka rezervy: výrobce nádrže a datum výroby (nádrž má životnost 10 let), typ multiventilu, voda v jamce;
   - sání za maskou, tedy kudy se dostává sníh;
   - štítek baterie a vnitřek pojistkové skříně (štítek na víku).
3. **Změřit na autě:** přední kotouč (258 × 22 větraný?), zadní buben (228, nebo 203 mm?), vzdálenost pedálu od opěradla, přítomnost předních mlhovek.
4. Měsíc výroby auta: rozhoduje o destičkách (140 × 18 do 04/2015, 155 × 17 potom).
