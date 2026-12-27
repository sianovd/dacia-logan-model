# Zapalování a elektrika – úroveň L3 (balík ZapalovaniElektrika)

Skript `scripts/ZapalovaniElektrika_L3.py` → `parts/ZapalovaniElektrika_L3.blend` (kolekce `Zapalovani`,
`Elektrika`), náhledy `renders/ZapalovaniElektrika_L3*.png`, rozměry `reference/L3_ZapalovaniElektrika.csv`,
měření `mereni/L3_ZapalovaniElektrika/`. Stav k 2026-12-13.

| Systém | Dílů L2 → L3 | L1 | L2 | L3 |
| --- | --- | --- | --- | --- |
| Zapalování | 19 → 32 | 20 | 8 | 4 (svíčky) |
| Elektrika | 14 → 53 | 34 | 18 | 1 (baterie) |

Měření: 15 rozměrů s referencí, 15 OK (baterie 207 × 175 × 190, závit svíčky M12 × 26,5).

## Náhledy

| Soubor | Co ukazuje |
| --- | --- |
| `ZapalovaniElektrika_L3.png` | celý balík samostatně |
| `ZapalovaniElektrika_L3_civka.png` | blok cívky, věžičky, VN kabely, držák na sání, svíčky a koncovky |
| `ZapalovaniElektrika_L3_baterie.png` | baterie, patka, svorky, krytka plus, pojistková skříň |
| `ZapalovaniElektrika_L3_starter_alternator.png` | startér se svorkami a šrouby, alternátor s B+ a konektorem |
| `ZapalovaniElektrika_L3_v_aute*.png` | totéž v celém autě (bez karoserie a skříně filtru) |

## Zapalování

| Díl | Úroveň | Zdroj | Co je ověřené / co je odhad |
| --- | --- | --- | --- |
| `Zapalovaci_civka` | L1 | OE 8200702693 = Valeo 245195, 4 výstupy, 0,69 kg ([winparts](https://www.winparts.co.uk/engine-parts-accessories/ignition/ignition-coil/c612/ignition-coil-245195-valeo/p921166.html)); postup ([renaultbook](https://www.renaultbook.ru/en/Logan/2/power/electrics/snyatie-i-ustanovka-katushki-zazhiganiya-dvigatelya-d4f-1-2-l)): pod skříní filtru, konektor (1), hadice odvětrání (2), šrouby (3) | jeden blok (dvě dvojité cívky), 4 věžičky nahoře, žebra; **rozměr a konec hlavy odhad** (ponechán konec u převodovky z L2) |
| `Civka_sroub_1..3` | L2 | 3 × Torx T30 ([oscaro, Twingo D4F](https://tutoriels.oscaro.com/Guide/Changing+the+ignition+coil+and+harness+on+Renault+Twingo+1/4425?lang=fr)) | počet a klíč ze sesterského motoru, poloha odhad |
| `Civka_vystup_1..4`, `Koncovka_VN_civka_1..4` | L1 | 4 výstupy (winparts), pořadí kabelů (oscaro) | uspořádání v řadě odhad |
| `Konektor_civky` | L1 | konektor (1) renaultbook; „svislý protáhlý“ podle popisu náhradní cívky | piny a přesné místo odhad |
| `Svicka_1..4` | **L3** | NGK LZKAR7B (OE 8200662185, D4F 732/734): M12 × 1,25, závit 26,5 mm, klíč 14 mm, těsnicí podložka ([winparts](https://www.winparts.co.uk/engine-parts-accessories/ignition/spark-plugs/c53/spark-plug-lzkar7b-ngk/p157054.html)); klíč 14 mm, 23 Nm, mezera 0,65 ± 0,05 ([renaultbook](https://www.renaultbook.ru/en/Logan/2/power/electrics/snyatie-i-ustanovka-svechey-zazhiganiya-dvigatel-d4f-1-2-l)) | tvar soustružený: závit, podložka, šestihran, izolátor, matička; výška sedla odhad |
| `Svicka_zavit_1..4` | L2 | tamtéž | samostatný objekt kvůli měření |
| `Koncovka_VN_1..4` | L1 | fluorová vazelína 82 00 168 855, housenka 2 mm (renaultbook) | dlouhá koncovka do studny s těsnicí manžetou; délka z odhadnuté hloubky studny |
| `Kabel_VN_1..4` | L1 | pořadí 1→v.1, 2→v.2, 3→v.4, 4→v.3 (oscaro); kabely jsou zacvaknuté na sacím potrubí ([renaultbook, sání](https://www.renaultbook.ru/en/Logan/2/power/exhaust/vpusknoy-kollektor)); délky sady Beru ZEF1604 (OE 8200713680) 540/490/490/492 mm ([winparts](https://www.winparts.co.uk/engine-parts-accessories/ignition/ignition-leads/c1180/ignition-cable-kit-zef1604-beru/p269769.html)) | trasa: věžička → dopředu do držáku na sání → podél něj → zpět do studny; kabel 4 obchází plnicí hrdlo oleje |
| `Drzak_kabelu_VN` + 2 nožky | L2 / L1 | renaultbook (VN kabely a měrka se odepínají ze sacího potrubí) | posunut z víka nad sací potrubí; tvar odhad |

**Hloubka studny svíčky:** od horní plochy víka (Z 0,74) k sedlu svíčky (Z 0,625) **~115 mm, odhad**. Klíč na
svíčky tedy 14 mm s gumou a prodloužením aspoň ~150 mm.

**Délky VN kabelů – rozpor, který rozhodne fotka:**
- Model s cívkou na konci hlavy u převodovky dává 296 / 347 / 392 / 504 mm (válec 1 / 2 / 3 / 4).
- Sada Beru ZEF1604 se stejným OE číslem má 540 / 490 / 490 / 492 mm, tedy skoro stejné délky. To by sedělo spíš na cívku uprostřed nebo dál od hlavy, ne na jejím konci.
- Výpis Manomano pro OE 8200486877 / 8200713680 uvádí asi 550 / 480 / 370 / 280 mm, což naopak sedí na cívku na konci hlavy. Stránka se nedala otevřít (HTTP 403), máme jen výsledek vyhledávání.
- Lemark uvádí 315 / 320 / 360 mm.

Zdroje si tedy odporují. Na kterém konci hlavy cívka sedí, zatím **nevíme** a pozici jsem neměnil.

**Kryt nad cívkou:** u Twinga D4F je cívka pod plastovým krytem na háčku (oscaro). U Loganu II ji kryje
skříň vzduchového filtru; samostatný kryt jsem nenašel ani nevymodeloval.

## Elektrika

| Díl | Úroveň | Zdroj | Co je ověřené / co je odhad |
| --- | --- | --- | --- |
| `Baterie` | **L3** | L1 50 Ah / 420 A, 207 × 175 × 190 (Dacia OE, [PDF jen přes vyhledávač](https://cdn.group.renault.com/dac/ro/promotii-service/BateriiOEDacia.pdf.asset.pdf/a3a1f8731c.pdf)); vlevo vedle pojistek ([fuseandrelay](https://fuseandrelay.com/?p=2606)); patka 12 Nm, svorky 8 Nm, desky 6 Nm ([renaultbook](https://www.renaultbook.ru/en/Logan/2/power/electrics/akkumulyatornaya-batareya-sistema-zaryadki)) | tvar s víkem a rukojetí; orientace delší strany a strana pólů odhad |
| `Baterie_drzak`, `Baterie_patka`, `Baterie_sroub_patky` | L1 | patka (5), šroub (4) 12 Nm (renaultbook) | tvar a místo patky odhad (klíč odhad 10 mm) |
| `Svorka_plus`, `Svorka_minus` (+ matice), `Kryt_svorky_plus` | L2 / L1 | renaultbook (krytka plus, 8 Nm, desky 6 Nm) | rozměry odhad |
| `Kabel_baterie_minus`, `Kostrici_bod_ML` | L2 | ML „battery mass“, MAS „left front side member“ ([renaultbook, kostry](https://www.renaultbook.ru/en/Logan/2/electrics/device/perechen-soedineniy-s-massoy)); svorníky na levém podélníku ([renaultbook, body](https://www.renaultbook.ru/en/Logan/2/electrics/device/kuzovnye-tochki-massy)) | přesné místo svorníku odhad |
| `Kostrici_pasek_motor` + oko, `Kostrici_bod_MHD` | L2 / L1 | MHD „engine electrical ground, left front side member“ (renaultbook) | bod přesunut na vnitřní stranu podélníku pod baterii; konec na motoru (šroub zvonu) odhad |
| `Kostrici_pasek_prevodovka` | L1 | renaultbook uvádí kostry převodovky NBA/NBB jen u robotizované | u ruční JH3 existence neověřená |
| `Pojistkova_skrin_motor` + `_viko` | L2 | vlevo vedle baterie pod plastovým víkem (fuseandrelay) | vnitřní uspořádání odhad |
| `Patice_rele_Er1..Er5`, `Patice_pojistky_Ef8..Ef13`, `Pojistka_maxi_Ef1..Ef7, Ef12` | L1 | hodnoty a funkce: fuseandrelay (Er3 20 A čerpadlo, Er5 35 A řízení motoru, Ef11 25 A, Ef12 40 A, Ef13 15 A) | **pozice uvnitř skříně odhad**; patice Er3/Er5/Ef11/Ef13 leží pod relé a pojistkami balíku RizeniMotoru |
| `Kabel_plus_pojistkova_skrin` | L1 | odhad | — |
| `Pojistkova_skrin_kabina` | L1 | F1–F39 (fuseandrelay) | místo odhad |
| `Starter`, `Starter_solenoid` | L2 / L1 | přístup shora po sundání filtru, kolík v bloku ([renaultbook](https://www.renaultbook.ru/en/Logan/2/power/electrics/snyatie-i-ustanovka-startera-dvigatel-d4f-1-2-l)) | rozměr odhad |
| `Starter_svorka_plus` (8 Nm), `Starter_svorka_buzeni` (5 Nm) | L2 | renaultbook | klíče odhad 13 / 8 mm |
| `Starter_sroub_1..3` | L1 | 44 Nm (renaultbook) | počet a místo odhad |
| `Kabel_starteru`, `Kabel_buzeni_starteru` | L2 / L1 | renaultbook (svorka (11) se odpojuje i při sundání sání) | trasa odhad |
| `Alternator`, `Alternator_remenice` | L2 / L1 | přístup zespodu přes pravý podběh, šrouby 25 Nm, B+ 21 Nm ([renaultbook](https://www.renaultbook.ru/en/Logan/2/power/electrics/snyatie-i-ustanovka-generatora-dvigatel-d4f-1-2-l)) → vpravo dole u řemene | zkrácen na 115 mm kvůli trubce měrky; rozměr odhad |
| `Alternator_svorka_B`, `Alternator_konektor`, `Alternator_sroub_1..2` | L2 | renaultbook | polohy odhad |
| `Kabel_alternatoru` | L1 | odhad | — |

## Posunute body rozhrani

| Bod | Staré (L2) | Nové (L3) | Proč / zdroj | Koho se týká |
| --- | --- | --- | --- | --- |
| `Konektor_civky` (konec větve `Svazek_k_civce`) | střed (0,25, 0,12, 0,73) | střed (0,258, 0,1235, 0,718), horní plocha 0,733 | konektor stojí svisle na cívce vedle věžiček (odhad) | RizeniMotoru: `Svazek_k_civce` teď vede přes věžičky 3 a 4 a kabely VN 3 a 4; ať přijde zboku od +Y, např. přes (0,26, 0,16, 0,74) |
| `Kostrici_bod_MHD` | (0,485, 0,60, 0,45) – mimo podélník | (0,45, 0,466, 0,455) na vnitřní straně `Podelnik_predni_L` | renaultbook: MHD na levém předním podélníku | — |
| nový `Kostrici_bod_ML` | — | (0,52, 0,5635, 0,47) na vnější straně podélníku | renaultbook: ML/MAS | — |
| `Drzak_kabelu_VN` | na víku (0,22, −0,09, 0,75) | nad sacím potrubím X 0,335, Y −0,192…0,098, Z 0,745 | renaultbook: kabely VN se odepínají ze sacího potrubí | PalivoLPG (sací potrubí) |
| `Alternator` | střed Y −0,19, délka 130 mm | střed Y −0,1975, délka 115 mm | v L2 zasahoval do trubky měrky oleje | MotorChlazeni (řemen beze změny) |

## Kolize s díly jiných balíků (k opravě jinde)

- `Odvetrani_prevodovky` (PrevodovkaVyfuk) prochází blokem cívky a kabely VN 1 a 4. Podle renaultbooku vede do skříně filtru, trasa je odhad, ať jde mimo cívku.
- `Odvetrani_klikove_skrine` (MotorChlazeni) leží přes kabel VN 1. To odpovídá zdroji: hadice (2) se při výměně cívky odsouvá. Fotka rozhodne.
- `Svazek_k_civce` (RizeniMotoru): viz tabulka výše.
- `Svetlomet_L` (InterierSvetla) zasahuje shora do předního horního rohu baterie (o 4,5 cm).
  - Rozměry baterie jsou ze zdroje, takže je nejspíš příliš nízko nebo daleko vzadu světlomet.
  - Druhá možnost: baterie leží delší stranou napříč.
- Záměrné průniky:
  - svíčky a koncovky ve studnách (`Hlava_valcu`, `Kryt_vahadel` a `Studna_svicky` jsou plné bloky; studna by u MotorChlazeni měla být díra Ø ~30 mm hluboká ~115 mm);
  - řemenice alternátoru na řemenu;
  - šroub startéru v přírubě zvonu;
  - svorník MHD v podélníku.

## Co rozhodne jen fotka skutečného auta

1. Na kterém konci hlavy je blok cívky a jak vedou VN kabely (délky ze zdrojů si odporují). Je cívka zakrytá?
2. Uspořádání pojistek a relé ve skříni: vylisek na spodní straně víka, kde jsou Er3 a Er5.
3. Štítek baterie: 50 Ah 207 mm, nebo 60 Ah 242 mm. Strana pólů a jak je baterie otočená.
4. Kde je kostřicí pásek motoru přišroubovaný na motoru a kde na podélníku. Má ruční převodovka vlastní pásek?
5. Značka a typ svíček ve voze (LZKAR7B, nebo jiné) a hloubka studny.
