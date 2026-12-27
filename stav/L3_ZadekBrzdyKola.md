# L3 ZadekBrzdyKola – zadní náprava, brzdy, kola (Logan MCV II K52, 1.2 16V D4F 75 k)

Skript `scripts/ZadekBrzdyKola_L3.py` → `parts/ZadekBrzdyKola_L3.blend` (kolekce Zadni_naprava, Brzdy, Kola),
reference `reference/L3_ZadekBrzdyKola.csv`, měření `mereni/L3_ZadekBrzdyKola/` (44/44 OK),
náhledy `renders/ZadekBrzdyKola_L3*.png`.

## Počty objektů a úrovně (L2 → L3)

| Systém | před (L2 skript) | po (L3) |
| --- | --- | --- |
| Kola | 8 (8× úroveň 2) | 20 (8× 3, 4× 2, 8× 1) |
| Zadni_naprava | 23 (4× 2, 19× 1) | 37 (8× 2, 29× 1) |
| Brzdy | 64 (12× 2, 52× 1) | 96 (4× 3, 32× 2, 60× 1) |

Úroveň 3 = opravářský detail vymodelovaný a klíčový rozměr/poloha ze zdroje; 2 = rozměr nebo poloha ze zdroje;
1 = odhad. Zdroj každého dílu je v jeho vlastnosti `source`, závady v `poruchy`.

## Hlavní zjištění pro MCV II (K52) proti sedanu

- **Přední kotouče:** 258 × 22 větrané, výška 44, min. 19,8 (TRW DF6534, Meyle 16-15 521 0034/PD – oba výslovně
  Logan MCV II 1.2 D4F 732/734 od 02/2013; Brembo pro MCV II 1.2 uvádí jen 258 × 22). Sedan 1.2 má 259 × 12 plný;
  259 × 20,6 žádný zdroj k MCV II 1.2 nepřiřazuje; 238 je Logan I. → STAV.md (259 × 20,6) je třeba
  opravit (nejsou mé soubory).
- **Zadní bubny:** MCV (K52) má 9" buben 227,6 / mez 229,5 a váleček 19 (renaultbook, specifikace), sedan 203 / 17,5.
  Brembo 14.E312.60 (s ABS): 228,6, celková výška 89; vnější průměr 261 (Blue Print ADBP470023). Čelisti 228 × 42.
  Winparts u MCV II D4F uvádí i Delphi BFR624 (203) – rozhodla specifikace K52.
- **Zadní tlumič:** jiný než u sedanu (TRW JGT1340T sedanu MCV II neuvádí; Meyle 16-26 725 0008 / OE 8200742812 ano);
  KYB 343418 se stejnými OE: délka 365, nahoře čep, dole oko; pístnice 11.
- **Zadní pružina:** MCV II KYB RA5380 (délka 315, Ø 103–104, drát 12,2), ale jen pro těžší motory; pro D4F
  nenalezena – rozměr použit s úrovní 1.
- **Zadní příčka (torzní):** typ shodný se sedanem; rozměry MCV II nenalezeny, tvar V-profilu odhad.
- **Kola:** OE 185/65 R15 88T na 6J × 15 ET40 (ET38–42), 4 × 100, středicí otvor 60,1, šrouby M12 × 1,5, 105 Nm,
  2,0 bar (koleso.ee, MCV II L52/K52 2013–2017); auto-data: 6J × 15. Přípustné 5,0–6,0J → model 6J.

## Díly – Kola

| Díl | Úroveň | Zdroj / ověřeno | Odhad | Neznámé |
| --- | --- | --- | --- | --- |
| `Pneu_*` | 2 | 185/65 R15, střed kola (rozhraní) | profil boku | značka/rozměr na skutečném autě |
| `Disk_kola_*` | 3 | 6J, ET40, 4 × 100, DIA 60,1, okraj J 17,3 | prolis středu | ocel nebo alu |
| `Kolove_srouby_*` (nové, 4 na kolo) | 3 | M12 × 1,5, 105 Nm, rozteč 100 | klíč 17 (katalogy prodejců) | délka šroubu |
| `Ventilek_*` (nové) | 1 | – | poloha, tvar | – |
| `Puklice_*` (nové) | 1 | – | ocelový disk + poklice (largus: ocelové ráfky) | poklice nebo alu – fotka |

## Díly – Zadni_naprava

| Díl | Úroveň | Zdroj / ověřeno | Odhad | Neznámé |
| --- | --- | --- | --- | --- |
| `Zadni_pricka` | 1 | typ (torzní příčka) | V-profil, X −2,505, šířka | přesný průřez |
| `Rameno_zadni_*`, `Priruba_ramene_*` | 1 | rozchod (largus) | tvar, příruba posunuta dovnitř (byla ve štítu) | – |
| `Silentblok_ramene_*` (vč. šroubu), `Kronstejn_ramene_zadni_*`, `Srouby_kronstejnu_ramene_*` (nové) | 1 | – | poloha, M12 | utahovací momenty |
| `Cep_naboje_Z*`, `Srouby_cepu_Z*` (nové), `Matice_naboje_Z*` (nové), `Krytka_naboje_Z*` (nové) | 1 | čep v bubnu s ložiskem (Brembo 14.E312.60) | rozměry | moment matice |
| `Pruzina_zadni_*` | 1 | Ø 104, drát 12,2 (KYB RA5380, jiný motor) | výška 0,225–0,435 pod podlahou | pružina pro D4F |
| `Miska_pruziny_zadni_*`, `Horni_sedlo_pruziny_zadni_*`, `Doraz_zadni_*` (nové) | 1 | – | tvar, poloha | – |
| `Tlumic_zadni_*`, `Pistnice_zadni_*` | 2 | MCV II tlumič, délka 365 (KYB 343418), pístnice 11 | sklon, horní bod | zdvih |
| `Drzak_tlumice_*` | 1 | dole oko | poloha | – |
| `Sroub_tlumice_dolni_*`, `Matice_tlumice_horni_*` (nové) | 2 | oko dole / čep nahoře | velikost klíče | – |

## Díly – Brzdy

| Díl | Úroveň | Zdroj / ověřeno | Odhad | Neznámé |
| --- | --- | --- | --- | --- |
| `Brzdovy_kotouc_P*` | 3 | 258 × 22, výška 44, 2 otvory 8,5, čelo = ET40 | 30 žeber | tloušťka na autě (posuvka) |
| `Sroubky_kotouce_P*` (nové) | 1 | 2 otvory 8,5 | rozměr šroubku | – |
| `Trmen_P*` | 2 | ATE plovoucí, píst 48 (Brembo F 68 130/131) | tvar, úhel 160° | – |
| `Vodici_cepy_trmenu_P*` (přejmenováno) | 1 | existence + výměna šroubů (renaultbook) | rozměr, klíč | – |
| `Odvzdusnovaci_sroub_trmenu_P*` (nový), `Drzak_trmenu_P*` | 2 | sada třmene (renaultbook) | poloha | – |
| `Srouby_drzaku_trmenu_P*` (nové) | 1 | – | rozměr | moment |
| `Desticka_vnitrni/vnejsi_P*` | 2 | 140 × 18 (Brembo P 68 059, do 04/2015) | – | 155 × 17 od 05/2015 – rok výroby |
| `Kryt_kotouce_P*` | 1 | existence (renaultbook) | tvar | – |
| `Brzdova_hadice_P*` | 2 | 476 mm, F10 × 1 / M10 × 1 (Brembo T 68 091) | trasa; model 402 mm | – |
| `Drzak_hadice_predni_P*` (nový), `Spona_hadice_stojka_P*` | 1 | hadice drženy na stojce | – | – |
| `Snimac_ABS_P*`, `Sroub_snimace_ABS_P*` | 1 | snímač v těhlici proti impulznímu kroužku (renaultbook) | úhel 60°, poloměr 52 | – |
| `Kabel_snimace_ABS_P*` | 1 | kabel v držácích, konektor za podběhovou vložkou | trasa přes držák hadice na stojce | – |
| `Konektor_snimace_ABS_*` (nové, 4) | 2 | poloha za podběhovou vložkou (renaultbook) | přesné místo | – |
| `Brzdovy_buben_Z*` | 3 | 228,6 / 261 / výška 89, s ložiskem a kroužkem ABS | žebra | 228 vs 203 na autě |
| `Stit_brzdy_Z*` | 1 | – | Ø 266 | – |
| `Brzdovy_valecek_Z*` | 2 | Ø 19 (K52) | poloha | – |
| `Srouby_valecku_Z*`, `Odvzdusnovaci_sroub_valecku_Z*` (nové) | 1/2 | – | rozměr | – |
| `Celist_predni/zadni_Z*` | 2 | 228 × 42 | – | – |
| `Packa_rucni_brzdy_Z*`, `Rozperka_samostavece_Z*`, `Pruzina_celisti_*`, `Opora_celisti_Z*`, `Pridrzna_pruzina_*`, `Konec_lanka_Z*` | 1 | složení (renaultbook) | rozměry přepočteny na 9" | – |
| `Snimac_ABS_Z*`, `Kabel_snimace_ABS_Z*` | 1 | snímač ve štítu, kroužek v bubnu | trasa vně ramene | – |
| `Brzdova_hadice_Z*` | 2 | 330 mm (Brembo T 68 060) | trasa; model 341 mm | – |
| `Drzak_hadice_zadni_*` (nové), `Brzdove_potrubi_ramene_Z*` | 1/2 | trubka na rameni ve sponách | poloha | – |
| `Posilovac_brzd` | 2 | střed (−0,45, 0,36, 0,72), Ø 230 (rozhraní) | délka | – |
| `Zpetny_ventil_posilovace` (nový) | 2 | ventil v posilovači (renaultbook) | – | – |
| `Hlavni_brzdovy_valec` | 2 | Ø 22,2, zdvih 36 | délka | – |
| `Matice_hlavniho_valce` (nové) | 1 | – | M8 | – |
| `Nadobka_brzdove_kapaliny`, `Vicko_*`, `Konektor_hladiny_*` (nové) | 1 | – | tvar, posun na Y 0,385 kvůli hadici podtlaku | – |
| `ABS_jednotka`, `Konektor_ABS_jednotky`, `Drzak_ABS_jednotky` (nové) | 1 | momenty 8/21/14 Nm, 6 přípojek | **poloha bez zdroje** | poloha – fotka |
| `Brzdove_potrubi_*` (6) | 1 | diagonální okruhy, Ø 4,75 | trasy | – |
| `Vyrovnavac_rucni_brzdy`, `Seriz_matice_rucni_brzdy` (nová) | 1/2 | seřizovací matice u páky pod konzolou (renaultbook) | poloha | – |
| `Lanko_rucni_brzdy_L/P` | 1 | lanka od páky k páčkám v bubnech | trasa | – |
| `Lanko_rucni_brzdy_primarni` | – | **odstraněno**: MCV II nemá pod podlahou vyrovnávač, lanka jdou přímo od páky (renaultbook) | – | – |

Regulátor brzdné síly (kompenzátor) zmíněný v přehledu renaultbook není modelován – s ABS/EBD pravděpodobně chybí; ověřit.

## Posunute body rozhrani

| Bod | Staré (L2) | Nové (L3) | Důvod / zdroj |
| --- | --- | --- | --- |
| Začátek lanek ruční brzdy | primární lanko od (−1,30, 0, 0,30) k vyrovnávači pod podlahou | vyrovnávač pod pákou (−1,56, 0, 0,432) | renaultbook: seřizovací matice u páky pod konzolou; páka Karoserie (−1,52, 0, 0,48) |
| ABS jednotka | (−0,30, 0,56, 0,56) | (−0,28, 0,51, 0,566) na levém podélníku | stará poloha kolidovala s vnitřním blatníkem; nová stále odhad |
| Horní konec zadní pružiny | Z 0,575 | Z 0,435 + sedlo 0,445 | zvýšená podlaha má spodek Z 0,445 (rozhraní) |
| Horní úchyt zadního tlumiče | (RX−0,06, ±0,56, 0,74) | (RX−0,075, ±0,60, 0,70) | délka 365 (KYB 343418) + zdvih; potřebuje věž v karoserii |
| Držák zadní hadice na karoserii | – | (−2,30, ±0,52, 0,425) | odhad pod podlahou před podběhem |
| Zadní příčka | X −2,634 (osa kol) | X −2,505 | ramena vlečená, příčka před osou kol (odhad) |
| Přední hadice – úchyt na stojce | (strut, Z 0,505) | otvor držáku `Drzak_hadice_na_stojce` (−0,035, ±0,602, 0,540) | PredniNaprava L3 |
| Středy kol, posilovač, čela nábojů (|y| 0,7865 / 0,778) | – | beze změny | ROZHRANI.md |

## Kolize, které zbývají (nejsou moje)

- `Priruba_naboje_P*` (PredniNaprava) překrývá klobouk kotouče: kolo dosedá na vnější čelo klobouku v |y| 0,7865
  (ET40), takže čelo příruby náboje má být o tloušťku klobouku (~6 mm) uvnitř, ~0,7805. Kolové šrouby a šroubky
  kotouče procházejí přírubou záměrně (závity v přírubě).
- `Plnici_trubka_benzin` (Pohon) prochází pravou zadní pružinou, tlumičem a pneumatikou.
- `LPG_vedeni`, `LPG_svazek_multiventil` (Pohon/LPG) procházejí zadní příčkou – musí jít nad ní nebo kolem.
- Lanka ruční brzdy procházejí `Tunel`, `Podlaha_zadni` a `Stredova_konzola` – potřebují průchodky v karoserii.
- `Snimac_ABS_P*` je záměrně zasunutý v otvoru `Tehlice_P*`.
