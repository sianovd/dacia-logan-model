# L3 KaroserieSkla – karoserie a skla (Logan MCV II K8/K52, 2013–2016 před faceliftem)

Skript `scripts/KaroserieSkla_L3.py` → `parts/KaroserieSkla_L3.blend` (kolekce Karoserie, Skla),
reference `reference/L3_KaroserieSkla.csv`, měření `mereni/L3_KaroserieSkla/` (32/32 OK),
náhledy `renders/KaroserieSkla_L3*.png` (celek, bok, zadek_34, predek, shora, spodek, torpedo, prepazka, dvere, kufr).

## Počty objektů a úrovně (L2 → L3)

| Systém | před (Karoserie_L2.py) | po (L3) |
| --- | --- | --- |
| Karoserie | 56 (9× 2, 47× 1) | 105 (6× 3, 48× 2, 51× 1) |
| Skla | 15 (3× 2, 12× 1) | 17 (11× 2, 6× 1) |

Úroveň 3 = opravářský detail + klíčová poloha ze zdroje; 2 = rozměr/poloha ze zdroje; 1 = odhad.
Zdroj každého dílu je ve vlastnosti `source`, závady v `poruchy`.

## Zdroje

- Příručka Dacia (Sandero_2_-_993-8_FRA.pdf, s. 6.8, Logan MCV): délka 4494, převisy 818/1042, rozvor 2634,
  šířka se zrcátky 1994, výška 1519 / 1550 s nosiči.
- Bokorys Logan MCV II (getoutlines 24254 / the-blueprints 58097), měřítko z rozvoru: 1053 px = 2634 mm
  (2,50 mm/px), země y 621, střed kol px 413/1466. Z něj: linie dveří, sloupky, sklo, kapota, nárazníky,
  pátá dveře, svítilny. Přesnost odhadem ±30–40 mm (výkres není fotka skutečného auta).
- renaultbook.ru (Logan II/MCV II): tabulka spár (kapota/mřížka 19, kapota/blatník 3,5, dveře 4, dveře/střecha
  17,5, pátá dveře/nárazník 6, spojler/střecha 5, svítilna/bočnice 1,3, dvířka nádrže 3,5), stránky kapoty,
  dveří a páté dveře (konektory v páté dveři, omezovač dveří, manžeta svazku), utahovací moment zámku kapoty 21 Nm.
- cars-data.com: výška ložné hrany 600 mm.
- Stěrače: 560/510 (wiperblades.co.uk), zadní 290 (Bosch H840, halfords).
- Polohy prostupů a úchytů z hotových dílů ostatních balíků (`parts/*_L3.blend`, 2026-12-13).

## Díly

### Kostra, podlaha, tunel (úroveň 1, poloha z ROZHRANI.md)
- **Podlaha_predni** (Z 0,22), **Podlaha_zadni** (schod X −1,80, spodek zvýšené podlahy Z 0,445), **Podlaha_kufru**
  (Z 0,50), **Tunel** (Y ±0,15, strop Z 0,40). Ověřeno: rozhraní. Odhad: tvar a tloušťky.
  Nově otvory: v tunelu řadicí páka (X −1,13..−0,93) a páka + lanka ruční brzdy (X −1,86..−1,38, Y ±0,11);
  ve schodu průchodky lanek ruční brzdy (Y ±0,137, Z 0,353) a svazku palivového čerpadla (Y 0,60, Z 0,335);
  v zadní podlaze otvor nad palivovým čerpadlem (Poklop_cerpadla, X −2,05, Y 0,15). Výfuk vede tunelem pod Z 0,31.
- **Zatky_podlahy**, **Zatka_jamky_rezervy** – odtokové zátky (voda od kol na koberec); polohy odhad.
- **Jamka_rezervy** – střed (−3,20; 0) z ROZHRANI.md, Ø 0,72, dno Z 0,215. Nově 4 otvory pro šrouby pásu nádrže LPG
  a otvor průchodky LPG vedení (X −3,29..−3,12, Y ±0,11) podle PalivoLPG_L3. Rozměr jamky odhad z pneu 185/65 R15.
- **Podelnik_predni_L/P** – Y 0,47..0,56, Z 0,39..0,49; za kolem nově klesá pod podlahu (Z 0,14..0,22), aby
  neprocházel podlahou a brzdovým potrubím. Průřez odhad.
- **Prah_L/P** (úroveň 2) – spodní hrana Z 0,268 z bokorysu.

### Přední část
- **Predni_celo** (1) – rám chladiče přestavěn: horní příčka jen mezi světlomety (Y ±0,375), spodní příčka
  Z 0,20..0,24 (na ní dolní silentbloky chladiče), boční sloupky Y ±0,33 vedle komor chladiče, nosiče světlometů
  pod nimi (Z 0,615..0,635), výřez pro sací šnorchl (Y −0,11) a pro odvzdušňovací hadici chladiče (Y −0,33).
  Tvar odhad, rozhraní z MotorChlazeni_L3/PalivoLPG_L3.
- **Otvory světlometů** (obrys z bokorysu X 0,35..0,72, Z 0,685..0,88, Y 0,385..0,855) vyříznuty z vnitřních
  blatníků; čelo už do prostoru světlometu nezasahuje.
- **Vnitrni_blatnik_L/P** (1) – nově skutečný podběh: oblouk r 0,41 kolem středu kola (Y 0,585..0,80), vnitřní
  stěna Y 0,585 od podélníku k oblouku, horní podélník blatníku (Y 0,68..0,75, Z 0,78..0,84); otvor pro věž tlumiče
  a vzpěru (r 0,107). Tvar odhad kolem vzpěry (PredniNaprava_L3) a pneu.
- **Vez_tlumice_predni_L/P** (2) – mísa r 0,115 kolem pružiny, horní deska Z 0,879..0,887 na horní opěře
  (Y ±0,561, PredniNaprava_L3 Horni_ulozeni, ROZHRANI.md), otvor pro pístnici a 3 svorníky.
- **Kapota** (3) – profil z bokorysu (přední hrana X 0,70 / Z 0,88, zadní X −0,10 / Z 1,03), spáry renaultbook;
  **Zamek_kapoty** (2, 21 Nm), **Pant_kapoty_L/P** (1), **Tesneni_kapoty** (2).
- **Blatnik_predni_L/P**, **Lem_blatniku_L/P** (2) – obrys z bokorysu, zadní hrana u dveří −0,411.
- **Naraznik_predni** (2) – Z 0,212..0,68 z bokorysu; kulaté otvory mlhovek (Y ±0,66, Z 0,31, r 50 mm, hloubka
  pokrývá X 0,57..0,67 mlhovek InterierSvetla); dolní vstup vzduchu.
- **Mrizka_chladice** (2) – Y ±0,37 mezi světlomety.

### Přepážka, vodní kanál (důležité pro vlhkou poruchu)
- **Stena_motoroveho_prostoru** (1) – čelo X −0,58 (ROZHRANI.md), svislá část Z 0,52..0,85, šikmá horní část
  k vodnímu kanálu (X −0,30, Z 0,875), šikmá podlahová část. Otvory: hlavní svazek (Prochodka_prepazky
  RizeniMotoru_L3 – nově Y 0,64 Z 0,75, r 34 mm), lanko spojky (Y 0,45 Z 0,62), svazek k přepínači LPG
  (LPG_pruchodka_prepazky PalivoLPG, Y −0,27 Z 0,61), hadice topení, sloupek řízení, lanko kapoty, posilovač
  brzd + 4 svorníky.
- **Prepazka_pruchodka_sloupku** (2), **Prepazka_pruchodka_topeni** (2, nově mezi oběma hadicemi topení
  MotorChlazeni_L3, Y −0,075 Z 0,59), **Prepazka_pruchodka_kapoty** (1, odhad). Vlastní průchodka LPG
  odstraněna – PalivoLPG ji má jako svůj díl.
- **Torpedo_vodni_kanal** (2) – X −0,10..−0,30, dno Z 0,875 klesá k oběma koncům, kryt pod sklem k (−0,215; 1,035),
  sání topení vpravo. **Odtok_torpeda_L/P** (1) – trubky dolů k (−0,36; ±0,76; 0,55); místo odtoku odhad.
  **Sani_vzduchu_topeni** (1), **Mrizka_torpeda** (2).

### Bok, dveře, střecha
- **Dvere_predni_L/P**, **Dvere_zadni_L/P** (3) – linie z bokorysu: přední hrana −0,415, B-sloupek −1,46,
  zadní hrana −2,504 kolem podběhu; spáry 4/5/17,5 mm (renaultbook); šířka ±0,866 (auto-data 1733).
- **Klika_dveri_*** (2) – přední (−1,336; 0,87), zadní (−2,261; 0,908) z bokorysu.
- **Panty_dveri_*** (1, Z 0,53 a 0,86 odhad), **Omezovac_dveri_*** (1, renaultbook: šroub na A/B-sloupku),
  **Zamek_dveri_***, **Odtoky_dveri_***, **Manzeta_svazku_dveri_*** (1), **Tesneni_dveri_*** (2).
- **Sloupek_A/B/C/D_L/P**, **Ram_strechy_L/P** (2) – z bokorysu.
- **Strecha** (2) – X −1,00..−3,075, Z max 1,519 (příručka). **Stresni_nosic_L/P** (2) – Y ±0,52, horní hrana
  1,550 (příručka). **Patky_nosice_L/P** (1) – počet a polohy patek odhad.
- **Bocnice_zadni_L/P** (2) – obrys z bokorysu, výřez svítilny Z 0,811..1,158 za X ≈ −3,27..−3,33, linie
  nárazníku 0,655. **Podbeh_zadni_vnitrni_L/P** (1) – vpravo průchod pro plnicí trubku benzínu a LPG.
- **Miska_plniciho_hrdla** (1, nový) – miska za dvířky nádrže vpravo vzadu, otvory pro hrdlo benzínu a plnicí
  ventil LPG; hloubka odhad. **Dvirka_nadrze** (2).
- **Zrcatko_L/P** (2) – (−0,63; 1,085) z bokorysu, vnější okraj ±1,004 (příručka 997, tolerance 10).
- **Uchyceni_tlumice_zadni_L/P** (2, nový) – věžička r 0,04 z podlahy kufru, horní deska Z 0,687..0,699 pod
  maticí tlumiče (ZadekBrzdyKola_L3: X −2,709, Y ±0,60, Z 0,70). Tvar a kryt v kufru odhad.

### Zadní část
- **Vyklopne_dvere** (3) – panty na zadní hraně střechy (X −3,09, Z 1,468), spojler (spára 5 mm), sklo
  Z 1,059..1,423 skloněné ~41°, spodní svislá část X −3,625 až k Z 0,606 (ložná hrana 600 + spára 6 mm).
  Otvory: 2 svítilny SPZ v horní stěně prohlubně SPZ (Y ±0,14), třetí brzdové v odtokové hraně spojleru
  (X −3,24, Z 1,445). **Madlo_vyklopnych_dveri** (1), **Zamek_vyklopnych_dveri** (2), **Plynova_vzpera_L/P** (1,
  nově od D-sloupku nad roletou kufru), **Panty_vyklopnych_dveri** (2), **Pruchodka_svazku_vyklopnych_dveri**,
  **Tesneni_vyklopnych_dveri**, **Odtoky_vyklopnych_dveri** (1).
- **Zatezova_hrana** (2) – horní hrana Z 0,600 (cars-data). **Zadni_celo** (1).
- **Naraznik_zadni** (2) – horní hrana 0,600 uprostřed, 0,655 u svítilen; spodní hrana z bokorysu 0,346,
  model sahá na 0,316 (spodní lem) – neověřeno.

### Skla
- **Sklo_celni** (2) – spodní hrana (−0,215; 1,040), horní (−1,005; 1,450) z bokorysu. Rozměr skla nenalezen.
- **Sklo_zadni**, **Sklo_dveri_***, **Sklo_bocni_zadni_L/P** (2) – z bokorysu.
- **Stirka_ridic** 560, **Stirka_spolujezdec** 510, **Stirka_zadni** 290 (2). **Rameno_sterace_*** (1),
  **Motorek_steracu_predni** (1, nový, (−0,20; 0,30; 0,92) ve vodním kanálu), **Tahla_steracu** (1, nový),
  **Motorek_sterace_zadniho** (1). Směr parkování a strana motorku neověřeny.

## Posunuté body rozhraní (staré → nové, zdroj)

| Bod | L2 | L3 | Zdroj |
| --- | --- | --- | --- |
| Čelo přepážky | X −0,58 | beze změny | ROZHRANI.md |
| Spodní hrana čelního skla | X −0,70 | X −0,215, Z 1,040 | bokorys |
| Horní hrana čelního skla / rám | X −1,465 | X −1,005, Z 1,450 | bokorys |
| Přední hrana předních dveří | X −0,705 | X −0,415 | bokorys |
| B-sloupek (spára dveří) | X −1,71 | X −1,46 | bokorys |
| Konec střechy / panty páté dveře | (−3,46; 1,465) | (−3,09; 1,468) | bokorys |
| Ložná hrana | Z 0,64 | Z 0,600 (pátá dveře 0,606) | cars-data |
| Vodní kanál | – | X −0,10..−0,30, dno Z 0,875 | odhad podle skla a kapoty |
| Kapota zadní hrana / spodek | – | X −0,10, Z 1,03; spodek nad Z 0,87 u X 0,10..0,42 zachován | bokorys, ROZHRANI.md |
| Otvor světlometu | – | X 0,35..0,72, Z 0,685..0,88, Y 0,385..0,855 | bokorys |
| Otvor zadní svítilny | – | Z 0,811..1,158, X ≥ −3,33 | bokorys |
| Třetí brzdové světlo | – | výřez ve spojleru (−3,24; 0; 1,445) | bokorys (spojler) |
| Zrcátko | – | (−0,63; ±1,004; 1,085) | bokorys, příručka |
| Kliky dveří | – | přední (−1,336; 0,87), zadní (−2,261; 0,908) | bokorys |
| Panty dveří | – | Z 0,53 a 0,86 | odhad |
| Hlavní průchodka svazku v přepážce | (−0,58; 0,53; 0,81) | (−0,58; 0,64; 0,75) | RizeniMotoru_L3 |
| Průchodka svazku LPG v přepážce | – | (−0,58; −0,27; 0,61) | PalivoLPG_L3 |
| Průchodka hadic topení | – | (−0,58; −0,075; 0,59) | MotorChlazeni_L3 |
| Horní uchycení zadního tlumiče | – | (−2,709; ±0,60; 0,70) | ZadekBrzdyKola_L3 |
| Vnitřní stěna podběhu vpředu | Y ±0,665 (deska) | Y ±0,585, oblouk r 0,41 | odhad kolem vzpěry a pneu |

## Zbývající kolize (nejsou moje, k nahlášení)

- Osvetleni: světlomety sahají pod horní hranu nárazníku (Z 0,645; bokorys 0,685); zadní svítilny Z 0,66..1,065 a
  X až −3,559 (bokorys Z 0,81..1,16, přední hrana −3,33) prorážejí bočnice; mlhovka zadní v bočnici;
  osvětlení SPZ je jeden díl přes Y ±0,165 (otvory jen Y ±0,115..0,165); opakovače směrovek leží přes spáru
  blatník/dveře −0,415 (přesunout na blatník, X ≈ −0,30).
- Interier: pedálový blok a plynový pedál zasahují do přepážky (X > −0,595); obložení kufru přes věžičky
  zadních tlumičů; palubní deska má sahat k novému spodku skla −0,215; sedadla za B-sloupkem −1,46.
- PalivoLPG: vedení multiventilu jde svisle u X −2,95, Y −0,26 přes okraj jamky – vést přes průchodku v podlaze.
- Kontakt záměrný (přišroubováno): kostřicí body, patka a držák baterie na podélníku; držák reduktoru LPG na věži.

## Otevřené otázky (rozhodne jen fotka skutečného auta)

Směr parkování stěračů a strana motorku; místo odtoku vodního kanálu; poloha svítilen SPZ; zadní mlhovka;
výšky pantů dveří; počet a polohy patek nosičů; kudy jde svazek LPG přepážkou; poloha průchodky topení.
