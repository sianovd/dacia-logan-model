# L3 PrevodovkaVyfuk – spojka, převodovka, poloosy a výfuk (systémy Spojka_Prevodovka, Vyfuk)

Skript `scripts/PrevodovkaVyfuk_L3.py` → `parts/PrevodovkaVyfuk_L3.blend` (kolekce
`Spojka_Prevodovka` a `Vyfuk`), náhledy `renders/PrevodovkaVyfuk_L3*.png` (celek, `_spodek`,
`_prevodovka`, `_prevodovka_zezadu`, `_spojka`, `_katalyzator`, `_poloosy`, `_koncovy_tlumic`).
Reference `reference/L3_PrevodovkaVyfuk.csv`, měření `mereni/L3_PrevodovkaVyfuk/`
(`SOUHRN.md`, `porovnani.csv`), kontrola kolizí `mereni/L3_PrevodovkaVyfuk/kolize.py`
s výsledkem v `kolize.txt`. Stav k 2026-12-13.

**Hlavní zdroje:** renaultbook.ru (Logan 2 – výfuk, svody D4F, převodovka JH, spojka, poloosy),
katalogy dílů (AS 30226 / OE 200288788R katalyzátor 790 mm; Walker 24549 / OE 200104223R
zadní díl 1400 mm; Linex 10.44.04 / OE 349017122R lanka řazení 1004/941 mm; lanko spojky
OE 8200215961 1133 mm; LuK 618 3086 34, Blue Print ADR163024 – lamela 180 mm, 26 drážek).
Odkazy jsou v tagu `source` každého dílu.

**Úrovně:** L3 jen tam, kde je namodelovaný detail pro opravu a zároveň má klíčový rozměr nebo
poloha zdroj: `Vyfukove_svody`, `Vyfuk_spona_predni`, `Vyfuk_spona_zadni`. L2 = rozměr nebo
poloha ze zdroje, ale detail nebo tvar odhad. Všechno ostatní L1: detail pro opravu
(šrouby, zátky, manžety, objímky, závěsy) je namodelovaný, ale tvar a poloha jsou odhad.

## Počty

| Systém | před (L2) | po (L3) | úrovně po |
| --- | --- | --- | --- |
| Spojka_Prevodovka | 16 (L1 15, L2 1) | 35 | L1 31, L2 4 |
| Vyfuk | 13 (L1 12, L2 1) | 23 | L1 11, L2 9, L3 3 |

Měření: 14 rozměrů s referencí, 14 OK, průměrná odchylka 0,8 %. Model je postavený podle
stejných čísel, takže „OK“ znamená shodu se zdrojem nebo s rozhraním, ne nezávislé ověření.

Kontroly ve skriptu (výpis `PV ...`): katalyzátorový díl po trase 790 mm (zdroj 790), zadní díl
od spony po konec koncovky 1400 mm (zdroj 1400), lanko spojky 932 mm (zdroj 1133), lanka řazení
1274 mm (zdroj 1004/941), nejnižší bod balíku Z 0,167 m (světlá výška auta 0,155 m).

## Spojka_Prevodovka

**Prevodovka_JH3** – L1. Typ JH3 ověřený: katalog pro D4F 732 uvádí kritérium JH3, renaultbook
uvádí pro Logan 2 JH1/JH3/JR5. Tvar skříně (obal vstupní a sekundární hřídele, skříň
diferenciálu, žebra) je odhad podle fotek dílu, rozměry z fotek neodvozené. Neznámé: skutečný obrys skříně a poloha snímače rychlosti (viz kolize).

**Skrin_spojky** – L1. Zvon u setrvačníku, 6 ok pro šrouby. Průměr odhad (podle lamely 180 mm
a přítlačného talíře), přední horní roh skosený kvůli snímači PMH (RizeniMotoru), dole otevřený
pro spodní kryt setrvačníku (Motor).

**Prevodovka_kryt_5_stupne** – L1. Víko 5. stupně na levém konci (renaultbook díl 67). Tvar odhad.

**Diferencial** – L1. Vnitřní díl; poloha osy = bod rozhraní (0,04; 0,30; 0,30), měřením OK.
Velikost odhad.

**Prevodovka_vypustny_sroub** – L1. Vypouštěcí šroub s magnetem, čtyřhran 8 mm (Mot. 1018),
25 Nm (renaultbook). Poloha na zadní straně skříně diferenciálu odhad.

**Prevodovka_plnici_sroub** – L1. Plnicí/kontrolní šroub (renaultbook díl 61), poloha odhad.

**Prevodovka_spinac_couvani** – L1. Spínač zpětných světel (díl 65) s konektorem, poloha odhad.

**Prevodovka_stitek** – L1. Štítek s typem a indexem převodovky, poloha odhad.

**Prevodovka_svorniky_ulozeni** – L1. Svorníky levého uložení na víku převodovky; uložení samo
patří balíku Motor. Poloha odhad.

**Odvetrani_prevodovky** – L2. Odvětrání (díl 64). Přetrasované za zapalovací cívkou a kabely
1 a 4 (připomínka ZapalovaniElektrika); vede nahoru za hlavu, ne skrz cívku.

**Lamela_spojky** – L2. Průměr 180 mm, 26 drážek (LuK/Blue Print/Borg & Beck), měřeno OK.
Tloušťka odhad.

**Pritlacny_talir, Spojka_vypinaci_lozisko, Spojka_vodici_trubka** – L1. Tvar a rozměry odhad
podle lamely.

**Vidlicka_spojky** – L1. Svislá hřídel vidličky s pákou nahoře, oko pro lanko. Poloha odhad
(lanková spojka, renaultbook).

**Spojka_drzak_lanka** – L1. Držák bowdenu na skříni, poloha odhad.

**Lanko_spojky** – L1. Lanko od páky vidličky k průchodce v přepážce (rozhraní −0,58; 0,45;
0,62). Délka v modelu 932 mm, katalog 1133 mm (katalog uvádí hlavně Logan I) – trasa je odhad.
Upraveno, aby obešlo brzdové potrubí ZL u přepážky. Průchodku v přepážce staví Karoserie
(`Prepazka_pruchodka_spojky`), vlastní jsem zrušil.

**Prevodovka_paky_razeni, Prevodovka_drzak_lanek_razeni** – L1. Mechanismus řazení na horní
zadní straně skříně a držák konců lanek. Poloha odhad (přesunuto mimo snímač rychlosti).

**Lanko_razeni_1, Lanko_razeni_2** – L2. Dvě lanka (OE 349017122R, 1004/941 mm). V modelu
1274 mm – řadicí páka je dál vzadu než u dílu z katalogu, nebo trasa vede jinudy. Přetrasováno
pod/vedle řízení (připomínka PredniNaprava): obchází kardan a mezihřídel řízení a hadice
posilovače.

**Poloosy (leva, prava)** – L1, každá: vnitřní kloub, vnitřní manžeta, tyč, vnější manžeta,
vnější kloub, matice. Vnitřní klouby v bodech rozhraní (levý Y 0,40, pravý Y 0,20), vnější na
náboje (0; ±0,7465; 0,311), matice měřením OK. Levá: tripod v planetovém kole, příruba manžety
3 šrouby 21 Nm (`Priruba_manzety_leva`). Pravá: drážkovaná v diferenciálu, těsnění měnit při
každé demontáži (`Tesneni_diferencialu_prave`). Matici povolovat jen na kolech. Neznámé:
katalogové délky (levá 662 mm, pravá 765 nebo 910 mm) nesedí přesně na body rozhraní –
otevřený konflikt, rozhraní jsem neposouval.

## Vyfuk

**Vyfukove_svody** – L3. Litinové svody 4-1 na zadní straně hlavy, příruba katalyzátoru dole.
Matice 10 Nm a pak 25 Nm v pořadí, katalyzátor přišroubovaný přímo pod svodem (renaultbook).
Tvar ramen odhad.

**Vyfuk_matice_svodu** – L2 (utahovací momenty ze zdroje, počet a rozmístění odhad).

**Tepelny_stit_svodu** – L2. Štít na šroubech (renaultbook), výška a tvar odhad; snížený, aby
nekolidoval s hadicí topení (MotorChlazeni).

**Vyfuk_navarek_lambda_horni** – L2, **Vyfuk_navarek_lambda_dolni** – L1. Návarky M18×1,5 na
osách sond, které staví RizeniMotoru; poloha měřením OK. Dolní (diagnostická) sonda za
katalyzátorem – poloha jen podle RizeniMotoru (odhad).

**Priruba_katalyzatoru, Vyfuk_tesnici_krouzek_katalyzatoru** – L2. Oválná příruba se 3 šrouby
a těsnicí kroužek (renaultbook, seznam dílů D4F). Rozměry odhad.

**Katalyzator** – L2. Díl katalyzátoru 790 mm (AS 30226, OE 200288788R, potvrzeno pro MCV II
1.2 LPG; AS 30808 má 800 mm). EEC DA6007T 990 mm beru jako odlehlou hodnotu – konflikt
790 vs 990 rozhodnutý pro 790. Délka dílu po trase přesně 790 mm. Těleso katalyzátoru
(ovál ~108 × 89 mm, délka ~125 mm) odhad.

**Predni_trubka** – L2. Od katalyzátoru přes pružný spoj ke sponě na konci dílu 790 mm. Vede
pod pravou poloosou, mezi příčníkem pomocného rámu a hřebenem (Z ≈ 0,237) a nad stabilizátorem
(připomínka PredniNaprava).

**Vyfuk_flexibilni_spoj** – L1. Pružný vlnovec za katalyzátorem, poloha a délka odhad.

**Vyfuk_spona_predni, Vyfuk_spona_zadni** – L3. Výfuk je z výroby jeden kus; při výměně se
řeže mezi značkami P1/P2 (80 mm od sebe, Mot. 1199-01) a spojuje novou sponou 25 Nm
(jednošroubová) nebo 18 Nm (dvoušroubová). Polohy sedí s délkami dílů 790 a 1400 mm.

**Stredni_trubka, Expanzni_komora** – L1. Střední tlumič (expanzní komora) v tunelu, poloha
X −1,03 až −1,40 odhad.

**Vyfuk_tepelny_stit_tunelu** – L1. Plech nad středním tlumičem, odhad.

**Vyfuk_zadni_trubka** – L2. Délka zadního dílu 1400 mm (Walker 24549). Trasa vede z tunelu
vpravo za lankem ruční brzdy, vedle nádrže, pod zadní nápravou (~2 cm) a pod plnicím vedením
LPG. Trasa odhad.

**Koncovy_tlumic** – L2. OE 200104223R (Logan II/MCV II, D4F). Střed X −3,30 vpravo (zadání),
měřeno OK. Rozměr ~420 × 245 × 155 mm odhad.

**Koncovka** – L1. Konec X −3,645, tj. 31 mm před zadním koncem auta (−3,676). Úhel a délka odhad.

**Zaveseni_1 … Zaveseni_5** – L1. Pryžové závěsy (renaultbook, přípravek Mot. 1857):
dva v tunelu, jeden před zadní sponou, dva na koncovém tlumiči. Počet a polohy odhad.

## Kolize, které zbývají (13, `mereni/L3_PrevodovkaVyfuk/kolize.txt`)

- **Vnější kloub × náboj, pojistný kroužek ložiska (PredniNaprava)** – přirozený průnik: čep
  kloubu je v náboji zasunutý.
- **Návarky a příruba/svody × Lambda_horni, Lambda_dolni (RizeniMotoru)** – přirozený průnik:
  sonda je zašroubovaná v návarku.
- **Prevodovka_JH3, Priruba_manzety_leva × Snimac_rychlosti, Konektor_rychlosti,
  Svazek_k_rychlosti (RizeniMotoru)** – snímač je uvnitř obalu skříně. Na JH3 je snímač
  rychlosti zasunutý ve skříni u diferenciálu, takže tělo snímače uvnitř je v pořádku; konektor
  a svazek by měl RizeniMotoru vysunout ven.
- **Lanko_razeni_1/2 × Tunel (Karoserie)** – tunel v L2 je hrubý kvádr; lanka vedou ve
  skutečnosti pod tunelem k řadicí páce. K vyřešení balíkem KaroserieSkla, nebo podle fotky.

## Posunute body rozhrani

Žádný bod rozhraní jsem neposunul. Otevřené konflikty:

- Délky poloos z katalogu (levá 662 mm, pravá 765/910 mm) vs vzdálenost bodů rozhraní
  diferenciál–náboj. Body ponechané, model drží rozhraní.
- Lanko spojky a lanka řazení mají v modelu jinou délku než katalog → poloha řadicí páky nebo
  průchodky v přepážce možná nesedí (body vlastní Karoserie/Interier).

## Co rozhodne fotka auta

1. Katalyzátor: velikost a tvar tělesa, jestli je hned pod svodem nebo níž.
2. Trasa výfuku: nad nebo pod stabilizátorem a hřebenem, nad nebo pod zadní nápravou.
3. Poloha středního tlumiče (expanzní komory) a počet závěsů.
4. Poloha vypouštěcího a plnicího šroubu na skříni převodovky.
5. Poloha řadicí páky vůči délce lanek řazení (1004/941 mm).
6. Skutečný obrys skříně JH3 a víka 5. stupně.
