# Podvozek (přední náprava, zadní náprava, brzdy, řízení, kola) – úroveň L2

Skript `scripts/Podvozek_L2.py` → `parts/Podvozek_L2.blend`, náhledy
`renders/Podvozek_L2.png` (celek zepředu zprava shora), `renders/Podvozek_L2_spodek.png`
(zespodu), `renders/Podvozek_L2_predni_roh.png` (pravý přední roh bez kola) a `renders/Podvozek_L2_zadni_buben.png` (levý zadní buben bez
bubnu a kola, pohled zvenku). Starší `Podvozek_L1` (`scripts/Podvozek_L1.py`) zůstává pro
srovnání. Stav k 2026-12-13.

Reference jsou v `reference/Podvozek.csv` (23 řádků = 46 měřených rozměrů, každý s URL nebo
výpočtem z URL). Měření: `mereni/Podvozek_L1/` (L1 proti stejným referencím) a
`mereni/Podvozek_L2/`.

| Systém | dílů L1 → L2 | dílů s referencí | na L2 | rozměrů OK před → po | průměr \|rozdíl\| před → po |
| --- | --- | --- | --- | --- | --- |
| Kola | 8 → 8 | 4 | 8 | 12/12 → 12/12 | 0,0 → 0,0 % |
| Přední náprava | 32 → 32 | 4 | 4 | 2/4 → 4/4 | 17,2 → 0,0 % |
| Zadní náprava | 17 → 23 | 4 | 4 | 0/4 → 4/4 | 30,6 → 0,0 % |
| Brzdy | 42 → 64 | 12 | 12 | 12/24 → 24/24 | 9,2 → 0,0 % |
| Řízení | 18 → 18 | 2 | 2 | 2/2 → 2/2 | 9,1 → 6,1 % |
| **Celkem** | 117 → 145 | 26 | 30 | 28/46 → 46/46 | 9,3 → 0,3 % |

Shoda „po“ je z velké části dána tím, že L2 je postavené podle těchto čísel; říká jen, že
model odpovídá katalogu. Na skutečném autě není změřené nic. Úroveň 2 mají jen díly, jejichž
rozměr potvrdil zdroj; poloha většiny dílů je odhad podle uspořádání platformy
Renault/Dacia (pseudo McPherson s trojúhelníkovým ramenem, vzadu deformovatelná náprava H).

**Každý díl má vlastnost `poruchy`** (Object Properties → Custom Properties): typické
závady a jak se projevují. **Díly pravé strany** (`…_PP`, `…_P`, `…_ZP`), pomocný rám a
zadní příčka mají navíc začátek „Po nehodě zkontrolovat …“: co prohlédnout po bočním nárazu (geometrie, ohnutá spojovací tyč, rameno, otočná páka,
stojka, ráfky, zadní rameno).

Barvy: každý systém má svou barvu (`common.SYSTEMS`). Navíc **žlutozelené** jsou pružiny,
**černé** pryž, destičky, obložení a kabely snímačů ABS, **oranžové** brzdové trubky,
**žluté** lanka ruční brzdy, **tmavě modré** hadice posilovače řízení, **modré** pružinky
v bubnu, **světle ocelové** pístnice, ložiska, páčka a rozpěrka, **šedé** disky kol,
**krémové** nádobky.

## Zjištěno ze zdrojů

- **Auto je kombi Logan MCV II**, ne sedan. Rozvor 2634 mm je stejný jako u sedanu (příručka Dacia s. 6.8),
  a proto podvozek zůstává beze změny. Předpokládám, že náprava, pružiny a brzdy jsou stejné jako u sedanu; ověřené to není.
- **Rozchod Loganu II 2014 (údaj pro sedan): vpředu 1493, vzadu 1476 mm**
  ([largus.fr, Logan II L52 1.2 16v 75, 2014](https://www.largus.fr/fiche-technique/Dacia/Logan/II+L52/2014/Berline+4+Portes/12+16v+75ch-1106475.html)).
  Příručka Dacia uvádí pro MCV i sedan 1497/1486; model drží 1493/1476 (rozdíl do 10 mm).
  Autoevolution uvádí 1496/1486 (rok 2012) – slabší zdroj, nepoužito.
- **Posilovač řízení je hydraulický** („Assistée hydraulique“, tamtéž), poloměr otáčení
  10,8 m. Model má čerpadlo na motoru, nádobku, 3 hadice a hřeben s hydraulickým válcem.
- **Rezervní kolo auto nemá.** Logan II 2014 má v základu sadu na opravu pneu, rezerva byla
  příplatková (largus.fr, tamtéž); u verzí na LPG zabírá místo rezervy toroidní nádrž
  ([largus.fr 2020: „Le réservoir de GPL prend la place de la roue de secours“](https://www.largus.fr/actualite-automobile/prix-de-la-gamme-dacia-gpl-10218397.html)
  – článek je o pozdějších Dacia GPL, pro tento vůz to sedí s `ROZHRANI.md`). Proto žádný
  objekt rezervy. V autě má být sada (lepidlo + kompresor), ne kolo.
- **Kola 185/65 R15 88T na ráfku 15×6 ET40, 4×100, středicí otvor 60,1, šrouby M12×1,5**
  ([tirewheelguide.com, Logan 2014](https://tirewheelguide.com/sizes/dacia/logan/2014/)),
  utahovací moment 105 Nm (Brembo, poznámka u kotouče).
- **Přední kotouč**: Brembo pro LOGAN II 1.2 (55 kW) od 10/12 uvádí tři možnosti –
  větraný **259 × 20,6** (výška 41, min. 17,7), větraný 258 × 22 (výška 44, u MCV LPG
  „od 06/2016“) a plný 259 × 12
  ([Brembo LOGAN II 1.2](https://www.bremboparts.com/europe/en/catalogue/dacia-logan-ii-1-2/000058614-1),
  [Brembo LOGAN MCV II 1.2 LPG](https://www.bremboparts.com/europe/en/catalogue/dacia-logan-mcv-ii-1-2-lpg/000059720-1)).
  Pro auto z 05/2014 model má **259 × 20,6 větraný**; destičky Teves 140 × 18 „do 04/2015“
  k tomu sedí. **Na autě ověřit změřením kotouče** (20,6 nebo 12 mm, větraný nebo plný).
  Tipovaných 238 × 12 je kotouč Loganu I.
- **Zadní buben 203 (vnitřní) / 234 (vnější) × 76, s ložiskem**
  ([Delphi BFR624, spareto](https://spareto.com/products/delphi-brake-drum/bfr624));
  čelisti 203 × 38 (Bosch) s páčkou ruční brzdy (Brembo). Ložisko zadního kola je
  součástí bubnu a v provedení s ABS i magnetický kroužek snímače – při výměně kupovat
  buben „s ABS“.
- **Přední tlumič** Ø 45, délka 350/503, pístnice 20, nahoře čep
  ([TRW JGM1152T](https://spareto.com/products/trw-shock-absorber/jgm1152t));
  **zadní** Ø 38, délka 362/607, pístnice 11, nahoře čep, dole oko
  ([TRW JGT1340T](https://spareto.com/products/trw-shock-absorber/jgt1340t)).
  Zadní pružina je na této nápravě **zvlášť** od tlumiče (largus: „ressorts hélicoïdaux“
  na nápravě H).
- **Vnitřní spojovací tyč (axiální kloub) 211 mm, M14×1,5**
  ([MOOG RE-AX-13417](https://spareto.com/products/moog-tie-rod-axle-joint/re-ax-13417));
  jiné značky uvádějí 193–211 podle toho, jak měří.
- Hadice brzd: přední 476 mm, zadní 330 mm (Brembo, LOGAN II 1.2).
- Světlá výška 155 mm, pohotovostní hmotnost 1049 kg (largus.fr) – patří celku, neměřeno.

Nenalezeno: rozměry pružin pro Logan II 1.2 (katalogy uváděly jen Logan I), délka hřebene,
poloha jednotky ABS, délky lanek ruční brzdy, hodnoty geometrie (sbíhavost, odklon,
záklon) – ty jsou v dílenské příručce / TechInfo, kterou jsem nenašel volně.

## Kola (8 objektů)

| Díl | Úroveň | Podle čeho | Odchylka před → po | Co chybí |
| --- | --- | --- | --- | --- |
| Pneu ×4 (`Pneu_PL` …) | L2 | 185/65 R15 88T (rozměr vozu), střed = ½ rozchodu 1493/1476 (largus.fr) | cy, dz, dy 0 → 0 mm | dezén, nápisy; **nově profil** (bok, rameno) místo válce |
| Ocelový disk ×4 (`Disk_kola_PL` …) | L2 | 15×6 ET40, 4×100, DIA 60,1, M12×1,5 (tirewheelguide) | (dosedací plocha přes kotouč/buben) | **nově ráfek s prolisovaným středem** (místo pro třmen), 4 otvory pro šrouby, 6 větracích oken (počet a tvar oken odhad), ventilek a šrouby chybí |

## Přední náprava (32 objektů)

| Díl | Úroveň | Podle čeho | Odchylka před → po | Co chybí |
| --- | --- | --- | --- | --- |
| Tlumič (pouzdro stojky) ×2 | L2 | Ø 45, délka 350–503 (TRW JGM1152T) | Ø +11 → 0 mm | délka stojky v modelu 464 mm (v rozsahu); záklon stojky není |
| Pístnice ×2 | L2 | Ø 20 (TRW) | Ø +2 → 0 mm | doraz, prachovka |
| Pružina ×2 | L1 | odhad: Ø ~150, drát ~12 | — | **rozměry bez zdroje**; nově šroubovice místo válce |
| Miska pružiny, horní opora ×2 | L1 | odhad | — | ložisko horní opory, matice |
| Těhlice ×2 | L1 | odhad | — | **nově tvar**: skříň ložiska, svorka stojky, oko čepu, otočná páka dozadu; ucha třmenu jen naznačená |
| Ložisko, náboj, příruba ×2 | L1 | 4×100 (tirewheelguide) | — | rozměr ložiska 37×72×37 odhad |
| Spodní rameno ×2 | L1 | largus: trojúhelníkové rameno | — | **nově trojúhelníková deska** místo tyče; výlisek, tvar odhad |
| Silentbloky ramene ×4, kulový čep ×2 | L1 | odhad | — | — |
| **Pomocný rám** (`Pomocny_ram`) | L1 | odhad | — | **nově rám**: zadní příčník, 2 podélné nosníky, 4 věže šroubů; rozměry a body uchycení bez zdroje |
| Stabilizátor, tyčky ×2, podušky ×2 | L1 | odhad | — | průměr tyče a trasa bez zdroje; zda má 1.2 vůbec přední stabilizátor, neověřeno |

## Zadní náprava (23 objektů)

| Díl | Úroveň | Podle čeho | Odchylka před → po | Co chybí |
| --- | --- | --- | --- | --- |
| Tlumič + pístnice ×2 | L2 | Ø 38, pístnice 11, délka 362–607, nahoře čep, dole oko (TRW JGT1340T) | Ø +6 → 0, pístnice +5 → 0 mm | délka oko–čep v modelu 492 mm (v rozsahu); sklon tlumiče podélně neznámý |
| Pružina ×2 | L1 | largus: vinutá pružina na nápravě H | — | **rozměry bez zdroje** (Ø ~120 odhad); nově šroubovice zvlášť od tlumiče |
| Spodní a horní sedlo pružiny ×2+2 | L1 | odhad | — | horní sedlo nové |
| Zkrutná příčka | L1 | largus | — | profil V a poloha odhad; posunuta na x −2,52, aby nekolidovala s nádrží (x do −2,45) |
| Podélné rameno, silentblok, kronštejn ×2 | L1 | odhad | — | výlisek ramene |
| Příruba ramene, držák tlumiče ×2 (nové) | L1 | odhad | — | — |
| Čep kola ×2 | L1 | Delphi: ložisko v bubnu | — | matice |

## Brzdy (64 objektů)

| Díl | Úroveň | Podle čeho | Odchylka před → po | Co chybí |
| --- | --- | --- | --- | --- |
| Přední kotouč ×2 | L2 | 259 × 20,6, výška 41, min. 17,7, větraný (Brembo 09.5802.21) | Ø −19 → 0, výška −11 → 0 mm | **nově 30 žeber** mezi třecími mezikružími; varianta na autě ověřit |
| Destičky ×4 | L2 | 140 × 18, Teves, bez indikátoru (Brembo P 68 059) | tl. −3 → 0 mm | — |
| Třmen, držák ×2 | L1 | ATE, 1 píst 48 mm (Brembo F 68 146) | — | vodicí čepy; poloha za osou odhad |
| Přední hadice ×2 | L1 | délka 476 (Brembo T 68 091) | — | trasa odhad |
| Zadní buben ×2 | L2 | 203/234 × 76 s ložiskem (Delphi BFR624) | výška −16 → 0, Ø −4 → 0 mm | **nově tvar** (třecí válec, čelo, náboj ložiska) |
| Čelisti ×4 | L2 | 203 × 38 Bosch (Brembo S 68 525) | šířka +2 → 0 mm | **nově oblouky vpředu a vzadu se žebrem** (váleček nahoře, opěra dole) |
| Kolový váleček, štít ×2 | L1 | Brembo: píst 19,05 nebo 20,6 | — | který průměr je na autě, neznámo |
| **Páčka ruční brzdy, rozpěrka se samostavěčem, 2 vratné a 2 přídržné pružiny, opěra, konec lanka** (vše ×2, nové) | L1 | Brembo: čelisti s páčkou; uspořádání obvyklé u Bosch | — | rozměry odhad; přesný typ samostavěče (ozubený segment) neověřen |
| Posilovač | L1 | `ROZHRANI.md`: střed a Ø 230 | — | hloubka odhad |
| Hlavní válec, nádobka | L1 | odhad | — | délka; Brembo C 68 036 uvádí Ø 15,87 (nejasné, nepoužito) |
| **Jednotka ABS** | L1 | odhad | — | **poloha bez zdroje** (vlevo pod hlavním válcem) – ověřit pohledem do motorového prostoru |
| Snímače ABS ×4 + kabely ×4 (kabely nové) | L1 | Delphi: kroužek ABS v bubnu | — | přesná poloha snímačů |
| Trubky: HV→ABS ×2, ABS→kola ×4, po ramenech ×2 (nové) | L1 | dělení do kříže (obvyklé) | — | trasy odhad |
| Zadní hadice ×2 | L1 | délka 330 (Brembo T 68 060) | — | trasa odhad |
| Primární lanko, vyrovnávač, 2 lanka ruční brzdy | L1 | odhad | — | délky lanek bez zdroje; páka (Karoserie) neumístěná – začátek lanka (−1,30; 0; 0,30) odhad |

### Jak funguje ruční brzda v bubnu (náhled `Podvozek_L2_zadni_buben.png`)

Lanko táhne za dolní oko páčky na zadní čelisti. Páčka se otočí, přes rozpěrku tlačí přední
čelist a sama tlačí zadní čelist k bubnu. Rozpěrka zároveň nese samostavěč, který čelisti
dostavuje, jak se obložení opotřebí. Co se nejčastěji zasekne: lanko v bovdenu (u ramene a
ve štítu), čep páčky, samostavěč; pak prasklé vratné pružiny a mastné obložení od
tekoucího válečku. Rychlý test: počet zubů páky, než auto drží na kopci.

## Řízení (18 objektů)

| Díl | Úroveň | Podle čeho | Odchylka před → po | Co chybí |
| --- | --- | --- | --- | --- |
| Spojovací tyč (axiální kloub) ×2 | L2 | 211 mm, M14×1,5 (MOOG RE-AX-13417) | −19 → +13 mm (obálka měří i kulový kloub) | — |
| Koncovka tyče ×2 | L1 | odhad | — | délka koncovky |
| Hřeben s hydraulickým válcem | L1 | largus: hydraulický posilovač | — | délka skříně, zdvih, převod |
| Pastorek s rozvaděčem, příchytky ×2, měchy ×2 | L1 | odhad | — | — |
| Mezihřídel, dolní a horní kloub | L1 | odhad; horní konec u přepážky (−0,58; 0,32; 0,53) | — | průchodka přepážkou (Karoserie) |
| Čerpadlo posilovače | L1 | `ROZHRANI.md` (0,30; −0,30; 0,55) | — | nově s řemenicí; pohon řemenem patří Pohonu |
| Nádobka, hadice sací, tlaková, vratná | L1 | odhad | — | poloha nádobky a trasy hadic bez zdroje; chladicí smyčka neověřena |

## Bez reference

Díly bez řádku v `reference/Podvozek.csv` (rozměr i poloha odhad):

- pružiny vpředu i vzadu (průměr, drát, délka);
- pomocný rám, spodní rameno, těhlice, ložisko, stabilizátor (průměr i existence u 1.2);
- zadní příčka, ramena, silentbloky, poloha uchycení;
- posilovač brzd (jen hloubka; průměr je z rozhraní), hlavní válec, nádobka, **jednotka ABS
  (poloha)**, snímače ABS;
- hřeben (délka, převod), koncovky tyčí, mezihřídel, čerpadlo, nádobka a hadice
  posilovače;
- lanka ruční brzdy, mechanismus v bubnu (rozměry páčky a rozpěrky);
- hadice brzd: délky známé (476, 330), ale model měří obálku, ne délku.

## Rozhraní a kolize (proti `L0_hruby`, jiné skupiny zatím L1/L2 nemají)

- **Výfuk × pomocný rám**: trasa výfuku L0 vede pod motorem ve výšce z ≈ 0,18 skrz zadní
  příčník pomocného rámu (x −0,29…−0,20, z 0,165–0,215). Pohon musí vést výfuk nad
  příčníkem (z > 0,22) nebo se domluvit na poloze rámu.
- **Benzinová nádrž**: `ROZHRANI.md` x −2,45…−1,70, L0 blok má jen −2,28…−1,83. Příčka
  zadní nápravy končí na x −2,46; pravá zadní brzdová trubka vede napříč pod nádrží na
  x −2,42, z 0,195 (nádrž v L0 začíná z 0,21). Lanka ruční brzdy jdou vně nádrže (|y| > 0,43).
- **Čerpadlo posilovače** leží uvnitř bloku motoru L0 – to je dané rozhraním (bod na motoru).
- **Hadice posilovače** vedou za motorem a převodovkou (x < 0,07) nad poloosami (z ≥ 0,36).
- **Mezihřídel** končí u přepážky v (−0,58; 0,32; 0,53), pod posilovačem (spodní okraj
  z 0,605). Sloupek a volant = Karoserie.
- **Páka ruční brzdy** (Karoserie/Interiér) zatím není; primární lanko začíná v (−1,30; 0; 0,30).
- Středy kol, rozchody, poloha posilovače a čerpadla jsou podle `ROZHRANI.md`, beze změny.

## Co dodělat na L3

1. Změřit na autě: tloušťku a typ předního kotouče (20,6 větraný / 12 plný / 22), průměr
   pístu zadního válečku (štítek), polohu jednotky ABS a nádobky posilovače.
2. Geometrie: protokol z měření (sbíhavost, odklon, záklon vpravo vs. vlevo).
3. Pružiny vpředu a vzadu podle katalogu s rozměry (OE 54010…/55020… pro L52).
4. Tvar výlisků: spodní rameno, těhlice, pomocný rám, zadní náprava; záklon stojky.
5. Třmen s vodicími čepy, šrouby kol, ventilek, matice nábojů; samostavěč v detailu.

## Zdroje

| Zdroj | Co z něj | Ověřeno |
| --- | --- | --- |
| [largus.fr – Logan II L52 1.2 16v 75, 2014](https://www.largus.fr/fiche-technique/Dacia/Logan/II+L52/2014/Berline+4+Portes/12+16v+75ch-1106475.html) | rozchod 1493/1476, hydraulický posilovač, poloměr otáčení 10,8 m, typ náprav, sada místo rezervy, světlá výška 155 | 2026-12-13 |
| [largus.fr – gamme Dacia GPL](https://www.largus.fr/actualite-automobile/prix-de-la-gamme-dacia-gpl-10218397.html) | nádrž LPG místo rezervy (článek 2020) | 2026-12-13 |
| [tirewheelguide.com – Logan 2014](https://tirewheelguide.com/sizes/dacia/logan/2014/) | 185/65R15 88T na 15×6 ET40, 4×100, DIA 60,1, M12×1,5 | 2026-12-13 |
| [Brembo – LOGAN II 1.2 (55 kW)](https://www.bremboparts.com/europe/en/catalogue/dacia-logan-ii-1-2/000058614-1) | kotouče 259×20,6 / 258×22 / 259×12, čelisti 203, hadice 476/330, třmen ATE 48 | 2026-12-13 |
| [Brembo – LOGAN II 1.2 (54 kW)](https://www.bremboparts.com/europe/en/catalogue/dacia-logan-ii-1-2/000114211-1) | čelisti 203 × 38 Bosch s páčkou, válečky 19,05/20,6 | 2026-12-13 |
| [Brembo – LOGAN MCV II 1.2 LPG](https://www.bremboparts.com/europe/en/catalogue/dacia-logan-mcv-ii-1-2-lpg/000059720-1) | destičky 140 × 18 do 04/2015, 258 × 22 od 06/2016 | 2026-12-13 |
| [spareto – Delphi BFR624](https://spareto.com/products/delphi-brake-drum/bfr624) | buben 203/234 × 76 s ložiskem | 2026-12-13 |
| [spareto – TRW JGM1152T](https://spareto.com/products/trw-shock-absorber/jgm1152t) | přední tlumič Ø 45, 350/503, pístnice 20 | 2026-12-13 |
| [spareto – TRW JGT1340T](https://spareto.com/products/trw-shock-absorber/jgt1340t) | zadní tlumič Ø 38, 362/607, pístnice 11, čep/oko | 2026-12-13 |
| [spareto – MOOG RE-AX-13417](https://spareto.com/products/moog-tie-rod-axle-joint/re-ax-13417) | axiální kloub 211 mm, M14×1,5, Logan od 2012 (motor stránka neuvádí) | 2026-12-13 |
| [Lada 2112 – stav/Podvozek.md](https://github.com/sianovd/lada-2112-model/blob/main/stav/Podvozek.md) | postup a uspořádání skriptů | 2026-12-13 |
