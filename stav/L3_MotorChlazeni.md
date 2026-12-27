# L3 MotorChlazeni – motor D4F a chlazení (systémy Motor, Chlazeni)

Skript `scripts/MotorChlazeni_L3.py` → `parts/MotorChlazeni_L3.blend` (kolekce `Motor`, `Chlazeni`),
náhledy `renders/MotorChlazeni_L3.png`, `_vule_ventilu.png` (bez krytu vahadel), `_rozvody.png`
(bez krytů rozvodu a nádržky), `_chlazeni.png`, `_olej_zezadu.png`, `_vodni_komora.png`.
Reference `reference/L3_MotorChlazeni.csv`, měření `mereni/L3_MotorChlazeni/` (`SOUHRN.md`,
`porovnani.csv`), kolize `mereni/L3_MotorChlazeni/kolize.py` → `kolize.csv`. Stav k 2026-12-13.

**Hlavní zdroje** (odkaz je v tagu `source` každého dílu):
- Renault Technical Note 6004A „D4D/D4F“ (77 11 328 182, 07/2004, pdfcoffee.com) – rozměry a
  utahovací momenty: hlava 99 ± 0,05 mm, těsnění pod hlavou 0,49 ± 0,04 mm, vůle ventilů,
  šrouby hlavy, rozvody, čerpadla, olejový filtr, vana.
- renaultbook.ru, Logan 2 D4F – postupy: seřízení vůle ventilů, kryt vahadel, rozvody, vodní
  čerpadlo, vodní komora s termostatem, schéma chlazení, výměna oleje, vana, tlak oleje,
  měření komprese, uložení motoru.
- auto-data.net (vrtání 69, zdvih 76,8), Nissens 637627 (chladič 510 × 398 × 16 mm, hrdla 35 mm),
  Hengst H97W12 (filtr Ø 65 × 64 mm), fórum cliosport (filtr vzadu na bloku nad poloosou),
  vladbranianu/mechanical-presentations (SOHC, vahadla se stavěcími šrouby, bez hydraulik).

**Úrovně:** L3 = namodelovaný detail pro opravu a zároveň klíčový rozměr nebo poloha ze zdroje.
L2 = rozměr nebo poloha ze zdroje, tvar odhad. L1 = odhad (detail pro opravu je namodelovaný,
poloha a tvar odhadnuté).

## Počty

| Systém | před (Pohon_L2) | po (L3) | úrovně po |
| --- | --- | --- | --- |
| Motor | 26 (L1 18, L2 8) | 92 | L1 52, L2 38, L3 2 |
| Chlazeni | 14 (L1 13, L2 1) | 51 | L1 38, L2 9, L3 4 |

Měření: 26 rozměrů s referencí, 26 OK, průměrná odchylka 0,3 % (největší studna svíčky +1,5 mm).
Model je postavený podle stejných čísel, takže „OK“ je shoda se zdrojem, ne nezávislé ověření.

## Motor

**Ventilový rozvod – vůle ventilů (hlavní cíl opravy).** D4F je SOHC 16V: jeden vačkový hřídel
v hlavě, dvě osy vahadel, vahadla se stavěcím šroubem a kontramaticí, **žádná hydraulická
zdvihátka ani podložky**. Díly `Vackovy_hridel`, `Osa_vahadel_sani`, `Osa_vahadel_vyfuk`,
`Vahadlo_sani_1-4` (vidlicová, obkračují studnu svíčky), `Vahadlo_vyfuk_1-4`,
`Serizovaci_srouby_sani/vyfuk_1-4`, `Ventily_sani/vyfuk_1-4` – L1 (poloha odhad), hodnoty v tagu:
vůle za studena sání 0,10 ± 0,05, výfuk 0,15 ± 0,05 mm (TN; jiná tabulka v TN 0,05–0,15 / 0,10–0,20
podle verze vačky s drážkou), kontramatice 10 Nm, postup renaultbook (kolík PMH Mot. 1054 do
setrvačníku, pak po úhlech +20° E1/E3, +240° A1/A3, +120° E2/E4, +240° A2/A4). Neznámé: přesná
poloha os vahadel a ventilů v hlavě.

**Kryt_vahadel** (L2) – skořepina 4 mm, studny pro svíčky vyvrtané; montáž: nové těsnění,
silikon u ložisek vačky 1 a 5, 12 Nm (TN), postup renaultbook. **Tesneni_krytu_vahadel** (L2),
**Srouby_krytu_vahadel** (L1). **Studna_svicky_1-4** (L2) – trubky Ø 30 mm od sedla svíčky
Z 0,625 do vrchu krytu (115 mm) podle ZapalovaniElektrika_L3 (NGK LZKAR7B, závit 26,5 mm);
hlava a kryt mají v těchto místech vyvrtané otvory Ø 30 a závit Ø 12.

**Hlava_valcu** (L3) – výška 99 mm (TN), šrouby `Sroub_hlavy_01-10` (L2): 20 Nm, povolit,
20 Nm + 230° ± 6°, nové, nenaolejované (TN, renaultbook). Půdorys hlavy 200 × 305 mm odhad.
**Tesneni_pod_hlavou** (L3) – 0,49 mm, 2 kolíky, značka na straně olejového filtru (TN).
**Blok_valcu** (L1 tvar), **Valec_1-4** a **Pist_1-4** (L2, vrtání 69), **Klikovy_hridel** (L2,
hlavní čepy Ø 44 mm), válec 1 u setrvačníku, pořadí 1-3-4-2.

**Odvětrání a olej (pálení oleje).** `Odlucovac_oleje` (L1) na krytu vahadel,
`Odvetrani_klikove_skrine` (L2) do sání – leží přes kabel VN 1, což sedí s renaultbook (při
vyndání cívky se hadice odsune), poruchy to zmiňují. `Odvetrani_hrdlo_bloku` + `Hadice_odvetrani_bloku`
(L2, renaultbook: „trubka olejových par“ se odpojuje při sundání výfukového svodu) vzadu na bloku,
vede pod svazkem kabelů motoru. `Plnici_hrdlo_oleje` + víčko (L1), `Merka_oleje` (L2) + rukojeť,
`Olejova_vana` (L1, 10 Nm, silikon), `Vypustny_sroub` (L1, 20 Nm, nový kroužek),
`Kryt_setrvacniku_spodni` (L1), `Drzak_olejoveho_filtru` (L1), `Olejovy_filtr` (L2, Ø 65 × 64,
klíč Mot. 1330 Ø 66, 10–20 Nm) vzadu na bloku.

**Rozvody.** `Remen_rozvodu` (L1, ozubení a šířka neznámé), `Rozvodove_kolo_kliky`,
`Remenice_vacky` (dvojnásobný počet zubů), `Napinaci_kladka_rozvodu` (L2 – excentrická, imbus 6,
matice 24 Nm, šest otáček kliky; D4F nemá vodicí kladku), `Teleso_olejoveho_cerpadla` (značka
kola kliky proti tělesu), `Kryt_rozvodu` (L2), `Kryt_rozvodu_dolni`, `Remenice_klikoveho_hridele`
(L2, 40 Nm + 150° ± 6° podle renaultbook; starší TN 40 Nm + 70°), `Setrvacnik` (L2),
`Zatka_otvoru_koliku_PMH` (L1), `Remen_prislusenstvi` (L1) – obepíná řemenici kliky, alternátoru
a čerpadla posilovače (polohy řemenic z ZapalovaniElektrika_L3 a PredniNaprava_L3), napnutí
260 Hz alternátor / 210 Hz posilovač (TN). `Multifunkcni_drzak` (L1, 50 Nm).

**Uložení.** `Ulozeni_motoru_prave` (L2) + `Drzak_ulozeni_prave` (L1) + `Srouby_ulozeni_prave`
(L2, 62 Nm), `Tahlo_motoru_zadni` (L2, 105 Nm na motoru, 62 Nm držák na rámu) + `Srouby_tahla`,
`Ulozeni_prevodovky_leve` + šrouby (L1, moment nenalezen). `Stitek_motoru` (L2).

## Chlazeni

**Chladic** (L3, jádro 510 × 398 × 16, Nissens), komory, hrdla (L2, Ø 35), odvzdušňovací hrdlo,
silentbloky, `Ventilator` + motor + kryt (L1). Demontáž dolů (nárazník, ventilátor, kondenzátor).
**Vodni_komora_termostat** (L3) na konci hlavy u převodovky: 3 šrouby 10 Nm (`Sroub_vodni_komory_1-3`,
L2), nové těsnění (`Tesneni_vodni_komory`, L2), `Termostat` (L2) uvnitř komory (pružná pojistka),
`Odvzdusnovaci_sroub_1`; při demontáži zakrýt snímač PMH hadrem (renaultbook) – proto komora
leží těsně před zvonem spojky. Teplota otevření termostatu neznámá. **Vodni_cerpadlo** (L2,
samořezné šrouby 12 Nm renaultbook / 9 Nm TN) za rozvodovým řemenem + řemenice,
**Vstupni_trubka_cerpadla** (L2, 1 šroub 12 Nm, nové těsnění, zespodu) + hrdlo expanzní hadice.
**Hadice_horni** a **Hadice_dolni** (L3, průměr podle hrdel chladiče, trasa odhad) se sponami,
**Expanzni_nadrzka** + víčko (L1), `Hadice_expanzni`, `Hadice_odvzdusneni`, topení
`Hadice_topeni_privod`, `Hadice_topeni_privod_vymenik`, `Hadice_topeni_odvod_vymenik`,
`Hadice_topeni_odvod` (L1), `T_kus_LPG_privod`, `T_kus_LPG_odvod` (L1), `Odvzdusnovaci_sroub_2`.

## Posunute body rozhrani

Žádný bod z `ROZHRANI.md` se neposunul. Připojení LPG reduktoru zůstává: T-kus přívodu
(-0,30; 0,00; 0,62), T-kus odvodu (-0,30; -0,06; 0,60); konce hadic u reduktoru patří PalivoLPG.
Průchody topení příčkou zůstávají (-0,58; -0,05; 0,60) a (-0,58; -0,10; 0,58). Sedlo svíčky
Z 0,625 sdílené se ZapalovaniElektrika_L3.

Posunuté díly (ne body rozhraní), staré → nové:
- `Olejovy_filtr`: vpředu → vzadu na bloku, střed (0,073; -0,155; 0,43), osa X. Zdroj: cliosport
  (filtr vzadu nad pravou poloosou), renaultbook tlak oleje (snímač za tepelným štítem).
- `Plnici_hrdlo_oleje`: (0,305; -0,192; 0,725) → konec u rozvodů, víčko (0,345; -0,252; 0,784);
  mimo skříň vzduchového filtru. Odhad.
- `Merka_oleje`: rukojeť → (0,45; -0,19; 0,743), trubka podél čela bloku za alternátorem. Odhad.
- `Ulozeni_motoru_prave`: (0,21–0,29; -0,36…-0,28; 0,62–0,68) → (0,20–0,29; -0,40…-0,33;
  0,735–0,79), konzola na hlavě nad rozvody (renaultbook rozvody). Tvar odhad.
- `Expanzni_nadrzka`: (0,38–0,52; -0,60…-0,44; 0,55–0,72) → (0,225–0,33; -0,545…-0,445;
  0,645–0,745), mezi hadicí posilovače, vnitřním blatníkem a purge hadicí. Odhad.
- `Hadice_dolni`: nově končí na vstupní trubce čerpadla vzadu (0,072; -0,250; 0,425) podle
  schématu chlazení renaultbook.
- `Stitek_motoru`: na čelo bloku pod sání (renaultbook).

## Kolize (proti `dacia-logan.blend` + L3 balíkům, BVH)

Opraveno na mé straně: plug wells, odlučovač vs. kabely VN, hrdlo oleje vs. vzduchový filtr,
měrka vs. alternátor a sání, vodní komora vs. zvon spojky a cívka, táhlo, multifunkční držák,
nádržka vs. purge, LPG ECU, blatník a hadice posilovače, hadice odvětrání vs. svazek.

Zbývá (záměr nebo cizí díl):
- Zašroubované/nasazené: `Blok_valcu` × `Snimac_klepani`, `Snimac_tlaku_oleje`; svíčky v hlavě;
  sací příruba a šrouby na hlavě; T-kusy × LPG hadice; hadice topení × průchodka a příčka;
  `Tahlo_motoru_zadni` / `Srouby_tahla` × `Konzola_tahla_motoru` (šroub přes konzolu);
  silentbloky chladiče × `Predni_celo`.
- Cizí: `Palivove_vedeni` a `LPG_hadicka_kompenzace` (PalivoLPG) vedou skrz pravé uložení motoru;
  `Hadice_posilovace_sani` (PredniNaprava) prochází přes `Remen_prislusenstvi`;
  `Konektor_snimace_PMH` (RizeniMotoru) zasahuje do spony horní hadice u vodní komory;
  `RM_Spona_kabelu_lambda_horni` v `Kryt_rozvodu`; `Hadice_odvzdusneni` lehce v `Predni_celo`
  (horní příčka, tvar čela je odhad).

## Otevřené otázky (rozhodne fotka skutečného auta)

1. Na které straně bloku je olejový filtr (vzadu nad poloosou?) a kde je hrdlo oleje a měrka.
2. Poloha, tvar a velikost expanzní nádržky; kde odbočuje zpátečka topení.
3. Tvar konzoly pravého uložení motoru a vedení LPG hadic kolem ní.
4. Verze vačky (s drážkou nebo bez) – určuje, která tabulka vůlí ventilů platí; teplota termostatu.
