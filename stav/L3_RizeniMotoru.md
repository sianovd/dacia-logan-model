# L3 Rizeni_motoru (ECU, snimace, svazky, konektory, kostry)

Skript `scripts/RizeniMotoru_L3.py` (samostatny, L2 .blend nenacita) zapisuje `parts/RizeniMotoru_L3.blend`
(jen kolekce Rizeni_motoru) a nahledy `renders/RizeniMotoru_L3*.png`. Reference `reference/L3_RizeniMotoru.csv`,
mereni a kolize v `mereni/L3_RizeniMotoru/`.

Pocet objektu: 59 (L2 10, L1 49) -> 86 (L3 3, L2 21, L1 62). Kazdy konektor je samostatny objekt s tesnenim
rozhrani, tesnenim vodicu, zajistovaci zapadkou a piny (pokud je pocet znamy); vlastnosti `piny` a `voda`
(kudy na nej muze voda nebo snih).

## Dily

| Dil | Uroven | Zdroj | Overeno | Odhad | Neznamo |
|---|---|---|---|---|---|
| ECU, Konektor_ECU_A/B, RM_ECU_drzak, RM_ECU_matice_1/2 | 1 | renaultbook ECU (postup, matice 8 Nm); ecubackup, MD-Flasher (EMS3125), arabdiag (Valeo V42) | postup demontaze, utahovaci moment, typ nejspis Continental EMS3125 | misto vlevo vpredu mezi vezi tlumice a pojistkovou skrini na vnitrnim blatniku, tvar, drzak | skutecne misto, typ (stitek), pocet konektoru a pinu |
| Skrtici_klapka, Skrtici_klapka_hrdlo | 3 | Pierburg 7.03703.00.0 (winparts), renaultbook klapka | 40 mm, elektricka, D4F 732 i 734 LPG, 4 srouby 9 Nm, nove tesneni, inicializace | tvar telesa | pocet pinu |
| Skrtici_klapka_motor, Konektor_skrtici_klapky, RM_Sroub_skrtici_klapky_1..4 | 2 / 2 / 1 | Pierburg, renaultbook | 9 Nm | 6 pinu (obvykle usporadani), M6 | piny dle katalogu |
| Snimac_PMH, RM_Sroub_snimace_PMH_1/2, Kabel_snimace_PMH, Konektor_snimace_PMH, RM_Drzak_svazku_PMH | 2 / 1 / 1 / 2 / 1 | Hella 6PU 009 110-871 (OE 8200772182, 2 piny, sroubovany, Logan MCV II D4F 732); renaultbook snimac PMH; cliosport (nahore na zvonu u konce bloku) | 2 piny, uchyceni srouby, drzak svazku (1), konektor (2) | presne misto na zvonu, srouby M5 | GoodMecano uvadi stranu rozvodu - rozpor |
| Snimac_tlaku_sani, RM_Sroub_MAP, Konektor_MAP | 2 / 1 / 2 | renaultbook sani (konektor (5)), autopartspro (OE 8200719629, 3 piny) | 3 piny, jeden sroub, O-krouzek | misto na celni stene saciho potrubi | - |
| Snimac_teploty_vzduchu, Konektor_teploty_vzduchu | 2 / 1 | renaultbook sani (samostatny konektor (6)) | samostatny snimac | 2 piny, misto | - |
| Snimac_teploty_kapaliny, Konektor_teploty_kapaliny | 1 | renaultbook snimac teploty (tesneni, dosedaci plocha, sundat filtr) | tesneni, postup | v nalitku nahore na vodni komore (nalitek z MotorChlazeni L3), M12x1,5 / 19 mm | pocet pinu (2 nebo 3), misto |
| Snimac_klepani, Konektor_klepani | 3 / 2 | renaultbook (hlavice 24 mm Emb. 1797, 20 Nm, za merkou); autodoc (2 piny, OE 8200680689) | 24 mm, 20 Nm, 2 piny | presne misto na bloku | - |
| Snimac_tlaku_oleje, Konektor_tlaku_oleje | 1 | renaultbook (vzadu na bloku u filtru, podle MotorChlazeni L3) | existence, strana bloku | misto nad filtrem, 22 mm, 1 pin | presne misto |
| Lambda_horni, Kabel_lambda_horni, Konektor_lambda_horni, RM_Spona_kabelu_lambda_horni, RM_Drzak_konektoru_lambda_horni | 2 / 1 / 2 / 1 / 1 | renaultbook svod (konektor (4), kabel odepnout z hlavy); EPS 1.998.095 (4 vodice, kabel 450 mm, jen z vysledku hledani) | M18x1,5, 22 mm, 4 vodice | vedeni kabelu, misto konektoru | OE cislo (rozporne) |
| Lambda_dolni, Kabel_lambda_dolni, Konektor_lambda_dolni, RM_Drzak_konektoru_lambda_dolni | 1 | renaultbook komponenty (dolni sonda existuje) | existence | vse ostatni | misto konektoru |
| Snimac_rychlosti, Konektor_rychlosti | 1 | odhad | - | nahore na JH3 | zda u vozu s ABS vubec existuje |
| Konektor_vstrikovace_1..4, RM_Vetev_vstrikovace_1..4, Svazek_vstrikovace | 2 / 1 / 1 | renaultbook sani (konektory vstrikovacu); poloha = Vstrikovac_N_zasuvka (PalivoLPG L3) | 2 piny, drateny zamek | vedeni | kde se do nich napojuje svazek LPG |
| Konektor_ventilu_absorberu | 1 | odhad | - | 2 piny, zespodu na ventilu | - |
| Rele_hlavni_Er5, Rele_cerpadla_Er3, Pojistka_Ef11, Pojistka_Ef13 | 2 | fuseandrelay (Er5 35 A, Er3 20 A, Ef11 25 A, Ef13 15 A) | hodnoty | poloha v pojistkove skrini | - |
| RM_Kostrici_bod_MAS, RM_Kostrici_bod_MAR, RM_Kostrici_vodic_MAS/MAR | 2 / 1 | renaultbook seznam kostricich bodu (MAS levy podelnik, MAR pravy) | ktery podelnik | presne misto | - |
| Prochodka_prepazky | 1 | odhad | - | misto ve svisle prepazce vedle pedaloveho bloku | - |
| Svazek_motoru, Svazek_motoru_zadni, RM_Spona_svazku_1..5, vetve | 1 | odhad | - | trasy | - |
| Svazek_do_kabiny | 1 | odhad | - | za vezi tlumice, nad posilovacem k pruchodce | - |
| Svazek_pedal_plynu, Konektor_pedal_plynu | 1 / 2 | Hella 6PV 009 978-821 (6 pinu); poloha konektoru nahore na modulu pedalu OE 180022703R (InterierSvetla L3, katalog) | 6 pinu, strana konektoru | trasa nad pedalovym blokem | - |
| Svazek_OBD | 1 | klavkarr (zasuvka dole v odkladaci schrance spolujezdce) | konec v zasuvce | trasa za palubni deskou | obsazeni pinu |
| Svazek_palivove_cerpadlo, Konektor_palivove_cerpadlo | 1 | renaultbook nadrz | konektor u modulu | trasa podel leveho prahu vedle kolejnice sedadla | - |

## Posunute body rozhrani

| Bod | Puvodne (L2) | Nove | Duvod / zdroj |
|---|---|---|---|
| ECU | (0.08-0.25, 0.56-0.60) | (0.118-0.27, 0.50-0.538, z 0.61-0.79), drzak na vnitrnim blatniku | kolize s vezi tlumice, vnitrnim blatnikem (KaroserieSkla L3) a ulozenim prevodovky; misto stale odhad |
| Konektor_ECU_A / B | (0.125/0.205, 0.58, 0.745) | (0.155/0.235, 0.519, 0.805) | s ECU |
| Snimac_teploty_kapaliny | (0.30, 0.12, 0.58) | (0.215, 0.126, 0.616) svisle | nalitek nahore na vodni komore (MotorChlazeni L3) |
| Konektor_teploty_kapaliny | (0.32, 0.12, 0.58) | (0.215, 0.126, 0.651) | s nim |
| Snimac_tlaku_sani + Konektor_MAP | (0.435, -0.025, nahore) | snimac (0.475, -0.058, 0.60) osa +X, konektor (0.5075, -0.058, 0.60) | horni strana sani je obsazena rameny a hadickami LPG trysek (PalivoLPG L3) |
| Snimac_teploty_vzduchu + konektor | (0.44, 0.04, nahore) | snimac (0.475, 0.012, 0.60), konektor (0.5025, 0.012, 0.60) | totez |
| Skrtici_klapka | stred y 0.095 | stred y 0.100, priruba na y 0.067 | dosedne na Sani_tesneni_klapky (PalivoLPG L3); vlastni tesneni zruseno, je u PalivoLPG |
| Konektor_skrtici_klapky | (0.475, 0.095, 0.675) | (0.4725, 0.100, 0.673) | s klapkou |
| Snimac_PMH | hrot podle L2 | hrot na polomeru zvonu v ose 45 st. | Hella + cliosport, zvon PrevodovkaVyfuk L3 |
| Konektor_snimace_PMH | (0.37, 0.12, 0.56) | (0.310, 0.158, 0.580) | mimo zvon spojky a sponu horni hadice |
| Konektor_klepani | (0.35, -0.02, 0.50) | (0.368, -0.02, 0.47) | v ose snimace |
| Snimac_tlaku_oleje + konektor | (0.325, -0.02, 0.40) / (0.357, ...) | (0.114, -0.155, 0.479) / (0.079, -0.155, 0.479) | renaultbook: vzadu u filtru (MotorChlazeni L3); nad filtrem kvuli katalyzatoru |
| Konektor_lambda_dolni | (-0.04, 0.12, 0.56) | (0.0, 0.24, 0.56) v drzaku na prevodovce | volne visel za motorem |
| Konektor_vstrikovace_1..4 | (0.35, y+0.015, 0.70) | (0.381, y zasuvky, 0.6635), zasunute zboku | zasuvky Vstrikovac_N_zasuvka (PalivoLPG L3) |
| Konektor_ventilu_absorberu | (0.496, -0.18, 0.69) | (0.464, -0.176, 0.669) zespodu | pred ventilem je LPG rampa |
| Snimac_rychlosti + konektor | (0.12, 0.40, 0.36) | (0.20, 0.40, 0.505) / (0.20, 0.40, 0.543) | konektor a svazek mimo skrin JH3 (PrevodovkaVyfuk L3) |
| Prochodka_prepazky | (-0.58, 0.53, 0.81) | (-0.58, 0.64, 0.75) | za ni je pedalovy blok, nad nim prepazka konci (z 0.856) |
| Konektor_pedal_plynu | (-0.93, 0.30, 0.49) | (-0.63, 0.29, 0.672) | konektor nahore na modulu OE 180022703R (InterierSvetla L3) |
| Svazek_OBD konec | pod schrankou | (-1.06, -0.30, 0.575) zespodu do zasuvky | trasa za palubni deskou (InterierSvetla L3) |
| Svazek_k_civce konec | stary konektor civky | (0.258, 0.1235, 0.737) | Konektor_civky (ZapalovaniElektrika L3) |

## Voda a snih

Nejexponovanejsi: Konektor_snimace_PMH (na zvonu, nastrik zespodu), Konektor_lambda_horni (pod odtokem z prostoru
stiracu), konektory ECU (smeruji nahoru pod spaaru kapoty, misto odhad), Prochodka_prepazky (zatekani do kabiny na
konektory pod deskou), MAP a hrdlo klapky (sneh nasaty snorchlem). Text u kazdeho dilu ve vlastnosti `voda`.

## Zbyvajici kolize (mereni/L3_RizeniMotoru/kolize.txt)

Zamerne (zasroubovano, zasunuto, prochazi): snimace v bloku, sani, svodu a katalyzatoru; konektory v zasuvkach
vstrikovacu a ventilu; pojistky a rele v pojistkove skrini; kostrici body na podelnicich; svazek OBD v zasuvce;
klapka v hrdle Vzduchovy_filtr_vystup (hadice nasazena na vstup klapky).

K reseni jinde: Snimac_teploty_kapaliny a jeho vetev vs Zapalovaci_civka (nalitek MotorChlazeni konci v z 0.616,
civka zacina v z 0.62); Svazek_palivove_cerpadlo vs Podlaha_zadni (hruby kvadr zvysene podlahy).

## Otevrene otazky (rozhodne fotka auta)

1. Kde presne je ECU a co je na stitku (Continental EMS3125 nebo Valeo V42)?
2. Snimac PMH: nahore na zvonu (cliosport) nebo na strane rozvodu (GoodMecano)?
3. Snimac teploty kapaliny: opravdu pod civkou na vodni komore?
4. Kde je konektor dolni lambdy a spinac tlaku oleje?
5. Ma vuz se ABS snimac rychlosti na prevodovce?
6. Kde se svazek LPG napojuje na konektory vstrikovacu?
