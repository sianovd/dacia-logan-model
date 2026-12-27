# L3 PredniNaprava – přední náprava a řízení (systémy Predni_naprava, Rizeni)

Skript `scripts/PredniNaprava_L3.py` → `parts/PredniNaprava_L3.blend` (jen kolekce
`Predni_naprava` a `Rizeni`), náhledy `renders/PredniNaprava_L3.png` (celek),
`_spodek`, `_zezadu`, `_pravy_roh` (pravý přední roh), `_hreben`
(hřeben, tyče, stabilizátor shora zezadu), `_cerpadlo` (čerpadlo, nádobka, hadice).
Reference `reference/L3_PredniNaprava.csv`, měření `mereni/L3_PredniNaprava/`.
Stav k 2026-12-13.

Úrovně: **3** = modelovaný detail pro opravu a zdroj pro klíčový rozměr/polohu, **2** = rozměr
nebo poloha ze zdroje, **1** = odhad. Šrouby mají rozměr (M10/M12/M14, klíč) **odhadem**,
pokud není řečeno jinak – momenty utažení jsem pro Logan II ve volných zdrojích nenašel.

| Systém | dílů L2 → L3 | L1 | L2 | L3 |
| --- | --- | --- | --- | --- |
| Predni_naprava | 32 → 63 | 28 → 39 | 4 → 16 | 0 → 8 |
| Rizeni | 18 → 38 | 16 → 22 | 2 → 11 | 0 → 5 |

Měření: 26 rozměrů s referencí, **26 OK**, průměrná odchylka 0,1 %
(`mereni/L3_PredniNaprava/SOUHRN.md`). Shoda opět znamená jen „model odpovídá katalogu“.

## Spojovací tyč – odchylka 6,1 % vyřešena

L2 měřila `Spojovaci_tyc_PL` dy 223,8 proti 211 (MOOG RE-AX-13417). Příčina: tyč vedla
šikmo a obálka obsahovala kouli kloubu navíc. Pro stejný díl (OE 485211105R / 485213172R,
Logan 2012–) uvádějí katalogy různé délky: **Delphi TA2890 obrys 210 × 36 × 36**
([spareto](https://spareto.com/products/delphi-tie-rod-axle-joint/ta2890)), MOOG 211
([spareto](https://spareto.com/products/moog-tie-rod-axle-joint/re-ax-13417)), TRW JAR754 193
([autoersatzteile.de](https://www.autoersatzteile.de/13677987-trw)), Febi 103018 185 s vnitřním
závitem M14×1,5 ([spareto](https://spareto.com/products/febi-bilstein-tie-rod-axle-joint/103018)).
Delphi udává obrys (délka × výška × šířka), takže **210 = celková délka včetně pouzdra kloubu
Ø 36**; 193 a 185 jsou jiné způsoby měření (bez pouzdra / od středu koule – neověřeno, které).
Model: pouzdro Ø 36 s vnitřním závitem na konci hřebene, tyč M14×1,5, celkem 210, osa skoro
přesně napříč. Konec závitu je na |y| 505,5 = polovina délky hřebene 1011 (Elstock).
Měření: dy 211,8 (ref. 210), dx 36,0, ymax 506,0 – vše OK.

## Přední náprava

| Díl | Úr. | Podle čeho | Co ověřeno / co je odhad |
| --- | --- | --- | --- |
| `Pomocny_ram` | 1 | [renaultbook – pomocný rám](https://www.renaultbook.ru/en/Logan/2/chassis/suspension/snyatie-i-ustanovka-perednego-podramnika) | ze zdroje: co na rámu je (kulové čepy, vzpěry, táhlo motoru, hřeben, tlakové potrubí), 4 šrouby nahrazované závitovými tyčemi, postup spuštění; **tvar, rozměry a body uchycení odhad** (lisované podélníky, zadní příčník, vidlice a konzoly silentbloků, příruby pod poduškami stabilizátoru) |
| `Sroub_pomocneho_ramu_PL/PP/ZL/ZP` (nové) | 1 | renaultbook | M12 a poloha odhad |
| `Vzpera_pomocneho_ramu_L/P` (nové) | 1 | renaultbook („subframe struts, upper bolts“) | existence ze zdroje, tvar a poloha odhad |
| `Konzola_tahla_motoru` (nové) | 1 | renaultbook („power unit support“) | vidlice pro zadní táhlo motoru (Pohon) na příčníku; poloha podle konce táhla Pohonu |
| `Tlumic_predni_*` | 3 | [TRW JGM1152T](https://spareto.com/products/trw-shock-absorber/jgm1152t): Ø 45, 350/503, pístnice 20; [renaultbook – stojka](https://www.renaultbook.ru/en/Logan/2/chassis/suspension/snyatie-i-ustanovka-stoyki-peredney-podveski) | délka stojky 460 (v rozsahu); záklon stojky není (bez zdroje) |
| `Vidlice_tlumice_*`, `Sroub_vidlice_tlumice_*_1/2` (nové) | 1 | renaultbook: šrouby na spodku tlumiče, polohu označit fixem | 2 šrouby podélně s maticí vzadu; M14/klíč 21 odhad |
| `Drzak_hadice_na_stojce_*` (nové) | 1 | renaultbook: šroub držáku brzdové hadice na stojce | poloha na stojce odhad |
| `Pistnice_predni_*` | 2 | TRW: Ø 20 | — |
| `Doraz_prachovka_*` (nové) | 1 | renaultbook (díly stojky) | tvar odhad |
| `Miska_pruziny_predni_*` | 1 | odhad | — |
| `Pruzina_predni_*` | 1 | [GSP 36000151](https://spareto.com/products/gsp-suspension-spring/36000151) pro **Sandero II** (OE 540100658R): 313 / Ø 155 / drát 12 | pro Logan II nepotvrzeno; v modelu stlačená na ~166 pod váhou auta (odhad), 4,5 závitu, uzavřené konce |
| `Horni_ulozeni_*` | 2 | `ROZHRANI.md` (Y ±0,561, horní Z 0,877) + renaultbook (matice krytu) | horní miska, pryžový silentblok, kryt, matice pístnice; rozměry odhad |
| `Lozisko_horni_opory_*` (nové) | 1 | odhad | — |
| `Tehlice_*` | 2 | renaultbook (ložisko v těhlici, otvor 72 podle ložiska) | litá: skříň ložiska, ucho do vidlice, oko kulového čepu se svěrným šroubem, otočná páka s okem koncovky, ucha držáku třmenu, otvor snímače ABS; tvar zjednodušený |
| `Sroub_kuloveho_cepu_*` (nové) | 1 | renaultbook: čep sevřený v těhlici, vypáčí se pákou | M10 odhad |
| `Lozisko_predni_*` | 3 | [VKBA 3637](https://shop.rolling.hu/catalog-item/SCHAEFFLER/passenger-cars-wheel-hub/18580): 37 × 72 × 37 ABS pro LOGAN MCV II 1.2 i LPG; [renaultbook – ložisko](https://www.renaultbook.ru/en/Logan/2/chassis/suspension/snyatie-i-ustanovka-perednego-kolesnogo-podshipnika) | postup lisování (trubky 36,5/50/65/70) v `poruchy` |
| `Pojistny_krouzek_loziska_*`, `Impulzni_krouzek_ABS_*` (nové) | 1 | renaultbook | rozměry odhad |
| `Naboj_predni_*` | 2 | renaultbook (náboj nalisovaný v ložisku) | — |
| `Priruba_naboje_*` | 3 | [tirewheelguide](https://tirewheelguide.com/sizes/dacia/logan/2014/): 4×100, M12×1,5, DIA 60,1 | nově 4 závitové otvory a středicí nákružek Ø59; čelo příruby \|y\| 0,7803 = vnitřní strana 6mm klobouku kotouče (Brzdy 0,7805–0,7865), nákružek prochází otvorem kotouče; tloušťka odhad |
| `Spodni_rameno_*` | 3 | [Delphi TC3920](https://spareto.com/products/delphi-track-control-arm/tc3920) (OE 545010294R …, Logan 2012–): **371 × 234 × 92**, plech; [FAG 821 1058 10](https://spareto.com/products/fag-track-control-arm/821-1058-10) stejná OE | obrys ze zdroje (měření 0 mm), prolisy zjednodušené; čep a silentbloky nalisované |
| `Silentblok_ramene_predni/zadni_*` | 2 | Delphi (rameno se silentbloky) | přední vodorovný (podélně), zadní svislý; rozměry odhad |
| `Sroub_ramene_predni/zadni_*` (nové) | 1 | renaultbook | M12 odhad |
| `Kulovy_cep_*` | 2 | Delphi (s kulovým čepem); [SASIC 7474018](https://spareto.com/products/sasic-track-control-arm/7474018) čep Ø 18 (starší OE) | čep jde měnit jen s ramenem |
| `Tycka_stabilizatoru_*` | 2 | tyčky Logan II 1.2 16V: 74–80 mm, nejčastěji 78, M8×1,25 (oscaro.com / piecesauto.fr – jen výsledky vyhledávače, stránky vrátily 403) | poloha na rameni odhad |
| `Stabilizator`, `Poduska_stabilizatoru_*` | 1 | poduška Logan OE 6001547140 vnitřní Ø 23 (SASIC/MAPCO, vyhledávač) | zda platí pro Logan II 1.2, neověřeno; trasa odhad – střed tyče snížen na z 0,195 pod úroveň výfuku |
| `Trmen_podusky_stabilizatoru_*` (nové) | 1 | odhad | 2 šrouby M8 |

## Řízení

| Díl | Úr. | Podle čeho | Co ověřeno / co je odhad |
| --- | --- | --- | --- |
| `Hreben_rizeni` | 3 | [Elstock 11-1882](https://spareto.com/products/elstock-steering-gear/11-1882) (JTEKT, OE 490011431R, Logan 2012–, LHD): délka 1011, hydraulický, 3,2 otáčky, vstup 11 / výstup 12 mm, otvory 12 mm, výška vstupního hřídele 85 | délka 1011 = mezi konci axiálních kloubů (měřeno přes `Spojovaci_tyc_*` ymax); poloha na příčníku (x −0,18, z 0,30) odhad |
| `Trubky_hrebene` (nové) | 1 | Elstock | zjednodušeno |
| `Pastorek_rizeni` | 2 | Elstock: vstupní hřídel 85 nad osou | sklon odhad |
| `Pripojka_tlakova_hreben`, `Pripojka_vratna_hreben` (nové) | 2 | Elstock: 11 / 12 mm | klíče odhad |
| `Prichytka_hrebene_L/P` + `Sroub_prichytky_hrebene_*` (nové šrouby) | 2 / 1 | Elstock (otvory 12), renaultbook | M10 odhad |
| `Spojovaci_tyc_*` | 3 | viz oddíl výše | — |
| `Kontramatice_tyce_*` (nové) | 3 | MOOG/FAG M14×1,5; renaultbook (kontramatice při výměně) | klíč 22 odhad |
| `Konec_tyce_*` | 2 | [FAG 840 1020 10](https://spareto.com/products/fag-tie-rod-end/840-1020-10) (OE 485202867R, Logan 2004–): kužel 12,2, M14×1,5 | délka a tvar odhad |
| `Kulovy_cep_koncovky_*` (nové) | 2 | FAG: kužel 12,2 | — |
| `Matice_cepu_koncovky_*` (nové) | 1 | odhad M10×1,25 | — |
| `Manzeta_hrebene_L/P` | 1 | renaultbook (měch se sundá před výměnou tyče) | skládaný měch se sponami; rozměry odhad |
| `Kardan_rizeni_dolni` + `Sroub_kardanu_rizeni` (nový) | 1 | renaultbook: šroub kardanu se povoluje před spuštěním rámu | rozměry odhad |
| `Mezihridel_rizeni` | 1 | horní konec = bod rozhraní | — |
| `Kardan_rizeni_horni` | 2 | `ROZHRANI.md` (−0,59; 0,32; 0,53) | — |
| `Pruchodka_mezihridele` (nové) | 1 | odhad | — |
| `Cerpadlo_posilovace` | 2 | TRW JPR1039 (OE 491101451R / 491108936R; Logan II / MCV II 1.2 16V i LPG): ZF, 100 bar, rozteč úchytů 80, sání 16 ([onlinecarparts](https://www.onlinecarparts.co.uk/trw-12856308.html), údaje z výsledků vyhledávače, stránka 403) | **poloha odhad**: na přední straně motoru nad alternátorem, řemenice v rovině řemene příslušenství |
| `Remenice_cerpadla_posilovace`, `Drzak_cerpadla_posilovace` (nové) | 1 | odhad (rozteč 80 ze zdroje) | — |
| `Nadobka_posilovace` | 1 | [příručka Dacia NU 993-8 s. 4.11](https://www.user-manual.dacia.com/sites/dacia/files/Sandero_2_-_993-8_FRA.pdf): nádobka „4 nebo 5“ podle motoru, MINI/MAXI za studena | **poloha odhad**; posunuta na (0,17; −0,50; 0,66) mimo svazek LPG |
| `Hadice_posilovace_sani` + 2 spony | 1 | sání 16 (TRW); spony kleštěmi Ms. 583 (renaultbook) | trasa odhad; nad pumpou vede přes horní větev řemene příslušenství (řemen z ≤ 0,627, hadice z ≈ 0,665) |
| `Hadice_posilovace_tlakova`, `Hadice_posilovace_vratna` + spona | 1 | renaultbook (tlakové potrubí na rámu) | trasy odhad, vedené mimo blok, řemen, alternátor, výfuk a hadice chlazení |

## Posunuté body rozhraní

| Bod | Staré | Nové | Proč / zdroj |
| --- | --- | --- | --- |
| Čerpadlo posilovače | (0,30; −0,30; 0,55) | střed (0,39; −0,237; 0,565), řemenice v rovině řemene y −0,270 | starý bod ležel v hlavě/krytu rozvodů motoru Pohonu a řemenice mimo rovinu řemene `Remen_prislusenstvi` (y −0,275…−0,265). Nová poloha je **odhad** (zdroj polohy jsem nenašel), jen bez kolize. **Pohon (MotorChlazeni)**: řemen příslušenství má obepínat řemenici čerpadla (dnes ji řeže). |
| Nádobka posilovače | (0,20; −0,55; 0,72) | (0,17; −0,50; 0,66) | kolidovala s `LPG_ECU` a `LPG_svazek_prepinac`; poloha dál odhad |

Ostatní body (středy kol, horní opory Y ±0,561 / Z 0,877, kloub sloupku (−0,59; 0,32; 0,53),
dosedací plocha kola |y| 0,7865) beze změny. Čelo příruby náboje je o tloušťku klobouku kotouče
(6 mm) uvnitř, |y| 0,7803 (mezera 0,2 mm proti koplanární kolizi).

## Kolize s ostatními systémy (proti `dacia-logan.blend`, BVH)

Záměrné dotyky (díl do dílu): `Konzola_tahla_motoru` × `Tahlo_motoru_zadni` (šroub táhla),
`Drzak_hadice_na_stojce_*` × `Brzdova_hadice_*` (hadice v držáku), `Tehlice_*` × `Snimac_ABS_*`
(snímač v otvoru těhlice), `Kardan_rizeni_horni` × `Sloupek_rizeni` (kloub sloupku),
`Remenice_cerpadla_posilovace` × `Remen_prislusenstvi` (řemen má jít přes řemenici).

Cizí díly, které je potřeba přesunout (hlásím vlastníkům):

- **Výfuk** (`Predni_trubka`, PrevodovkaVyfuk) prochází hřebenem řízení u x −0,2, z 0,29.
  Mezi horní plochou příčníku rámu (z 0,205) a spodkem hřebene (z 0,27) je mezera; výfuk má
  u x −0,15…−0,30 vést ve výšce ~0,24 (stabilizátor je v tom úseku snížen na z 0,195).
- **Lanka řazení** (`Lanko_razeni_1/2`, PrevodovkaVyfuk) vedou přes dolní kardan a mezihřídel
  řízení (x −0,2, y 0,22, z 0,39–0,42); posunout nad z 0,43 nebo k ose auta.
- **Svazek do kabiny** (`Svazek_do_kabiny`, RizeniMotoru) vede skrz levou stojku (pístnice,
  doraz, pružina) u x 0, y 0,56, z 0,78–0,82; obejít věž tlumiče.

Z L2 vyřešeno vlastní změnou: spodní rameno a přední silentblok už neřežou `Diferencial`,
stabilizátor a tyčky neřežou `Hadice_odvetrani_nadrze`, těhlice neřeže vnější klouby poloos,
hadice posilovače neřežou motor, alternátor ani hadice chlazení, příruba náboje nesedí
v kotouči.

## Co se nepodařilo zjistit (otevřené)

- Momenty utažení a rozměry šroubů přední nápravy a řízení Logan II (renaultbook je uvádí jen
  v obrázcích, ty jsem nečetl) – všechny šrouby jsou odhad.
- Poloha nádobky a čerpadla posilovače na motoru D4F (příručka ukazuje 2 provedení nádobky).
- Pružina přímo pro Logan II 1.2 (jen Sandero II), průměr stabilizátoru pro Logan II.
- Záklon a příklon stojky, sbíhavost (renaultbook má hodnoty jen v obrázcích).
- Přesný tvar výlisků ramene a rámu, horní opory (rozměry).
