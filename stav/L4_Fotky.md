# L4: úpravy podle fotek auta (2026-12-20)

Fotky jsou v `photos/` (40 snímků z 20. 12. 2026). Úpravy dělá `scripts/Fotky_L4.py`. `assemble.py` ho volá po složení L3, takže úpravy přežijí každé nové sestavení. Porovnání fotka × model je v `renders/Fotky_L4_porovnani.jpg`. Přesnost odhadu z fotek je asi ±2 cm; měřítkem byla baterie (278 mm).

## Opraveno (level 4, v `source` je odkaz na fotku)

| Díl | Co bylo | Co je teď |
| --- | --- | --- |
| Skříň vzduchového filtru (`Vzduchovy_filtr_*`) | krabice 320 × 280 mm | velký černý kryt přes celý motor (asi 270 × 380 mm), vpředu výřez pro měrku, vyvýšený roh vlevo vzadu. Svíčky a cívka jsou pod ním. Šroubek je potvrzený jen jeden (Torx, vpravo vzadu). |
| Šnorchl sání (`Sani_snorchl`) | nad krytem | vroubkovaná hadice jde od nasávání za maskou nízko pod přední hranu krytu |
| Měrka oleje | x 0.44, y −0.19 | žlutá rukojeť ve výřezu přední hrany krytu (y −0.09) |
| Baterie | 207 × 175 mm, delší stranou podél auta | Bosch S5 A08, 70 Ah AGM, 278 × 175 × 190 mm, delší stranou napříč, plus (červená krytka) na straně k motoru. Držák a kabely jsou jen otočené, kabely nejsou přepojené. |
| Nádobka posilovače | vpravo (−Y) za expanzní nádrží | vlevo vpředu před baterií, níž než baterie |

## Přidáno

- Klimatizace: auto ji má (fotky potrubí, štítek R134a/R1234yf na pojistkové skříni). Přibyla hliníková lahev (vysoušeč, štítek Renault 92 45 42…) mezi expanzní nádrží a motorem a dvě trubky. Kompresor zatím chybí.
- Příčné střešní tyče na podélných lištách.
- Tažné zařízení s koulí.

## Sání vzadu, výfuk vpředu (přehozeno 2026-12-20, bez fotky zboku)

**Neplatí, vyvráceno 2026-12-25: výfuk je vzadu, viz [L4_Vyfuk.md](L4_Vyfuk.md).**

Model měl sání vpředu (k chladiči) a výfuk vzadu. Fotka zboku ani zespodu není, takže rozhoduje tohle:

- Za krytem u přepážky je příčné černé potrubí. Na pravém konci má konektor Delphi (snímač tlaku v sání), na levém konci hliníkovou škrticí klapku se sponou. Sání v modelu mělo přesně toto uspořádání, jen na druhé straně motoru.
- Přes toto potrubí vedou ve sponách kabely VN. Renaultbook píše, že kabely jsou připnuté na sacím potrubí.
- Vyvýšený roh krytu filtru vlevo vzadu leží přímo nad klapkou, tedy je to výstup vzduchu.
- Lambda sonda u přepážky (IMG_..121308559) je brána jako dolní sonda na trubce pod motorem.

Co se změnilo: 116 dílů sání, vstřikovačů (benzín i LPG), škrticí klapky a snímačů, vahadel a ventilů obou stran, kabelů VN, výfukových svodů, katalyzátoru a horní lambda sondy je zrcadleno přes střed hlavy (x = 0,22). Nově přibyl výstup z filtru ke klapce a svodová trubka od katalyzátoru pod motorem k pružné spojce. Dolní lambda sonda je posunutá na tuto trubku. Hadice podtlaku posilovače má přesunutý konec u sání.

Co zůstává nejisté: když se rozhodnutí ukáže jako špatné, stačí v `Fotky_L4.py` vypnout `swap_intake_exhaust()`. Trasy svodové trubky, výstupu z filtru a kabelů lambda sond jsou odhad. Měrka oleje teď prochází mezi rameny výfukových svodů. Ověří to pohled zespodu nebo pod kryt filtru.

## Potvrzeno, beze změny

- ECU motoru je vlevo za baterií.
- Pojistková skříň je vlevo vedle baterie, expanzní nádržka vpravo vpředu, brzdová nádobka vlevo vzadu u přepážky.
- Žluté víčko oleje je vpravo vpředu, mimo kryt.

## Další fakta z fotek

- Jeden světlomet je náhradní TYC (H4).

## 2. kolo: kamery fotek a změřené polohy (20. 12. 2026)

- `scripts/Kamery_fotky.py` + `kamery/body.json` (body označené na fotkách 19, 28, 30–35) → `kamery/ba.json`.
  Kamera fotky 33 je srovnaná na karoserii a horní uložení tlumičů. Ostatní kamery a body se počítají
  společně s baterií jako tuhým kvádrem 278 × 175 mm. Střední chyba vychází asi 29 px, tj. 1–2 cm.
- Kamery `Foto_19 … Foto_35` jsou v `dacia-logan.blend` (kolekce `Kamery_fotky`) a mají fotku jako pozadí.
  Jejich polohy jsou v `kamery/pozy.json`, porovnání v `kamery/porovnani/*.jpg` a tabulka v `kamery/KONTROLA.md`.
- Opraveno v `Fotky_L4.measured()`:
  - baterie o 31 cm dozadu a 12 cm k motoru; oba póly jsou na zadní hraně, plus na straně k motoru
    (červená krytka triangulovaná zvlášť sedí na 1 cm). Tím zmizel překryv se světlometem.
  - brzdová nádobka a hlavní válec o 26 cm dopředu a 15 cm ke středu; posilovač jen o 17 cm.
  - pojistková skříň v motorovém prostoru stojí za baterií u věže tlumiče, ECU za baterií.
  - nádobka posilovače řízení je před baterií, (0.37, 0.31).
  - expanzní nádrž je těsně před pravou věží (posun je odhad).
  - zbytky po prohození sání: LPG hadičky a svazek jsou u vstřikovačů vzadu, starý `Vzduchovy_filtr_vystup` je smazaný.
- Po opravě sedí body na fotky takto (průměr):
  - baterie, brzdová nádobka, posilovač, pojistková skříň a víčko chladicí kapaliny: 1–4 cm;
  - víčko oleje a měrka: 6–7 cm;
  - rohy víka filtru: 7–14 cm (částečně proto, že bod je roh bboxu, ne viditelná hrana);
  - vysoušeč klimatizace: 13 cm (není jisté, že je to on).
- Zbývá: kamery pro detailní a venkovní fotky (zatím jen 8 přehledových), poloha cívky (není na fotkách),
  hadice a kabely k posunutým dílům jsou jen přitažené.
- Kabely k baterii (`Fotky_L4.battery_cables()`):
  - plus vede od pólu za baterií k pojistkové skříni, mínus a kostřicí pásek jdou dolů za baterií;
  - svazky a hadice, které měly v L1 trasu skrz novou polohu baterie, jsou přetažené za baterii nebo podél blatníku.
  - Trasy jsou odhad.
  - Neřešeno: díly na horní straně převodovky (snímač rychlosti, lanko spojky, levé uložení) zasahují asi 5–10 cm do spodku baterie.

## 3. kolo: přesná baterie a kontrola po oblastech (2026-12-20)
- Baterie: přesný model Bosch S5 A08 (`scripts/Baterie_L4.py`), 278 × 175 × 190 mm, střed víka (0.212, 0.382, 0.696). Je to měřítko pro ostatní díly.
- Nástroj `scripts/overeni.py` + `overeni_blender.py`: render z kamery fotky přes fotku, triangulace, `pose` pro další fotky (venkovní kamery 00, 04, 05, 07 v `kamery/pozy_extra.json`).
- Moduly `scripts/L4_<Oblast>.py` spouští `Fotky_L4.apply()` (abecedně), zprávy `stav/L4_<Oblast>.md`:
  Elektrika, Karoserie, Motor (motor celý o 4 cm níž), Podvozek (převodovka s motorem, levé uložení pod baterií), Sani (kryt filtru 46 cm široký a šikmý, sání o 13,5 cm výš, koncovka výfuku zkrácená).
- Spojení v `Fotky_L4`: škrticí klapku, MAP, teplotu vzduchu a horní lambdu posouvá jen L4_Sani, jejich svazky se na konci dotáhnou ke konektorům; tři kabely od Elektriky se odsunou od rohu baterie. Do baterie teď nezasahuje nic.
- Porovnání celku: `kamery/overeni/L4_vse_{04,32,33,34,35}.jpg`.
