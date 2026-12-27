# L4 Motor, Chlazení, Zapalování: kontrola podle fotek (2026-12-20)

Modul `scripts/L4_Motor.py` (`apply()`), pomocné soubory v `kamery/overeni/Motor/`.
Porovnání po úpravě: `kamery/overeni/L4_Motor_19.jpg`, `_30.jpg`, `_33.jpg`, `_34.jpg` (před úpravou: `pred_Motor_33.jpg`, `pred_Motor_34.jpg`).
Body jsou triangulované příkazem `overeni.py tri` z kamer 19, 28, 30–35.

## Posun celého motoru: o 4 cm níž (jen Z)

**Celá skupina motoru je posunutá o −4 cm ve svislém směru (Z). V X a Y se nehýbe.**

Co se posunulo:
- všechny objekty kolekcí `Motor` a `Zapalovani`, včetně pravého uložení motoru, levého uložení převodovky, svíček, kabelů VN a cívky;
- díly `Chlazeni` přišroubované k motoru: vodní komora a termostat, vodní čerpadlo s řemenicí, vstupní trubka čerpadla a spony u motoru;
- hadice chlazení (horní, dolní, expanzní a obě hadice topení): posunul se jen konec u motoru;
- zadní táhlo motoru (`Tahlo_motoru_zadni`, `Srouby_tahla`): posunul se jen konec u motoru, konec u podvozku zůstal.

Proč:

| Prvek | Rozdíl proti modelu v Z | Rozdíl v X / Y | Poznámka |
| --- | --- | --- | --- |
| víčko oleje | −5,4 cm | −6,5 / −8 cm | 7 fotek, chyba paprsku do 1 cm |
| rukojeť měrky | −5,3 cm | −7,7 / −6 cm | 6 fotek, chyba paprsku do 1 cm |
| šrouby na konzole pravého uložení | −2,5 až −4 cm | asi 0 / −1,5 cm | 4–5 fotek, detailní fotky spolu ladí jen na 2–3 cm |
| přední okraj krytu filtru | horní plocha v z 0,705–0,739 | | víko ventilů v modelu sahalo do z 0,74 až k x 0,31, takže kryt i rukojeť měrky ležely uvnitř motoru |

- Ve svislém směru jsou všechny prvky níž (o 2,5 až 5,5 cm), proto posun o 4 cm (přesnost ±2 cm).
- V X a Y se prvky neshodují: uložení sedí, víčko a měrka jsou mimo o 6–8 cm. Ty jsou proto opravené každé zvlášť.
- Střed krytu filtru v Y (−0,05) odpovídá středu hlavy v modelu (−0,057), což také mluví proti posunu v Y.

**Co je potřeba od jiných oblastí:** díly přišroubované k motoru se musí posunout o stejný vektor (0, 0, −0,04). Jde o:
- převodovku se spojkou a poloosy;
- sání, škrticí klapku, vstřikovače a palivovou lištu (benzín i LPG);
- výfukové svody, katalyzátor a horní lambda sondu;
- alternátor s držákem a startér;
- snímače a kabelové svazky na motoru (RizeniMotoru, Elektrika).

Pokud hlavní session posun nepřijme, stačí v `apply()` vynechat `engine_group()`. Víčko, měrka a nádržka mají cílové body zadané absolutně, takže sednou i bez posunu motoru.

## Tabulka dílů

| Díl | Fotky | Stav | Přesnost | Poznámka |
| --- | --- | --- | --- | --- |
| Blok, hlava, kryt ventilů, rozvody, řemenice, řemeny, olejová vana, setrvačník (`Motor`) | 19, 28, 30, 31, 33, 34, 35 | opraveno o −4 cm v Z (celý motor) | ±2 cm v Z, v X/Y neověřeno | Pod krytem filtru nejsou vidět. Posun je odvozený z víčka, měrky, uložení a krytu. |
| Víčko plnicího hrdla oleje + hrdlo | 19, 28, 30, 31, 33, 34, 35 | opraveno: celkem (−6,5, −8,0, −5,4) cm, střed víčka nahoře (0,280, −0,332, 0,741) | 1 cm | Hrdlo je posunuté s víčkem jako celek. Víčko sedí v černém trychtýři u konce rozvodů, hned vedle konzoly pravého uložení. Napojení hrdla do hlavy není vidět. |
| Měrka oleje (rukojeť) | 28, 30, 31, 33, 34, 35 | opraveno: celkem (−7,7, −6,0, −5,3) cm, střed rukojeti nahoře (0,293, −0,150, 0,700) | 1 cm | Rukojeť je ve výřezu přední hrany krytu. Posun z `Fotky_L4.dipstick()` (y −0,09) byl odhad a byl o 6 cm vedle. |
| Měrka oleje (trubka) | – | horní konec napojený na rukojeť, spodek posunutý s motorem | odhad | Trasa mezi rukojetí a blokem není vidět. |
| Pravé uložení motoru (`Ulozeni_motoru_prave`, `Drzak_…`, `Srouby_…`) | 19, 28, 30, 31, 34 | posunuto s motorem o −4 cm; šrouby jsou teď v z 0,756 (fotky 0,75–0,77) | 2–3 cm | Litá konzola s logem Renault a dvěma šrouby je vidět vedle víčka oleje. |
| Levé uložení převodovky (`Ulozeni_prevodovky_leve`, `Srouby_ulozeni_leve`) | – | posunuto s motorem a stlačeno ve výšce: uložení z 0,467–0,500, matice z 0,500–0,508 (dřív 0,50–0,568, tedy 4–5 cm v baterii) | nejde ověřit | Leží pod podložkou baterie (spodek z 0,511, baterie je pevný bod). Podle renaultbooku je k uložení přístup jen po vyndání baterie. X/Y beze změny: sedí na svornících převodovky (z 0,465–0,498) a sahá k podélníku (y 0,50). Ověřeno přes `bbox --module L4_Motor,L4_Podvozek`. |
| Zadní táhlo | – | posunut konec u motoru | nejde ověřit | Na fotkách není vidět. |
| Expanzní nádržka + víčko | 19, 30, 33, 34 | opraveno o (−2,5, −0,9, +2,6) cm proti odhadu z `Fotky_L4`; víčko nahoře (0,105, −0,629, 0,846) | 1 cm | Na fotkách 30 a 34 obrys sedí. Model nádržky je trochu užší než skutečná. |
| Hadice expanzní (k čerpadlu) | – | konec u nádržky přitažený k nádržce, konec u čerpadla posunutý s motorem | odhad | Trasa není vidět. |
| Hadice odvzdušnění (chladič → nádržka) | – | konec u nádržky přitažený k nádržce | odhad | Od přesunu nádržky ve `Fotky_L4` visel 15 cm od ní. |
| Chladič, ventilátor, kryt ventilátoru | 33, 36 | nejde ověřit | – | Chladič je schovaný pod předním krytem se štítky. Fotka 36 je výstražný štítek na tomto krytu, ne štítek chladiče: ventilátor se může rozběhnout i po vypnutí motoru, klimatizace R134a, díl 97818 1246 R. Elektrický ventilátor a klimatizace jsou tím potvrzené, rozměry chladiče ne. |
| Horní a dolní hadice chladiče | – | jen konec u motoru posunutý s motorem | nejde ověřit | Na fotkách nejsou vidět. |
| Vodní komora a termostat, vodní čerpadlo | – | posunuto s motorem | nejde ověřit | Schované pod krytem a za rozvody. |
| Hadice topení a T-kusy LPG | – | jen konec u motoru posunutý s motorem | nejde ověřit | |
| Svíčky 1–4 (`Svicka_*`, `Svicka_zavit_*`, `Koncovka_VN_*`) | – | posunuto s hlavou o −4 cm, jména beze změny | nejde ověřit | Vůči hlavě se nezměnily, takže pro návod na výměnu svíček zůstávají konzistentní. |
| Kabely VN (`Kabel_VN_1–4`, `Drzak_kabelu_VN*`, koncovky u cívky) | 33, 34 | posunuto s motorem o −4 cm, trasa beze změny | trasa nesedí, viz níže | Na fotkách je jen jejich zadní část, cíl ani cívka vidět nejsou. |
| Zapalovací cívka | – | posunuto s motorem, poloha jinak beze změny | nejde ověřit | Je pod krytem filtru a na žádné fotce není vidět. |
| Vysoušeč a potrubí klimatizace | 19, 30, 31, 34 | beze změny | vysoušeč 10–18 cm | Přidala je `Fotky_L4.aircon()`, stav viz `L4_Fotky.md`. `Klimatizace_potrubi_k_vyparniku` vede v modelu šikmo nahoru k přepážce, na fotkách tak nevede. Opravu nechávám autorovi `aircon()`. |

## Co zůstalo otevřené

1. **Kabely VN.** Na fotkách 33 a 34 vycházejí čtyři kabely zpod zadní hrany krytu filtru, ve dvou dvojicích, a vedou dozadu přes sací potrubí. Triangulace (chyba 1–3 cm):
   - ohyby nahoře: dvojice u y ≈ −0,21 / −0,19 v (x ≈ −0,02, z ≈ 0,78–0,79) a dvojice u y ≈ −0,11 / −0,09 v (x ≈ −0,08, z ≈ 0,745);
   - v modelu vedou po víku ventilů k držáku v x 0,11 a k cívce na straně převodovky.

   Kam kabely na fotkách pokračují (cívka), není vidět, proto trasu neměním. Pomohla by fotka pod kryt filtru nebo shora za sání.
2. Posun motoru v X a Y fotky nerozhodnou. Víko ventilů a hlava jsou pod krytem. Víčko a měrka by vyžadovaly asi −7 cm v X i Y, uložení nic. Možné vysvětlení je náklon motoru nebo jiná délka hlavy, ověřit to jde jen fotkou bez krytu.
3. Rozdíl −4 cm v Z znamená, že uložení motoru z katalogu bylo vysoko. Po posunu stojí spodek olejové vany v z 0,222.
4. Chladič a ventilátor nejdou z fotek ověřit, chybí na ně pohled.

## Co je potřeba od jiných oblastí

- Všechny díly přišroubované k motoru posunout o (0, 0, −0,04) m, seznam je výše. Jinak se rozpojí převodovka, sání, výfuk, alternátor a startér.
- Kryt vzduchového filtru (oblast sání a filtru): podle triangulace leží níž a je skloněný:
  - přední horní hrana v z 0,705–0,739 a x ≈ 0,27–0,30;
  - zadní pravý roh (0,148, −0,288, 0,836);
  - Torx šroub krytu vpravo vzadu ≈ (0,15, −0,31, 0,79–0,81).

  Výřez pro měrku musí být u y −0,15.
- Klimatizace: trasa `Klimatizace_potrubi_k_vyparniku` (viz tabulka).
