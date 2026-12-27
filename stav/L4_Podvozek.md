# L4 Podvozek: Brzdy, Řízení, Přední náprava, Spojka a převodovka podle fotek (2026-12-20)

Modul: `scripts/L4_Podvozek.py` (běží po `L4_Motor`, který spouští `Fotky_L4.apply()` v abecedním pořadí).
Ověřeno renderem s oběma moduly (`--module L4_Motor,L4_Podvozek`). Porovnání jsou v `kamery/overeni/L4_Podvozek_31.jpg`, `_32`, `_33` a `_35`
(před úpravou: `P0_*.jpg`). Pomocné skripty jsou v `kamery/overeni/Podvozek/`.
Fotky (index z `overeni.py fotky`): 09 = IMG_..121208587, 13 = IMG_..121220931, 16 = IMG_..121228542, 31–35 jsou přehledy s kamerou.

## Díly

| díl | fotky | stav | přesnost | poznámka |
| --- | --- | --- | --- | --- |
| Nádobka brzdové kapaliny + víčko | 31, 32, 33, 35, 09, 13 | sedí (posun z `Fotky_L4`) | 1–3 cm | obrys i víčko v renderu 31, 32 a 35 sedí na fotku |
| Hlavní brzdový válec | 09 (nepřímo) | sedí pod nádobkou | ~3 cm | sám není vidět, je pod nádobkou |
| Posilovač brzd `Posilovac_brzd` | 09, 32, 33 | **opraveno: +9,3 cm dopředu** (celkem 26 cm od L3, stejně jako válec) | ~3 cm | na fotce 09 je černá skořepina posilovače se šroubem a maticí válce hned za nádobkou. Mezera 9 cm mezi válcem a posilovačem zmizela. Zadní stěna je teď 31 cm před přepážkou (x −0,58); to, co je mezi nimi, na fotkách není vidět (zakrývají to hadice topení) |
| Matice hlavního válce | 09 | **opraveno: z (−0,35; 0,36; 0,72) na přírubu válce (−0,09; 0,21; 0,63)** | ~2 cm | zůstaly v poloze L3, 25 cm vzadu |
| Zpětný ventil posilovače | – | **přesunuto: +16 cm dopředu, na přední skořepinu ke konci hadice podtlaku** | odhad | ventil na fotkách nevidím. Přesunul jsem ho jen proto, aby navazoval na hadici a na posunutý posilovač |
| Konektor hladiny brzdové kapaliny | 09, 13 | **opraveno: z (−0,23; 0,43; 0,80) na bok nádobky směrem k motoru (−0,03; 0,18; 0,70)** | ~2 cm | černý konektor vlevo od nádobky v zadní polovině |
| Trubky válec → ABS (`Brzdove_potrubi_HV_ABS_1/2`) | 32, 33 (konec u válce) | **dotaženo k ABS jednotce** | trasa je odhad | předtím končily 9–14 cm před jednotkou |
| ABS jednotka, brzdové trubky ke kolům, třmeny, kotouče, zadní brzdy | – | nejde ověřit | – | na žádné fotce nejsou vidět |
| Nádobka posilovače řízení | 16, 31, 35 | sedí (poloha z `Fotky_L4`) | ~2 cm | v renderech 31 a 35 sedí na fotku. Je před baterií, jak už bylo známo |
| Sací hadice posilovače + spona 1 | 16 | **opraveno: hadice vychází z boku nádobky vodorovně k motoru, spona se přesunula od staré nádobky vpravo (y −0,49) k nové** | 2–3 cm u nádobky | podle fotky 16. Trasa dál k čerpadlu je odhad |
| Vratná hadice posilovače + spona | 16 (jen nádobka) | **opraveno: hadice teď končí ve dně nové nádobky** | trasa je odhad | předtím končila na staré poloze nádobky vpravo, 75 cm od ní. Vede kolem předku motoru |
| Čerpadlo posilovače (+ řemenice, držák, spona 2) | – | **posun s motorem −4 cm (Z)** | podle Motoru | je přišroubované k motoru. Konec tlakové hadice u čerpadla jsem posunul s ním |
| Hřeben řízení, tyče, mezihřídel | – | nejde ověřit | – | nejsou vidět |
| Věže tlumičů: pístnice a matice uprostřed horního uložení | 21, 23, 31–35 | sedí | 1–2 cm | jsou soustředné s pevným `Horni_ulozeni_*`. Pružiny, misky a tlumiče jsou pod plechem věže a nejsou vidět |
| Ramena, pomocný rám, stabilizátor, náboje | – | nejde ověřit | – | |
| Převodovka JH3, spojka, diferenciál, šrouby, spínač, štítek | – | **posun s motorem −4 cm (Z)** | podle Motoru | je přišroubovaná k motoru. Důkazy Motoru: víčko oleje, měrka, šrouby pravého uložení |
| Poloosy | – | **vnitřní konec −4 cm, vnější kloub v náboji zůstal** | – | posun je lineárně podle \|y\| |
| Lanka řazení | – | **konec u převodovky −4 cm, náběh od x −0,30** | – | |
| Páka vidlice spojky | – | **opraveno: −4 cm s motorem a horních 2,5 cm o dalších 2,5 cm níž (vrch 0,570 → 0,505)** | odhad | díl není vidět, oprava vychází z geometrie (viz níže) |
| Držák lanka spojky (doraz bowdenu) | – | **opraveno: −4 cm a horní část o dalších 2,7 cm níž (vrch 0,572 → 0,505)** | odhad | jako páka |
| Lanko spojky | – | **opraveno: konec u převodovky −6,3 cm, náběh od x −0,20, u přepážky beze změny** | odhad | navazuje na páku i držák |
| Odvětrání převodovky | – | **opraveno: nová trasa** | trasa je odhad | předtím šla hadička šikmo přes baterii až 7 cm do ní. Teď vede od skříně pod podložkou baterie ke straně motoru a nahoru vedle baterie (y < 0,215); konec u filtru zůstal |
| Svorníky levého uložení na skříni | – | posun s motorem −4 cm (vrch 0,538 → 0,498) | – | jsou pod podložkou, zkracovat je nebylo potřeba |

## Konflikt převodovky s baterií: co bylo vysoko a důkaz

- **Pevné body:**
  - dno baterie z 0,521, podložka `Baterie_drzak` od z 0,511 (baterie je z 8 fotek);
  - skříň převodovky drží na motoru (zvon) a na poloosách: střed vnitřního kloubu byl z 0,296, náboj kola je z 0,31.
- **Co je vidět na fotkách:** převodovka ani díly na ní vidět nejsou, ani na fotce 16 pod baterií. Proto nemám fotku, podle které by šlo skříň samotnou posunout.
- **Co bylo vysoko (stav před úpravou):**
  - Skříň JH3 sahala do 0,49–0,505, tedy 0,6–2 cm pod podložku. To je těsné, ale do podložky nezasahovala.
  - Do baterie zasahovaly díly, které vyčnívají nad skříň:
    - páka vidlice a držák lanka spojky do 0,57;
    - lanko spojky do 0,62;
    - odvětrání do 0,59, obrys až 0,76;
    - svorníky uložení do 0,538;
    - u jiných oblastí snímač rychlosti a levé uložení se šrouby.
- **Oprava:**
  1. Motor (L4_Motor) snížil podle fotek celý motor o 4 cm. Převodovka je k němu přišroubovaná, takže jde s ním. Vrch skříně je teď 0,45–0,465 a pod podložkou je 4,6–6 cm místa.
  2. Vyčnívající díly mé oblasti jsem snížil nebo přetrasoval pod z 0,505.
  3. Kontrola po úpravě: žádný vrchol mé oblasti není uvnitř baterie (`kamery/overeni/Podvozek/check.py`, `check2.py`). Díly se dotýkají jen v místech, kde k sobě patří (lanko–páka–držák, hadice–nádobka).
- Přesné rozměry skříně JH3 jsem nenašel. Renaultbook a aubito.ru u sundání převodovky Loganu 2 uvádějí, že se nejdřív vyndává baterie a podložka a pak levé uložení. To odpovídá tomu, že uložení je pod podložkou baterie.

## Otevřené a potřeba od jiných oblastí

- **Motor:**
  - `Ulozeni_prevodovky_leve` (teď z 0,50–0,56) a `Srouby_ulozeni_leve` (0,56–0,568) stále zasahují do podložky a 4–5 cm do baterie.
  - Mezi svorníky na skříni (vrch 0,498) a podložkou (0,511) je jen 1,3 cm. Uložení se tam nevejde.
  - Uložení musí být nízké (do ~1 cm nad svorníky) nebo posunuté vedle skříně na podélník. Pokud se ukáže, že motor má být ještě níž, posunu převodovku stejně (`ENGINE_DZ` v modulu).
- **Řízení motoru:** `Snimac_rychlosti` a `Konektor_rychlosti` (0,485–0,555) sedí na převodovce, ale nejsou posunuté o −4 cm. Musí jít s převodovkou o 4 cm níž, pak budou pod podložkou (vrch 0,515 → je potřeba ještě ~1 cm).
- **Elektrika:** `Kostrici_pasek_prevodovka` vede skrz baterii a jeho konec na převodovce má jít s ní o 4 cm níž.
- **Palivo/Sání:** konec `Hadice_podtlak_posilovac` je na přední skořepině posilovače u zpětného ventilu (−0,067; 0,147; 0,63) a sedí. Pokud se hadice bude měnit, ventil je na (−0,086; 0,147; 0,63).
- **Nejde ověřit z fotek:**
  - hřeben a celé řízení pod motorem, ABS jednotka a trasy brzdových trubek, převodovka a spojka;
  - trasy vratné a sací hadice posilovače dál od nádobky;
  - přesná délka posilovače. Mezera 31 cm mezi posilovačem a přepážkou je podezřelá. Buď je posilovač hlubší nebo má distanční kus, nebo je přepážka v modelu níž/dál. Rozhodne fotka zboku pod hadicemi topení nebo zespodu.
