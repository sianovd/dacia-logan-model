# L3 PalivoLPG – stav (systémy Palivo_Sani a LPG)

Skript `scripts/PalivoLPG_L3.py` (samostatný, nenačítá L2) → `parts/PalivoLPG_L3.blend`, rendery
`renders/PalivoLPG_L3*.png`, reference `reference/L3_PalivoLPG.csv`, měření `mereni/L3_PalivoLPG/`.

| Systém | L2 (Pohon_L2) | L3 | z toho úroveň 1 / 2 / 3 |
|---|---|---|---|
| Palivo_Sani | 28 (15 / 13 / 0) | 82 | 24 / 44 / 14 |
| LPG | 30 (29 / 1 / 0) | 77 | 36 / 41 / 0 |

Měření: 8 referenčních rozměrů, 8 OK (nádrž LPG 600 × 600 × 200 a střed −3,20/0/0,36, tryska M8).

## Identifikace továrního LPG (Logan MCV II 2014, D4F 732/734 LPG)

- Tovární montáž Dacia „LPG ready“ dělá polská firma (výroba Logan/Sandero LPG): systém **Landi Renzo,
  generace Omegas** (se.pl, Auto Świat). Ověřeno z více zdrojů na úrovni „Landi Renzo“, generace Omegas
  z příručky Omegas a dílů OE.
- Díly s OE číslem Renault: filtr plynné fáze **Landi Renzo FL-ONE** (OE 169191877R / 169193708R),
  filtr kapalné fáze v ventilu reduktoru OE 169198413R „Logan/Sandero 1.2 Omegas“ (agsiedlik).
  Ten filtr patří k reduktoru **LI10** – reduktor je proto modelován jako LI10 (úroveň 1, neověřeno štítkem;
  příručka Omegas popisuje i IG1).
- Palivové čerpadlo: modul Magneti Marelli MAM00157M = OE 172022377R (3 bar, 80 l/h), výslovně pro
  Logan MCV II 1.2 LPG D4F 734 (winparts).

## Zdroje

| Zkratka | Odkaz |
|---|---|
| RB_* | renaultbook.com (Logan II / Sandero II D4F: filtr vzduchu, sací potrubí, škrticí klapka, lišta a vstřikovače, nádrž a modul, vedení paliva, absorbér par) – URL v hlavičce skriptu |
| OMEGAS | https://hybridsupply.de/wp-content/uploads/hsd_9462.pdf (montážní příručka Landi Renzo Omegas) |
| LR_LI10 | agsiedlik.pl – filtr OE 169198413R pro Logan/Sandero 1.2 Omegas |
| FLONE | Landi Renzo FL-ONE, OE 169191877R / 169193708R |
| RS | roulez-serein.fr (servis LPG Dacia: filtry, „capteur MAP“ na rampě, intervaly) |
| SE | se.pl (Sandero 1.2 16V tovární LPG: plnicí ventil pod dvířky nádrže, nádrž 34 l pod kufrem) |
| STAKO | https://nagaz24.com/stako-zbiornik-wewn-600-200-42-ztw (toroid 600/200, 42 l) |
| AT02 | agsiedlik.pl – Tomasetto AT02 toroidní multiventil (plnění Ø8 M12x1, odběr Ø6 M10x1, cívka 11 W) |
| MM_MODULE | winparts – Magneti Marelli MAM00157M |
| AD, AD_LPG | auto-data.net (benzín 50 l; LPG 32 l užitných) |

## Díly – Palivo_Sani

| Díl | Úr. | Zdroj | Ověřeno | Odhad | Neznámé |
|---|---|---|---|---|---|
| Sani_vstup_mrizka, Sani_snorchl | 2 | RB_AIRBOX | snorchl jde z předního panelu do skříně, odpojuje se na obou koncích | tvar a průměr trychtýře, poloha těsně za maskou pod horní příčkou čela | přesný tvar vstupu (jak moc ho ucpe sníh) |
| Vzduchovy_filtr_skrin/viko/srouby/uchyt/vlozka/ram/hrdla | 3/2/1 | RB_AIRBOX | skříň na víku hlavy, vypáčit, posunout doprava z klapky; spona (4), hadice (5) olej a (6) převodovka; víko na šrouby (1) | rozměr skříně, počet šroubů, rozměr vložky | katalogový rozměr vložky D4F |
| Vzduchovy_filtr_vystup, _spona_klapky | 2/3 | RB_AIRBOX, RB_THROTTLE | koleno na klapku se sponou | tvar kolena | typ spony |
| Sani_plenum, rameno_1..4, priruba, tesneni, srouby (12)/(13), jazyk, tesneni_klapky | 3/2/1 | RB_INTAKE, RB_THROTTLE | postup demontáže, šrouby k víku a k hlavě 6 Nm → 10 Nm, Loctite, nové těsnění; klapka 9 Nm | tvar komory a ramen, počet šroubů | – |
| Palivova_lista + srouby, drzaky, pripojka | 3/2 | RB_FUEL | 3,5 bar, 80–120 l/h, šrouby (1), rychlospojka | M6/klíč 10 | – |
| Vstrikovac_1..4, spony, zasuvky | 3/2/1 | RB_FUEL | spona (2), nové kroužky a spony, kalibrace | tvar | – |
| Palivova_nadrz (+kopule, pasy, srouby, tepelny_stit) | 2/1 | AD, RB_TANK | 50 l, demontáž zespodu přes pravé zadní kolo, tepelný štít | tvar a uchycení | tvar nádrže |
| Plnici_trubka_benzin, Odvetrani_plnici_trubky, Plnici_hrdlo_benzin, vicko | 2/1 | RB_TANK | demontáž přes pravé zadní kolo, hrdlo vpravo vzadu | trasa za podběhem, mimo obložení kufru | – |
| Palivove_cerpadlo_modul, matice, tesneni, zasuvka, pripojky, Poklop_cerpadla | 3/2 | RB_TANK, MM_MODULE | poklop pod sedákem (Car. 1363), matice Mot. 1397, značky 9/10/11, přívod (5) a zpátečka (6), OE 172022377R | rozměry modulu | kam vede zpátečka |
| Palivovy_filtr | 1 | RB_FUEL, RB_TANK | renaultbook vnější filtr u D4F neuvádí | jen sítko v modulu | zda je vnější filtr (pohled pod auto) |
| Palivove_vedeni | 2 | RB_LINES | 8/10 mm, rychlospojky Legris/Raymond, spoj ≥ 50 cm od katalyzátoru | trasa vpravo pod podlahou | – |
| Absorber_par, Ventil_odvetrani_absorberu, hadice | 2/1 | RB_EVAP, RB_INTAKE | absorbér za pravým předním blatníkem, ventil do sání | trasy hadic | – |
| Hadice_podtlak_posilovac | 2 | RB_INTAKE | odpojuje se při sundání sání | trasa | – |

## Díly – LPG

| Díl | Úr. | Zdroj | Ověřeno | Odhad | Neznámé |
|---|---|---|---|---|---|
| LPG_nadrz, stitek, konzola, srouby | 2/1 | STAKO, AD_LPG, SE, ROZHRANI | toroid v jamce, 32–34 l užitných, střed z rozhraní | typová nádrž 600/200 (OE neověřena), patky a šrouby | výrobce a datum na štítku |
| LPG_multiventil, civka, snimac_hladiny, konektory | 2/1 | AT02, OMEGAS | funkce, přípojky Ø8/Ø6, cívka 12 V 11 W | typ ventilu, poloha konektorů | výrobce multiventilu |
| LPG_kryt_multiventilu, odvetrani_krytu, pruchodka_podlahy | 1 | STAKO | kryt a odvětrání pod vůz existují | rozměry | – |
| LPG_plnici_hrdlo, zatka, plnici_vedeni | 2/1 | SE, AT02 | plnicí ventil pod dvířky vedle benzínu | trasa za obložením kufru, pod podlahou | tvar a adaptér |
| LPG_vedeni, prichytky | 1 | OMEGAS | Ø6 měď, ≥ 150 mm od výfuku | trasa vpravo pod podlahou | skutečná trasa |
| LPG_reduktor, drzak, srouby, elektromagneticky_ventil + civka + konektor, snimac_teploty + konektor | 1/2 | OMEGAS, LR_LI10 | na karoserii pod hranou chladiče, ohřev paralelně s topením, cívka 11 W, NTC 4,7 kΩ SICMA 2, filtr kapalné fáze OE 169198413R | typ LI10, poloha za pravou věží tlumiče | typ a místo podle štítku |
| LPG_hadice_chlazeni_*, spony, hadicka_kompenzace | 2/1 | OMEGAS | 15/23 mm na T-kusy topení (MotorChlazeni `T_kus_LPG_*`), MAP hadička 5/10 | trasy | – |
| LPG_hadice_reduktor_filtr, LPG_filtr, spony, LPG_hadice_filtr_rampa | 2 | OMEGAS, FLONE, RS | FL-ONE, Ø14, délky 0,55 m (max 0,70) a 0,23 m (max 0,25), výšky reduktor < filtr < rampa | poloha filtru, rozměr těla | – |
| LPG_rampa_vstrikovacu, srouby, drzak, snimac_tlaku + konektor, vstrikovac_1..4 + konektory | 2/1 | OMEGAS, RS | 4 vstřikovače, 2× M6, snímač tlaku a teploty na rampě | poloha na sání | – |
| LPG_hadicka_1..4, LPG_tryska_1..4 | 2 | OMEGAS | 6/13 mm, délky 0,13–0,16 m (max 0,18, rozdíl max 2 cm), tryska M8x1 Ø4 | místo trysky v rameni | – |
| LPG_ECU, konektor_ECU, pojistka | 1/2 | OMEGAS | svisle, mimo teplo a vodu, 56pin SICMA s pákou, pojistka 20 A | místo vpravo vpředu u chladiče | skutečné místo |
| LPG_svazek*, LPG_pruchodka_prepazky | 1 | OMEGAS | přerušení benzínových vstřikovačů, větve ke cívkám | trasy | – |

## Posunute body rozhrani

| Objekt | L2 | L3 | Důvod / zdroj |
|---|---|---|---|
| Plnici_hrdlo_benzin | (−2,95, −0,84, 0,78) | (−2,975, −0,84, 0,79) | do misky hrdla pod `Dvirka_nadrze` (Karoserie) |
| LPG_plnici_hrdlo | (−2,95, −0,84, 0,72) | (−2,918, −0,856→−0,811, 0,775) | vedle benzínu pod dvířky (SE), uvnitř boku |
| Absorber_par | (0,55, −0,66, 0,45) | (0,46, −0,745, 0,50) | mezi vnitřním a vnějším blatníkem (RB_EVAP), mimo expanzní nádržku |
| Palivova_nadrz | x −2,42..−1,78, z 0,215–0,315 | x −2,43..−1,83, z 0,235–0,345; kopule y ≤ 0,235 | nad výfukem a za schodem podlahy, mimo lanko ruční brzdy (ZadekBrzdyKola) |
| Palivove_cerpadlo_modul / Poklop_cerpadla | modul z 0,33–0,38; poklop z 0,38 | modul z 0,23–0,37; poklop z 0,437–0,449 v podlaze | poklop v rovině zvýšené podlahy pod sedákem (RB_TANK) |
| LPG_reduktor | (−0,18..−0,06, −0,50..−0,38, 0,52–0,64) | základna (−0,22, −0,45, 0,60), ventil nad brzdovým potrubím | mimo `Brzdove_potrubi_PP` a věž tlumiče |
| LPG_ECU | (0,20..0,32, −0,60..−0,57, 0,62–0,74) | (0,39..0,42, −0,66..−0,54, 0,60–0,72) | mimo nový vnitřní blatník (KaroserieSkla) a expanzní nádržku (MotorChlazeni) |
| LPG_filtr | (0,47, −0,30, 0,72) | (0,40, −0,33, 0,665) | výšky reduktor < filtr < rampa (OMEGAS), mimo ventil absorbéru |
| LPG_rampa_vstrikovacu | (0,47..0,51, −0,15..0,01, 0,60–0,64) | (0,477..0,513, −0,16..0,03, 0,683–0,717) | nad filtrem (OMEGAS) |
| Hrdla odvětrání ve skříni filtru | spodek skříně (0,30/0,25; 0,05) | olej (0,25, 0,064) na boku +Y; převodovka (0,117, 0,054) | konce hadic v MotorChlazeni L3 a PrevodovkaVyfuk L3 |
| T-kusy topení pro reduktor | (−0,30, 0, 0,62) a (−0,30, −0,06, 0,60) | beze změny | MotorChlazeni `T_kus_LPG_*` |
| Stoupačky LPG vedení, plnicího vedení a vodičů multiventilu | (−2,93..−2,95, −0,24..−0,28) na okraji jamky | (−2,89..−2,91, −0,30..−0,34), mimo stěnu jamky; dolů do jamky jen otvorem průchodky (−3,205, 0) | otvor průchodky v `Jamka_rezervy` (KaroserieSkla L3) |
| LPG_svazek_prepinac konec | – | (−1,30, 0,04, 0,425) u `LPG_prepinac` | po podlaze k tunelu, přes tunel pod konzolou |

## Zbývající kolize (kontrola proti `dacia-logan.blend` a všem L3 balíčkům)

Záměrné dotyky: šrouby sání do `Hlava_valcu`; koleno filtru a těsnění na `Skrtici_klapka`; senzory a šrouby
RizeniMotoru v `Sani_plenum`; zásuvky vstřikovačů × `Konektor_vstrikovace_*`; ventil absorbéru × jeho
konektor; hadice reduktoru × T-kusy a hadice topení; hrdla filtru × odvětrávací hadice; průchodky v jamce
rezervy, v podlaze a v přepážce; držák reduktoru na věži tlumiče; vodič přepínače do konzoly a k přepínači;
hrdla benzínu a LPG v boku (miska hrdla).

Jen v `dacia-logan.blend` (starší L2 díly, v L3 balíčcích už vyřešeno): `Palivova_lista` × L2
`Konektor_vstrikovace_*`, `Sani_plenum` × L2 svazky Rizeni_motoru, `Sani_rameno_4`/`Vstrikovac_4_zasuvka` ×
L2 `Merka_oleje`, `Vzduchovy_filtr_skrin` × L2 `Plnici_hrdlo_oleje`, `LPG_ECU` × L2 `Expanzni_nadrzka`.

## Otevřené otázky (rozhodne fotka skutečného auta)

1. Štítek a místo reduktoru (LI10 nebo IG1, vlevo/vpravo, na věži nebo na přepážce).
2. Místo ECU LPG a pojistky.
3. Kde sedí filtr FL-ONE a rampa vstřikovačů (na sání vpředu?).
4. Výrobce a štítek nádrže (datum výroby – životnost 10 let) a typ multiventilu.
5. Je pod autem vnější benzínový filtr?
6. Uspořádání pod dvířky nádrže (plnicí ventil LPG vedle benzínu?).
7. Tvar vstupu sání za maskou (kudy jde sníh).
