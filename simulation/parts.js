/* Czech names and explanations of the parts, with live values.
   [pattern, name, what it does, live value (car, match) or null, origin of the live value] */
'use strict';
{
  const n = (x, d = 0) => (+x || 0).toLocaleString('cs-CZ', { minimumFractionDigits: d, maximumFractionDigits: d });
  const cy = (c, m) => c.cyl[+m[1] - 1], bar = p => n(p / 1e5, 1) + ' bar', C = k => n(k - 273) + ' °C';
  const phase = q => q.deg < 180 ? 'rozpíná (pracuje)' : q.deg < 360 ? 'vytlačuje spaliny' : q.deg < 540 ? 'nasává' : 'stlačuje';
  const calc = 'Hodnota z výpočtu.', meas = 'Nastaveno podle jízdy tohoto auta.';
  window.fmt = n; window.phase = phase;
  const WI = { FL: 0, FR: 1, RL: 2, RR: 3, L: 2, R: 3, left: 0, right: 1 }, WN = ['levé přední', 'pravé přední', 'levé zadní', 'pravé zadní'], wh = (c, m) => c.wh[WI[m[1]]], ABS = ['', ', ABS drží tlak', ', ABS pouští tlak', ', ABS vrací tlak'];
  const est = 'Hodnota z výpočtu, tuhosti a rozměry válečků jsou odhad.';
  window.ORIGIN = { f: 'Vzhled a místo podle fotek tvého auta.', b: 'Přesný typ podle fotky tvé baterie.', p: 'Místo podle fotek tvého auta, tvar podle katalogu nebo odhadu.', k: 'Podle katalogu nebo dílenského návodu k tomuhle modelu, na tvém autě neověřeno.', v: 'Vrtání, zdvih nebo uspořádání podle podkladů k motoru, tvar dílu je odhad.', m: 'Dílenský návod k modelu ten díl uvádí. Tvar a přesné místo jsou odhad.', o: 'Odhad podle obvyklé konstrukce, na tvém autě neověřeno.', u: 'Kde přesně na autě je, nevím. Na fotkách není vidět, tady je umístěný odhadem.' };
  window.PARTS = [
    [/^Brake_pad_(?:inner|outer)_(FL|FR)/, 'Brzdové destičky', 'Tlak kapaliny je přitiskne z obou stran na kotouč. Vůle je tu zvětšená na 2 mm, aby byl pohyb vidět, ve skutečnosti jsou to desetiny milimetru.', (c, m) => `Tlak ${bar(wh(c, m).p)}, brzdí momentem ${n(wh(c, m).B)} Nm${ABS[wh(c, m).abs]}`, est],
    [/^(?:Caliper_piston|Caliper|Guide_pins_caliper|Bracket_caliper)_(FL|FR)/, 'Brzdový třmen', 'Píst tlačí vnitřní destičku, celý třmen se přitom posune po čepech a přitáhne i vnější. Když čepy zatuhnou, brzdí a sjíždí se jen jedna strana.', (c, m) => `Tlak ${bar(wh(c, m).p)}${ABS[wh(c, m).abs]}`, est],
    [/^Brake_disc_(FL|FR)/, 'Brzdový kotouč', 'Točí se s kolem, destičky ho svírají a pohyb auta se mění na teplo.', (c, m) => `${C(wh(c, m).T)}, brzdí ${n(wh(c, m).B)} Nm`, est],
    [/^Brake_shoe_(?:front|rear)_(RL|RR)/, 'Brzdové čelisti', 'Váleček nahoře je roztáhne proti bubnu. Stejné čelisti přitahuje i lanko ruční brzdy. Pohyb je pro názornost zvětšený.', (c, m) => `Tlak ${bar(wh(c, m).p)}${c.hand ? ', ruční brzda zatažená' : ''}`, est],
    [/^Brake_drum_(RL|RR)/, 'Brzdový buben', 'Točí se se zadním kolem, čelisti se do něj opírají zevnitř.', (c, m) => `${C(wh(c, m).T)}, brzdí ${n(wh(c, m).B)} Nm`, est],
    [/^Brake_wheel_cylinder_(RL|RR)/, 'Brzdový váleček', 'Kapalina v něm rozhání dva písty a ty čelisti.', (c, m) => `Tlak ${bar(wh(c, m).p)}`, est],
    [/^(?:Brake_piping|Brake_hose)_(?:arm_)?(FL|FR|RL|RR)/, 'Brzdové vedení', 'Trubka a hadice s brzdovou kapalinou. Kapalina se skoro nestlačí, takže tlak přijde ke kolu hned.', (c, m) => `Tlak ${bar(wh(c, m).p)}`, est],
    [/^Brake_piping_HV/, 'Trubka od hlavního válce k ABS', 'Vede tlak od pedálu do jednotky ABS. Dvě trubky jsou dva nezávislé okruhy.', c => `Tlak ${bar(c.pMC)}`, est],
    [/^Brake_booster|^Check_valve_booster|^Hose_vacuum/, 'Posilovač brzd', 'Uvnitř je membrána. Z jedné strany je podtlak ze sání, z druhé pustí pedál vzduch, a ten přidá sílu. Po vypnutí motoru vystačí na pár sešlápnutí, pak pedál ztvrdne.', c => `Podtlak ${n((c.amb.p - c.pb) / 1000)} kPa, přidává ${n(c.assist)} N`, est],
    [/^Brake_master/, 'Hlavní brzdový válec', 'Mění sílu pedálu a posilovače na tlak kapaliny.', c => `Tlak ${bar(c.pMC)}`, est],
    [/^ABS_unit|^Connector_ABS_unit|^Bracket_ABS/, 'Jednotka ABS', 'Čte otáčky všech kol. Když se některé začne blokovat, jeho ventil pustí tlak a zase ho vrátí.', c => c.absOn ? 'Zasahuje: ' + c.wh.map((q, i) => q.abs ? WN[i] : '').filter(Boolean).join(', ') : 'Hlídá, nezasahuje', 'Prahy zásahu jsou odhad. Stabilizace ESC v simulaci není.'],
    [/^(?:Sensor_ABS|Reluctor_ring_ABS|Cable_sensor_ABS|Bolt_sensor_ABS|Connector_sensor_ABS)_(FL|FR|RL|RR)/, 'Snímač otáček kola', 'Počítá zuby kroužku a hlásí jednotce ABS, jak rychle se kolo točí.', (c, m) => `Kolo ${n(Math.abs(wh(c, m).w) * 9.549)} ot./min`, calc],
    [/^(Lever_handbrake|Cable_handbrake|Equaliser|Adjuster_nut|End_cable|Spacer_adj)/, 'Ruční brzda', 'Páka přes dvě lanka přitáhne čelisti v zadních bubnech. S kapalinou nemá nic společného.', c => c.hand ? 'Zatažená' : 'Povolená', 'Síla ruční brzdy je odhad.'],
    [/^Steering_wheel/, 'Volant', 'Přes hřídel a kloub točí pastorkem v hřebenu.', c => `Natočený o ${n(Math.abs(c.sw) * 57.3)}°, kola ${n(Math.abs(c.dl[0]) * 57.3, 1)}° a ${n(Math.abs(c.dl[1]) * 57.3, 1)}°`, 'Rozměry řízení podle katalogu hřebenu, délky ramen z modelu.'],
    [/^(Steering_column|Intermediate_shaft|Universal_joint|Grommet_intermediate|Bolt_universal)/, 'Hřídel řízení', 'Spojuje volant s hřebenem, klouby jí dovolí zalomit se kolem pedálů.', c => `Natočená o ${n(Math.abs(c.sw) * 57.3)}°`, calc],
    [/^(Rack_steering|Pinion_steering|Pipes_rack|Boot_seal_rack|Fitting_(pressure|return)_rack|Clip_rack)/, 'Hřeben řízení', 'Pastorek posouvá ozubenou tyč do stran a olej z čerpadla posilovače jí pomáhá.', c => `Posunutý o ${n(Math.abs(c.rack) * 1000)} mm, pomáhá tlak ${n(c.psP / 1e5)} bar`, 'Tlak je odhad.'],
    [/^(?:Tie_rod|Rod_end|Lock_nut_rod|Ball_joint_end|Nut_pin_end)_(FL|FR)/, 'Spojovací tyč řízení', 'Přenáší pohyb hřebenu na kolo. Vůle v jejím čepu je cítit ve volantu.', (c, m) => `Kolo natočené o ${n(Math.abs(c.dl[WI[m[1]]]) * 57.3, 1)}°`, calc],
    [/^(?:Power_steering|Pulley_power|Bracket_power)/, 'Čerpadlo a okruh posilovače řízení', 'Čerpadlo žene olej do hřebenu a pohání ho dlouhý řemen od kliky. Při otáčení volantem na místě motor citelně zatíží.', c => `Tlak ${n(c.psP / 1e5)} bar`, 'Tlak je odhad.'],
    [/^(?:Spring|Cup_spring|Upper_seat_spring)_(?:front|rear)_(FL|FR|L|R)/, 'Pružina', 'Nese váhu auta a dovolí kolu uhnout nerovnosti.', (c, m) => `Kolo je o ${n(Math.abs(wh(c, m).u) * 1000)} mm ${wh(c, m).u >= 0 ? 'výš' : 'níž'} než v klidu, nese ${n(wh(c, m).N / 9.81)} kg`, 'Tuhost pružin je odhad.'],
    [/^(?:Damper|Damper_rod|Fork_damper|Bump_stop\w*)_(?:front|rear)?_?(FL|FR|L|R)/, 'Tlumič', 'Bez něj by se auto na pružinách dlouho houpalo.', (c, m) => `Pohybuje se rychlostí ${n(Math.abs(wh(c, m).vz - c.vb), 2)} m/s`, 'Tlumení je odhad.'],
    [/^(Anti_roll|Link_rod_anti|Bush_anti|Caliper_bush_anti)/, 'Stabilizátor', 'Tyč spojuje obě přední kola. V zatáčce se zkroutí a brání náklonu.', c => `Karoserie nakloněná o ${n(Math.abs(c.rol) * 57.3, 1)}°`, 'Tuhost je odhad.'],
    [/^(?:Lower_arm|Ball_joint|Steering_knuckle|Bushing_arm\w*|Hub_front|Flange_hub|Bearing_front)_(FL|FR)/, 'Zavěšení předního kola', 'Rameno vede kolo dole, tlumič nahoře. Kolem čepu se kolo natáčí.', (c, m) => `Kolo nese ${n(wh(c, m).N / 9.81)} kg`, calc],
    [/^(?:Arm_rear|Flange_arm|Mount_arm_rear|Bushing_arm|Rear_beam|Pin_hub|Cap_hub|Nut_hub)(?:_(RL|RR|L|R))?$/, 'Zadní náprava', 'Dvě ramena spojená příčkou, která se při naklonění zkroutí.', null, ''],
    [/^(?:Tyre|Wheel_rim|Wheel_bolts|Hubcap|Inflation_valve)_(FL|FR|RL|RR)/, 'Kolo', 'Jediné místo, kterým se auto drží silnice. Přední kola táhnou, zadní se jen točí.', (c, m) => `${n(Math.abs(wh(c, m).w) * 9.549)} ot./min, prokluz ${n(Math.abs(wh(c, m).sx) * 100, 1)} %, nese ${n(wh(c, m).N / 9.81)} kg`, 'Přilnavost suché silnice je odhad.'],
    [/^Oil_(pump|strainer|gallery)|^Body_oil/, 'Olejové čerpadlo a kanály', 'Čerpadlo sedí přímo na klice, nemá řetěz ani řemen. Olej nasaje sítkem z vany a tlačí ho přes filtr k ložiskům kliky, k vačce a vahadlům.', c => `${n(c.oilP, 1)} bar${c.w > 3 && c.oilFill < .95 ? ', kanály se teprve plní' : ''}${c.oilBy > 0 ? ', přepouští pojistný ventil' : ''}`, 'Dílenský návod: teplý motor asi 0,8 bar na volnoběh a 3,5 bar při 4 000 ot./min. Průběh mezi tím je výpočet.'],
    [/^Sensor_knock|^Connector_knock|^Harness_to_knock/, 'Snímač klepání', 'Poslouchá blok motoru. Když směs klepne, jednotka zpozdí jiskru.', c => c.kret > .1 ? `Slyšel klepání, předstih ubraný o ${n(c.kret, 1)}°` : `Klid, nejvyšší válec je na ${n(Math.max(...c.cyl.map(q => q.knock || 0)) * 100)} % meze`, 'Mez je nastavená tak, aby předstih naměřený na tomhle autě za mírného dne neklepal.'],
    [/^(Breather|Hose_breather_block|Separator|Clamp_breather)(?!_tank|_filler|_gear)/, 'Odvětrání motoru', 'Kolem pístů vždycky trochu plynu unikne pod ně. Tudy se vrací do sání, aby se v motoru nehromadil tlak a neteklo to těsněními.', c => `Kolem pístů uniká ${n(c.blow * 6e4, 1)} g/min`, 'Množství je odhad.'],
    [/^(Canister|Valve_breather_can|Hose_purge|Hose_breather_tank)/, 'Pohlcovač benzinových par', 'Zachytí výpary z nádrže. Za jízdy jednotka otevře ventil a motor je spálí, proto na chvíli ubere vstřik.', c => `Naplněný na ${n(c.can * 100)} %, ventil otevřený na ${n(c.purge * 100)} %`, 'Odhad.'],
    [/^Aircon_(compressor|clutch|swash)/, 'Kompresor klimatizace', 'Leží nahoře vpředu na motoru pod přední hranou krytu filtru. Řemenice se točí pořád, hřídel až když ji elektromagnetická spojka přitáhne.', c => c.acOn ? `Pracuje, bere motoru ${n(CarSys.belt(c), 1)} Nm` : c.ac ? 'Spojka rozpojená, je dost chladno' : 'Vypnutý', 'Místo podle fotek, vnitřek a tlaky jsou odhad.'],
    [/^Aircon_(condenser|hose_discharge|pipe_liquid)/, 'Horká strana klimatizace', 'Stlačené chladivo tu odevzdá teplo vzduchu před chladičem a zkapalní.', c => `Tlak ${n(c.pHi / 1e5, 1)} bar`, 'Tlak je odhad.'],
    [/^Aircon/, 'Studená strana klimatizace', 'Chladivo se za ventilem rozepne, ve výparníku prochladne vzduch do kabiny a přes hliníkovou nádobku se vrací do kompresoru.', c => `Tlak ${n(c.pLo / 1e5, 1)} bar, výparník ${C(c.Tev)}`, 'Hodnoty jsou odhad.'],
    [/^(Heater_core|Clamp_heater|Hose_heater|T_piece)/, 'Topení', 'Malý chladič v kabině. Hřeje kapalinou z motoru, proto studený motor netopí.', c => `Vzduch do kabiny ${C(c.Tout)}, kapalina ${C(c.cool)}`, calc],
    [/^Blower/, 'Ventilátor kabiny', 'Žene vzduch přes výparník a topení do kabiny.', c => c.blower ? `Stupeň ${c.blower}` : 'Stojí', ''],
    [/^(Accessory_belt_alt)/, 'Řemen alternátoru', 'Krátký řemen se třemi žebry, jen klika a alternátor. Když praskne, rozsvítí se baterie a auto dojede jen na to, co v ní zbylo.', c => `Klika ${n(c.rpm)} ot./min`, 'Že jsou řemeny dva, je z katalogu dílů pro tenhle motor s klimatizací. Vedení je odhad.'],
    [/^(Accessory_belt|Tensioner_wheel_acc|Pulley_crank)/, 'Dlouhý řemen', 'Čtyři žebra: klika, posilovač řízení, kompresor klimatizace a napínací kladka. Když praskne, volant ztěžkne a klimatizace nechladí, dobíjí se dál.', c => `Klika ${n(c.rpm)} ot./min, bere motoru ${n(c.TB || 0, 1)} Nm`, 'Délka a pohon podle katalogu. Kde přesně je čerpadlo a kladka, není na fotkách vidět.'],
    [/^Starter_(armature|pinion)|^Flywheel_ring/, 'Pastorek startéru a věnec', 'Při startu pastorek vyjede do věnce na setrvačníku a roztočí kliku. Pak se zasune zpět.', c => c.cranking ? 'V záběru' : 'Zasunutý', calc],
    [/^Alternator_rotor/, 'Rotor alternátoru', 'Elektromagnet, který se točí uvnitř vinutí.', c => `${n(c.rpm * 2.05)} ot./min, ${n(c.I.alt)} A`, calc],
    [/^Gearbox_reverse/, 'Zpátečka', 'Vložené kolo mezi oběma hřídelemi obrátí směr otáčení. Zpátečka nemá synchronizaci, proto musí auto stát, jinak zachroupe.', c => c.gear < 0 ? 'Zařazená' : 'Vložené kolo je odsunuté', 'Počty zubů podle příbuzné převodovky, na tomhle autě neověřeno.'],
    [/^Gearbox_synchro_(\d)/, 'Synchronizační kroužek $1. stupně', 'Mosazný kroužek třením srovná otáčky, teprve pak objímka zapadne.', (c, m) => c.gear === +m[1] ? 'Přitlačený' : 'Volný', 'Tvar je odhad.'],
    [/^Differential_(side|pinion)/, 'Kola uvnitř diferenciálu', 'Rovně se točí všechna jako jeden kus. V zatáčce se malá kola odvalují a dovolí vnějšímu kolu jet rychleji.', c => `Levé kolo ${n(Math.abs(c.wh[0].w) * 9.549)}, pravé ${n(Math.abs(c.wh[1].w) * 9.549)} ot./min`, calc],
    [/^(Control_unit_body|Lever_switch)/, 'Řízení světel a stěračů', 'Páčky pod volantem dají povel, jednotka v kabině sepne proud.', c => `${['Světla vypnutá', 'Obrysová světla', 'Potkávací světla', 'Dálková světla'][c.lamps]}${c.blink ? ', bliká' : ''}`, ''],
    [/^Immobiliser/, 'Imobilizér', 'Cívka kolem spínací skříňky přečte čip v klíči. Bez něj jednotka nepustí palivo ani jiskru.', c => ['Klíč není otočený', 'Čte klíč', 'Klíč poznal, start povolen'][c.immo], 'Doba čtení je odhad.'],
    [/^Airbag/, 'Airbag', 'V simulaci je jen na svém místě, nárazy se nepočítají.', null, ''],
    [/^Horn/, 'Klakson', 'V simulaci nehouká.', null, ''],
    [/^(Headlamp|Light_rear|Side_repeater|Third_brake)/, 'Světla', 'Svítí podle přepínačů pod obrázkem, brzdová podle pedálu.', c => c.brake > .02 ? 'Brzdová svítí' : c.lamps ? 'Zapnutá' : 'Vypnutá', ''],
    [/iper/, 'Stěrače', 'Motorek přes táhla mění otáčení na kývání. Po vypnutí dojede do klidové polohy.', c => c.wipA > .02 || c.wipRA > .02 ? 'Stírají' : 'Stojí', ''],
    [/^Gear_lever|^Cable_shift/, 'Řadicí páka', 'Přes dvě lanka posouvá objímky v převodovce. Pro zpátečku se zvedá kroužek pod hlavicí.', c => c.wantGear < 0 ? 'Zpátečka' : c.wantGear ? `${c.wantGear}. stupeň` : 'Neutrál', 'Poloha zpátečky v kulise je odhad, čeká na fotku hlavice.'],
    [/^Piston_(\d)/, 'Píst $1', 'Tlak hořícího plynu ho tlačí dolů, ojnice z toho dělá otáčení kliky.', (c, m) => `Tlak nad pístem ${bar(cy(c, m).p)}, válec ${phase(cy(c, m))}`, calc],
    [/^Ring_set_piston_(\d)/, 'Pístní kroužky válce $1', 'Těsní píst ve válci a stírají olej ze stěn.', (c, m) => `Těsní proti tlaku ${bar(cy(c, m).p)}`, calc],
    [/^Piston_pin_(\d)/, 'Pístní čep $1', 'Kloub mezi pístem a ojnicí.', null, ''],
    [/^Connecting_rod_(\d)/, 'Ojnice $1', 'Spojuje píst s klikou.', (c, m) => `Moment tohoto válce na klice ${n(cy(c, m).M || 0)} Nm`, calc],
    [/^Crankshaft/, 'Kliková hřídel', 'Mění pohyb pístů nahoru a dolů na otáčení. Za dvě otáčky zapálí každý válec jednou, v pořadí 1, 3, 4, 2.', c => `${n(c.rpm)} ot./min, ${n(c.tq)} Nm`, calc],
    [/^Camshaft/, 'Vačková hřídel', 'Vačky přes vahadla otevírají ventily. Točí se poloviční rychlostí než klika.', c => `${n(c.rpm / 2)} ot./min`, calc + ' Tvar vaček je odhad.'],
    [/^Valves_intake_(\d)/, 'Sací ventily válce $1', 'Pouštějí do válce vzduch s palivem.', (c, m) => `Otevřené o ${n(cy(c, m).li * 1000, 1)} mm, proudí ${n(cy(c, m).fi * 1000, 1)} g/s`, calc + ' Zdvih je odhad.'],
    [/^Valves_exhaust_(\d)/, 'Výfukové ventily válce $1', 'Pouštějí spaliny z válce do svodů.', (c, m) => `Otevřené o ${n(cy(c, m).le * 1000, 1)} mm, proudí ${n(cy(c, m).fe * 1000, 1)} g/s`, calc + ' Zdvih je odhad.'],
    [/^(Rocker_(in|ex)|Shaft_rocker|Adjusting)/, 'Vahadla ventilů', 'Páka, která přenáší pohyb vačky na ventily.', null, ''],
    [/^Springs_valve/, 'Ventilové pružiny', 'Zavírají ventily, jakmile je vačka pustí.', null, ''],
    [/^Combustion_chamber_(\d)/, 'Spalovací prostor $1', 'Tady směs hoří.', (c, m) => `${bar(cy(c, m).p)}, ${C(cy(c, m).T)}, shořelo ${n(cy(c, m).x * 100)} %`, calc],
    [/^Cylinder_block/, 'Blok motoru', 'Drží válce a kliku, kolem válců proudí chladicí kapalina.', c => `Kapalina ${C(c.cool)}`, calc],
    [/^Cylinder_head|^Head_gasket/, 'Hlava válců', 'Jsou v ní kanály, ventily, vačková hřídel a svíčky.', null, ''],
    [/^Spark_plug_(?:thread_)?(\d)|^Spark_plug_well_(\d)/, 'Zapalovací svíčka', 'Jiskrou zapálí stlačenou směs.', c => `Předstih ${n(c.adv, 1)}° před horní úvratí`, meas],
    [/^HT_lead_(\d)|^HT_boot_coil_(\d)/, 'Zapalovací kabel', 'Vede vysoké napětí z cívky do svíčky.', c => c.running ? `${n(c.rpm / 60, 1)} jiskry za sekundu` : 'Bez napětí', calc],
    [/^Ignition_coil|^Coil_|^Connector_coil/, 'Zapalovací cívka', 'Z 12 voltů udělá tisíce voltů. Jiskří po dvojicích 1 a 4, 2 a 3: jedna jiskra zapálí, druhá přijde naprázdno do výfuku.', c => `Předstih ${n(c.adv, 1)}°`, meas],
    [/^Injector_(\d)/, 'Vstřikovač benzinu $1', 'Vstříkne benzin na zavřené sací ventily. Dávku určuje doba otevření.', (c, m) => c.fuel === 'lpg' ? 'Na LPG stojí' : c.cut ? 'Vypnutý, motor brzdí' : `Otevřen ${n(c.inj, 1)} ms, dávka ${n(cy(c, m).target * 1e6, 1)} mg`, calc],
    [/^LPG_injector_(\d)|^LPG_nozzle_(\d)/, 'Vstřikovač LPG', 'Pouští plyn do sacího potrubí svého válce.', c => c.fuel === 'lpg' ? `Otevřen ${n(c.inj, 1)} ms` : 'Na benzin stojí', calc],
    [/^LPG_tank|^LPG_multiv/, 'Nádrž LPG', 'Kapalný plyn pod tlakem v jamce rezervy.', null, ''],
    [/^LPG_reducer/, 'Výparník LPG', 'Kapalný plyn se tu teplem chladicí kapaliny odpaří a sníží se mu tlak.', c => `Kapalina ${C(c.cool)}; na plyn se přepíná nad 40 °C`, 'Teplota přepnutí je odhad.'],
    [/^LPG_/, 'Díl zařízení na LPG', 'Druhý palivový systém: nádrž, výparník, filtr a vlastní vstřikovače.', c => c.fuel === 'lpg' ? 'Pracuje' : 'Vypnuto, jede se na benzin', ''],
    [/^Fuel_pump/, 'Palivové čerpadlo', 'V nádrži tlačí benzin k motoru.', c => c.pump ? `Běží, tlak ${n(c.railP, 1)} bar` : 'Stojí', 'Tlak je odhad.'],
    [/^Fuel_tank/, 'Palivová nádrž', 'Zásoba benzinu, uvnitř je čerpadlo.', null, ''],
    [/^Fuel_(rail|line|filter)/, 'Přívod benzinu', 'Vede benzin od čerpadla ke vstřikovačům.', c => `Tlak ${n(c.railP, 1)} bar`, 'Tlak je odhad.'],
    [/^Throttle_/, 'Škrticí klapka', 'Pouští do motoru vzduch. Pedál s ní není spojen lankem, otáčí ji motorek podle řídicí jednotky.', c => `Snímač ukazuje ${n(c.thr, 1)} %, proudí ${n(c.airRate * 3600)} kg/h`, meas + ' Při plném plynu ji jednotka do 3 000 ot./min otevře jen asi na polovinu.'],
    [/^Intake_plenum/, 'Sací potrubí', 'Společný prostor za klapkou. Podtlak v něm říká, jak moc je motor přiškrcený.', c => `Tlak ${n(c.map)} kPa (venku ${n(c.amb.p / 1000)})`, 'Porovnáno s jízdou tohoto auta.'],
    [/^Intake_runner_(\d)|^Port_intake_(\d)/, 'Sací kanál', 'Vede vzduch z potrubí k sacím ventilům jednoho válce. Sloupec vzduchu v něm má setrvačnost a při otáčkách válec doplní.', c => `Tlak v potrubí ${n(c.map)} kPa`, calc],
    [/^Air_filter|^Intake_snorkel|^Intake_inlet/, 'Vzduchový filtr a nasávání', 'Čistí vzduch, který motor nasaje zepředu.', c => `${n(c.airRate * 3600)} kg vzduchu za hodinu`, calc],
    [/^Exhaust_manifold|^Port_exhaust|^Heat_shield_man/, 'Výfukové svody', 'Sbírají spaliny ze čtyř válců do jedné trubky.', c => `Spaliny ${C(c.Te)}`, calc],
    [/^Catalyst/, 'Katalyzátor', 'Dočistí spaliny, když je horký. Ukládá si při tom kyslík.', c => `${C(c.Tcat)}${c.Tcat < 573 ? ', zatím studený' : ', pracuje'}`, 'Odhad, na autě se teplota nečte.'],
    [/^Lambda_upper/, 'Přední lambda sonda', 'Hlídá, jestli je ve spalinách kyslík. Řídicí jednotka podle ní stále přidává a ubírá palivo.', c => `${n(c.lamS, 2)} V, oprava paliva ${n(c.trim * 100, 1)} %`, calc],
    [/^Lambda_lower/, 'Zadní lambda sonda', 'Kontroluje práci katalyzátoru. Za zdravým katalyzátorem má napětí stát skoro na místě.', c => `${n(c.lamR, 2)} V`, calc],
    [/^(Front_pipe|Middle_pipe|Exhaust_|Expansion|Rear_silencer|Tailpipe|Hanger|Flange_cat)/, 'Výfuk', 'Odvádí spaliny dozadu a tlumí hluk.', c => `${n(Math.max(c.fExh, 0) * 3600)} kg spalin za hodinu`, calc],
    [/^Battery/, 'Baterie', 'Dává proud startéru. Za jízdy ji dobíjí alternátor.', c => `${n(c.V, 1)} V, ${c.I.bat >= 0 ? 'nabíjí se' : 'vybíjí se'} ${n(Math.abs(c.I.bat || 0))} A`, 'Dobíjecí napětí podle tohoto auta, proud z výpočtu.'],
    [/^Alternator|^Cable_alternator/, 'Alternátor', 'Řemen od kliky ho točí, vyrábí proud pro celé auto. Motoru tím ubírá sílu.', c => `${n(c.I.alt)} A při ${n(c.V, 1)} V`, calc],
    [/^Starter|^Cable_starter|^Cable_exc/, 'Startér', 'Elektromotor, který roztočí kliku přes věnec setrvačníku.', c => c.cranking ? `Bere ${n(c.I.start)} A` : 'Odpojený', 'Proud je odhad.'],
    [/^Timing_|^Pulley_cam|^Tensioner|^Cover_timing/, 'Rozvodový řemen', 'Drží vačku a kliku ve správném natočení. Kdyby přeskočil, ventily by se otevíraly ve špatnou chvíli.', c => `Klika ${n(c.rpm)}, vačka ${n(c.rpm / 2)} ot./min`, calc],
    [/^ECU|^Connector_ECU|^EC_ECU/, 'Řídicí jednotka motoru', 'Čte snímače a rozhoduje o klapce, palivu a jiskře.', c => c.key ? `Klapka ${n(c.thr, 1)} %, vstřik ${n(c.inj, 1)} ms, předstih ${n(c.adv, 1)}°` : 'Bez napětí', ''],
    [/^Sensor_TDC/, 'Snímač otáček a polohy kliky', 'Bez jeho signálu jednotka neví, kdy vstříknout a zapálit.', c => `${n(c.rpm)} ot./min`, calc],
    [/^Sensor_pressure_intake/, 'Snímač tlaku v sání', 'Podle něj jednotka počítá, kolik vzduchu je ve válcích.', c => `${n(c.map)} kPa`, calc],
    [/^Sensor_pressure_oil|^Oil_filter|^Body_oil|^Oil_sump/, 'Mazání motoru', 'Čerpadlo tlačí olej přes filtr k ložiskům.', c => `${n(c.oilP, 1)} bar, olej ${C(c.oil)}`, 'Dva body tlaku jsou z dílenského návodu, zbytek výpočet.'],
    [/^Sensor_temperature_fluid/, 'Snímač teploty kapaliny', 'Studenému motoru jednotka přidá palivo a otáčky.', c => C(c.cool), calc],
    [/^Sensor_|^Cable_sensor|^Harness|^EC_|^Connector|^Ground|^Relay/, 'Snímače a kabely', 'Vedou signály a proud mezi snímači, řídicí jednotkou a motorem.', c => c.key ? 'Pod napětím' : 'Bez napětí', ''],
    [/^Radiator/, 'Chladič', 'Předává teplo z kapaliny vzduchu.', c => `Teplo jde do chladiče na ${n(c.stat * 100)} %`, calc],
    [/^Fan/, 'Ventilátor chladiče', 'Zapne se, když za pomalé jízdy nestačí proud vzduchu.', c => c.fan ? 'Běží' : 'Stojí', 'Spínací teplota je odhad.'],
    [/^Thermostat/, 'Termostat', 'Dokud je motor studený, nepustí kapalinu do chladiče.', c => `Otevřený na ${n(c.stat * 100)} %`, 'Teplota otevření podle zahřátého motoru tohoto auta.'],
    [/^(Water_pump|Pulley_water|Hose_|Expansion_tank|Inlet_pipe|Clamp_hose)/, 'Okruh chlazení', 'Čerpadlo žene kapalinu motorem, topením a chladičem.', c => C(c.cool), calc],
    [/^Pedal_acc/, 'Plynový pedál', 'Jen snímač polohy: řekne řídicí jednotce, co chce řidič.', c => `Sešlápnutý na ${n(c.pedal * 100)} %`, ''],
    [/^Pedal_brake/, 'Brzdový pedál', 'Přes posilovač tlačí na hlavní brzdový válec.', c => `Sešlápnutý na ${n(c.brake * 100)} %, tlak ${bar(c.pMC)}`, ''],
    [/^Pedal_clutch|^Cable_clutch|^Release_fork|^Clutch_/, 'Ovládání spojky', 'Odtlačí přítlačný talíř a oddělí motor od kol. Pedál táhne lanko, vidlice zatlačí ložisko na pružiny talíře. Sám se sešlapuje při řazení, nebo ho podrž ty.', c => c.grip > .98 ? 'Spojeno' : c.grip > .02 ? `Prokluzuje (${n(c.grip * 100)} %)` : 'Rozpojeno', calc],
    [/^Flywheel|^Friction_disc|^Pressure_plate/, 'Setrvačník a spojka', 'Setrvačník vyhladí rázy válců, spojka připojí motor k převodovce.', c => `Přenáší ${n(c.TC || 0)} Nm`, calc],
    [/^Gearbox_gear_(\d)/, 'Ozubené kolo $1. stupně', 'Točí se stále, sílu přenáší jen když ho objímka spojí s hřídelí.', (c, m) => c.gear === +m[1] ? `Zařazeno, převod ${n(CarSim.G.gears[m[1]], 2)}` : 'Točí se naprázdno', 'Převody 3 až 5 ověřené jízdou, 1 a 2 podle typu převodovky.'],
    [/^Gearbox|^Housing_clutch/, 'Převodovka', 'Mění otáčky za sílu. Vnitřek v modelu je odhad podle počtů zubů.', c => c.gear < 0 ? 'Zařazená zpátečka' : c.gear ? `Zařazen ${c.gear}. stupeň` : 'Neutrál', ''],
    [/^Differential/, 'Diferenciál', 'Rozdělí sílu na obě přední kola a dovolí jim v zatáčce různou rychlost.', c => `${n(c.ww * 30 / Math.PI)} ot./min`, calc],
    [/^(Driveshaft|Joint_|Boot_seal|Nut_driveshaft)/, 'Hnací hřídel', 'Vede sílu z převodovky do předního kola.', c => `Kola táhnou silou ${n(c.Fx || 0)} N`, calc],
    [/^Ignition_switch/, 'Spínací skříňka', 'Klíčkem připojí napětí a spustí startér.', c => c.cranking ? 'Startuje' : c.key ? 'Zapnuto' : 'Vypnuto', ''],
    [/^Instrument/, 'Přístrojovka', 'Její budíky jsou dole na obrazovce.', c => `${n(c.rpm)} ot./min, ${n(c.kmh)} km/h`, calc],
    [/^LPG_switch/, 'Přepínač LPG', 'Volba paliva.', c => c.fuel === 'lpg' ? 'LPG' : 'Benzin', ''],
  ];
  window.SYSTEM = { Body: 'karoserie', Glass: 'okna a stěrače', Interior: 'interiér', Lighting: 'světla', Engine: 'motor', Cooling: 'chlazení', Fuel_Intake: 'palivo a sání', LPG: 'LPG', Ignition: 'zapalování', Engine_control: 'řízení motoru', Electrics: 'elektrika', Clutch_Gearbox: 'spojka a převodovka', Exhaust: 'výfuk', Front_axle: 'přední náprava', Rear_axle: 'zadní náprava', Brakes: 'brzdy', Steering: 'řízení', Wheels: 'kola' };
  // the rest of the car: [pattern, name, what it is for]; these parts have no calculation of their own
  window.PLAIN = `
^Gear_lever|Řadicí páka|Přes lanka řadí stupně v převodovce.
^(Bolts_wheel_cyl|Bracket_hose|Cover_disc|End_cable|Hold_down|Nut_master|Screws_disc|Shield_brake|Spacer_adj)|Drobný díl brzdy|Drží nebo kryje díly brzdy.
^(Flange_boot_seal|Seal_diff)|Těsnění převodovky|Drží olej uvnitř převodovky.
^Cable_shift|Řadicí lanko|Přenáší pohyb řadicí páky do převodovky.
handbrake|Ruční brzda|Lankem přitáhne čelisti v zadních bubnech.
booster|Posilovač brzd|Podtlakem ze sání zesiluje sílu nohy na pedálu.
brake_fluid|Nádobka brzdové kapaliny|Zásoba kapaliny pro brzdy.
ABS|Díl ABS|Hlídá, aby se kolo při brzdění nezablokovalo.
brake_shoe|Díl bubnové brzdy|Drží čelisti v zadním bubnu.
caliper|Díl brzdového třmenu|Třmen svírá kotouč mezi destičkami.
^(Bonnet|Hinge_bonnet|Lock_bonnet|Seal_bonnet|Lever_release_bonnet)|Kapota a její díly|Kryje motorový prostor.
^Bumper|Nárazník|Chrání karoserii při menším nárazu.
^(Tailgate|Hinges_tailgate|Lock_tailgate|Seal_tailgate|Grab_handle_tailgate|Gas_strut|Drains_tailgate|Grommet_harness_tailgate)|Páté dveře a jejich díly|Zavírají zavazadlový prostor.
^(Door|Handle_door|Hinges_door|Lock_door|Seal_door|Check_strap|Drains_door)|Dveře a jejich díly|Vstup do kabiny.
^Tow_bar|Tažné zařízení|Připojí přívěs.
^(Roof|Frame_roof|Cross_rod|Feet_carrier)|Střecha a nosič|Vršek karoserie.
^Pillar|Sloupek karoserie|Nese střechu a dveře.
^(Floor|Plugs_floor|Tunnel|Side_member|Sill|Well_spare|Plug_well|Load_sill)|Podlaha karoserie|Nosná spodní část auta.
^(Scuttle|Drain_scuttle|Grille_scuttle)|Odtok vody pod čelním sklem|Sbírá vodu z okna a odvádí ji pod auto.
^(Tower_damper|Mounting_damper)|Uložení tlumiče v karoserii|Sem se opírá pružina a tlumič.
^Grille_radiator|Mřížka chladiče|Propouští vzduch k chladiči.
^Mirror|Zpětné zrcátko|Výhled dozadu.
^(Wing|Inner_wing|Lip_wing|Side_panel|Rear_panel|Front_panel|Wall_engine)|Plech karoserie|Vnější nebo nosný plech.
^(Flap_tank|Cup_filler|Filler_|Breather_filler)|Plnicí hrdlo nádrže|Tudy se tankuje.
^Air_intake_heater|Nasávání vzduchu do topení|Čerstvý vzduch pro kabinu.
grommet|Průchodka|Těsní místo, kudy vede kabel nebo hadice plechem.
^Aircon|Klimatizace|Potrubí a sušič chladiva.
^(Water_chamber|Seal_water|Bolt_water)|Vodní komora s termostatem|Rozděluje kapalinu mezi chladič a motor.
^(Clamp_heater|T_piece|Cap_expansion|Bleed_bolt)|Díl okruhu chlazení|Spojuje hadice nebo okruh odvzdušňuje.
^(Fuse|Socket)|Pojistky a relé|Chrání a spínají elektrické okruhy.
^(Cable_battery_minus|Terminal|Cover_terminal)|Svorky a kostra baterie|Spojují baterii s autem.
^Cable_plus|Hlavní přívod k pojistkám|Vede proud z baterie do pojistkové skříňky.
^(Mount_|Bolts_mount|Bracket_mount|Link_engine|Bolts_linkage|Console_linkage)|Uložení motoru|Pryžové uložení drží motor a tlumí chvění.
^(Dipstick|Oil_|Cap_oil|Drain_bolt|Bracket_oil)|Díl mazání motoru|Olej se tu doplňuje, měří, vypouští nebo těsní.
^(Breather|Separator|Clamp_breather)|Odvětrání motoru|Vrací olejové páry zpět do sání.
^(Rocker_cover|Seal_rocker|Bolts_rocker)|Víko hlavy válců|Kryje vahadla a drží olej uvnitř.
^Cylinder_bore|Vložka válce|Stěna, po které klouže píst.
^(Accessory_bracket|Bolt_head|Cover_flywheel|Plug_hole)|Držák nebo kryt na motoru|Drží nebo kryje okolní díly.
^Cable_lambda|Kabel lambda sondy|Vede signál do řídicí jednotky.
^(Damper|Fork_damper|Strut|Upper_mount|Bump|Bolt_damper|Bolt_fork|Nut_damper|Bracket_damper)|Tlumič a jeho uložení|Uklidňuje kmitání kola.
^(Spring|Cup_spring|Upper_seat)|Pružina nápravy|Nese váhu auta.
roll_bar|Stabilizátor|Brání naklánění auta v zatáčce.
^(Ball_joint|Lower_arm|Bushing_arm|Bolt_arm|Bolt_ball|Arm|Mount_arm|Bolts_mount_arm|Flange_arm)|Rameno nápravy|Vede kolo a dovolí mu pohyb nahoru a dolů.
^(Bearing|Hub|Flange_hub|Circlip|Steering_knuckle|Pin_hub|Cap_hub|Nut_hub|Bolts_pin)|Náboj a ložisko kola|V ložisku se kolo otáčí.
^(Subframe|Bolt_subframe|Rear_beam)|Nosník nápravy|Nese ramena kol.
^(Canister|Valve_breather)|Nádobka na benzinové páry|Zachytí výpary z nádrže a motor je pak spálí.
^Hatch_pump|Víko palivového čerpadla|Přístup k čerpadlu v nádrži.
^Intake|Těsnění a šrouby sání|Spojují sací potrubí s hlavou.
^(Glass)|Sklo|Okno auta.
wiper|Stěrače|Stírají vodu z oken.
^(HT_boot|Bracket_HT)|Koncovka zapalovacího kabelu|Přivádí vysoké napětí na svíčku.
^(Dashboard|Glove|Lids_glove|Centre_console|Flap_fusebox)|Palubní deska|Kryje topení, kabely a přístroje.
^Controls_heater|Ovládání topení|Teplota a směr vzduchu.
OBD_socket|Diagnostická zásuvka|Sem se připojí čtečka chyb.
^Engine_warning|Kontrolka motoru|Svítí, když řídicí jednotka najde závadu.
^Seat|Sedadlo|Místo pro posádku.
^Rear_bench|Zadní lavice|Místo pro posádku.
^(Trim_boot|Cover_luggage)|Kufr|Obložení a kryt zavazadlového prostoru.
^Pedal_block|Držák pedálů|Nese pedály na přepážce.
^Switch_brake|Spínač brzdových světel|Rozsvítí brzdová světla a řekne jednotce, že brzdíš.
^Lever_switch|Páčka pod volantem|Světla, blinkry a stěrače.
^(Tie_rod|Rod_end|Ball_joint_end|Lock_nut_rod|Nut_pin_end)|Spojovací tyč řízení|Natáčí přední kolo.
steering|Řízení|Přenáší otočení volantu na přední kola.
_rack|Hřeben řízení|Mění otáčení volantu na pohyb do stran.
^Grommet|Průchodka|Těsní průchod přepážkou.
^(Headlamp|Switch_tilt)|Přední světlomet|Svítí na cestu.
^Fog_lamp|Mlhové světlo|Svítí nízko nad cestu.
^(Light|Third_brake|Licence|Side_repeater|Roof_light)|Světlo|Osvětlení auta.`.trim().split('\n').map(l => { const a = l.split('|'), d = a.pop(), t = a.pop(); return [new RegExp(a.join('|'), 'i'), t, d]; });
}
