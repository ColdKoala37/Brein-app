# Tests

Deze tests openen de app in Chromium op het formaat van een telefoon, een iPad en een pc. Ze starten een eigen webserver en bootsen `api.github.com` na. Ze gebruiken alleen `voorbeeld.json`, dus nooit een echt brein of een echte sleutel.

GitHub draait ze vanzelf bij elke nieuwe versie; zie het tabblad Actions van de opslagplaats. Een groen vinkje bij een versie betekent dat alles werkt, een rood kruisje dat er iets stuk is.

| Test | Wat hij controleert |
| :- | :- |
| `test_projecten_op_telefoon` | Projectkaarten, filters, de projectpagina en terug |
| `test_terug_naar_dezelfde_plek_in_de_lijst` | Van een pagina terug naar de lijst: dezelfde plek, met wat je wijzigde |
| `test_adres_dat_niet_bestaat` | Een vreemd adres opent gewoon de lijst |
| `test_ideeen_zonder_extra_ruimte` | Ideekaartjes, vastgezet bovenaan, geen extra ruimte boven de titel |
| `test_stroom_filters` | De stroom en het filter Gedachten |
| `test_stroom_per_item` | Per dag één blok per item, en wat nieuw was eerst |
| `test_notities_in_getypte_volgorde` | De nieuwste dag bovenaan, binnen een dag zoals je typte; op de pagina en op de kaart |
| `test_links_in_tekst` | Webadressen zijn aan te tikken, en vreemde tekens blijven tekst |
| `test_pc_drie_kolommen_en_bord` | Drie kolommen op de pc en het bord |
| `test_aan_de_beurt` | Wat dringt, aanvullen tot 4 punten, Weer even bekijken, Alle taken en Klaar |
| `test_aan_de_beurt_op_andere_dagen` | Te laat, voorbij, en een herinnering op de dag zelf |
| `test_aan_de_beurt_nieuwe_dag` | Na middernacht klopt het tabblad weer |
| `test_getal_verdwijnt_na_kijken` | Het getal bij Nu gaat weg na kijken en komt terug bij iets nieuws |
| `test_niets_aan_de_beurt` | Leeg tabblad zonder getal |
| `test_taak_is_geen_project` | Afgeronde taken staan niet tussen de projecten; de taakpagina |
| `test_tabbladen_passen_op_een_kleine_telefoon` | Vijf tabbladen passen op 320 pixels |
| `test_meldingen_aanzetten` | Aanzetten, de code, uitzetten en een kwijtgeraakt abonnement |
| `test_melding_komt_binnen` | Een melding verschijnt, ook als het bericht onleesbaar is |
| `test_tik_op_melding_opent_de_goede_plek` | Tikken opent de taak; vreemde adressen tellen niet |
| `test_kaart_overlapt_niet` | De kaart: alle takken open zonder overlap |
| `test_kaart_alles_open` | De knop Alles open: alles zichtbaar zonder overlap, en terug |
| `test_kaart_maakt_alleen_wat_open_is` | De kaart maakt een kaartje pas als het in beeld komt, op zijn plek in de volgorde |
| `test_kaart_kapt_titels_niet_af` | Een lange titel loopt door op een volgende regel, zonder puntjes |
| `test_kaart_opent_met_alles_open` | De instelling Kaart opent met alles open |
| `test_kaart_begint_leesbaar` | Op een telefoon begint de kaart met alleen de takken, op de pc zoals je hem achterliet |
| `test_van_kaart_naar_pagina` | De knop Open op de kaart, en terug naar dezelfde plek |
| `test_zoeken_op_meer_woorden` | Zoeken op één en meer woorden, en het markeren |
| `test_enter_opent_het_eerste_resultaat` | Enter bij het zoeken, op de pc en op een telefoon |
| `test_eigen_brein_en_instellingen` | Je eigen brein laden, Bijgewerkt in de instellingen, voorkeuren bewaren |
| `test_melding_bij_verlopen_sleutel` | De melding Niet ververst sinds, en dat hij weer verdwijnt |
| `test_korte_storing_eerst_zonder_melding` | Bij een korte storing pas na vijf minuten een melding |
| `test_niets_nieuws_haalt_niets_op` | Is er niets veranderd, dan haalt en bewaart de app niets opnieuw |
| `test_opent_zonder_internet` | Openen zonder internet, met je laatst geladen brein |
| `test_service_worker_laat_nieuwe_versie_door` | Een nieuwe versie komt ook met de offline-laag binnen |
| `test_lettertypes_uit_de_bewaarde_kopie` | Lettertypes komen van het apparaat, de rest eerst van het net |
| `test_nieuwe_versie_laadt_vanzelf` | De app laadt een nieuwe versie vanzelf, zonder herlaadlus |
| `test_knop_zoek_nu` | De knop Zoek nu: nieuwste versie, geen verbinding en een nieuwe versie laden |
| `test_klaar_op_de_kaart_en_ongedaan` | Klaar, ongedaan maken en weer openzetten; alleen dat item verandert |
| `test_afgevinkt_blijft_tot_morgen_staan` | Een afgevinkte taak blijft die dag op zijn plek, ook met Stil en klaar verbergen aan |
| `test_klare_taak_niet_bij_alle_taken` | Een afgevinkte taak gaat meteen weg bij Alle taken en is terug te zetten bij Klaar en bij Nu |
| `test_week_is_af_te_krijgen` | Wat je afvinkt telt tot maandag mee, dus er schuift niets nieuws aan |
| `test_oude_wachtrij_gaat_mee` | Wat in de vorige versie nog niet verstuurd was, gaat alsnog mee |
| `test_elke_dag_een_gedachte` | Weer even bekijken: de volgorde, de vier antwoorden en de rust erna |
| `test_net_opgeschreven_komt_niet_terug` | Een idee of gedachte komt pas na vijf dagen terug |
| `test_kaartje_en_week_met_verbergen` | Hetzelfde met Stil en klaar verbergen aan |
| `test_antwoord_ongedaan_maken` | Ongedaan maken zet alles precies terug |
| `test_later_terugzien` | Zelf een dag kiezen, en terugkomen op die dag |
| `test_kaartje_en_zondagoverzicht` | Het overzicht gaat een week lang voor |
| `test_ongedaan_blijft_als_versturen_mislukt` | Ongedaan maken blijft in beeld als versturen mislukt |
| `test_klaar_bij_project_en_gedachte` | Klaar bij een project, idee of gedachte, en terug naar de vorige status |
| `test_gedachte_invoeren_en_weghalen` | Een gedachte komt in het postvak en is weg te halen; vreemde tekens blijven tekst |
| `test_keuzes_per_soort` | De knoppen onder de titel: alleen wat bij de soort past, groot genoeg voor een vinger |
| `test_keuzes_bij_een_taak` | Plek, moeite, uiterste datum en later terugzien: kiezen en weghalen |
| `test_voorstel_van_claude` | Een voorstel bevestigen in de lijst, op de pagina en in Stroom, of iets anders kiezen |
| `test_andere_soort` | Een andere soort: wat vervalt, wat blijft, en terug |
| `test_project_stil_en_klaar` | Een project op Stil, Loopt of Klaar |
| `test_aanvullen_wordt_een_notitie` | Aanvullen staat meteen bij de notities, ook als je twee keer hetzelfde typt |
| `test_aanvullen_voor_claude` | De schakelaar voor Claude, en wanneer hij vanzelf omgaat |
| `test_notitie_bij_een_item_dat_verdween` | Verdween het item intussen, dan wacht je tekst in het postvak |
| `test_verplaatsen_in_stroom` | Iets nieuws naar een andere soort, een notitie naar een ander item |
| `test_verband_aan_twee_kanten` | Hoort bij: toevoegen, volgen en losmaken vanaf beide kanten |
| `test_verband_op_de_kaart` | De stippellijn op de kaart, en alle open stappen |
| `test_stappen` | Stappen afvinken, toevoegen, eerst doen, wijzigen, weghalen en terug |
| `test_oud_vak_volgende_wordt_een_stap` | Een los veld `volgende` telt als eerste stap en gaat niet verloren |
| `test_waar_sta_ik_bijwerken` | Een nieuwe stand; de oude gaat met zijn eigen datum naar de notities |
| `test_project_wacht_nog` | Een project met een datum in de toekomst staat onderaan |
| `test_nieuwe_wijzigingen_niet_dubbel` | Opnieuw versturen zet geen notitie, stap of verband dubbel neer |
| `test_stappen_van_twee_kanten_tegelijk` | Wijzigt iemand anders tegelijk de stappen, dan geldt je tik voor de stap die je zag |
| `test_opmaak_van_stappen_en_verbanden` | Stappen per regel en verbanden op één regel in `brein.json` |
| `test_zoeken_in_alle_stappen` | Zoeken vindt ook latere stappen |
| `test_pc_houdt_het_item_voor_je` | Op de pc blijft open wat je wijzigt, en kies je met het toetsenbord |
| `test_schrijven_overschrijft_niets_van_een_ander` | Schrijft iemand tussendoor, dan blijven beide wijzigingen staan |
| `test_zonder_internet_blijft_alles_bewaard` | Wijzigingen wachten op het apparaat en gaan later alsnog |
| `test_antwoord_kwijt_geeft_niets_dubbel` | Opnieuw versturen zet niets dubbel neer |
| `test_sleutel_die_alleen_mag_lezen` | Een sleutel zonder schrijfrecht: uitleg, en niets raakt kwijt |
| `test_getypte_tekst_raakt_niet_kwijt` | Half getypte tekst overleeft opnieuw laden |
| `test_opmaak_van_het_bestand_blijft` | De app houdt de opmaak van `brein.json` aan |
| `test_voorbeeld_kun_je_niet_wijzigen` | In het voorbeeld zijn er geen knoppen om te wijzigen; stappen en verbanden zie je wel |
| `test_volle_opslag_laat_je_tekst_staan` | Kan het apparaat niets bewaren, dan blijft je tekst staan |
| `test_klaar_met_getal_als_id_en_eigen_tak` | Klaar bij een item in een eigen tak, met een getal als id |
| `test_invoeren_op_de_pc` | Invoeren met de sneltoets op de pc |
| `test_alleen_eigen_site_en_github` | De app praat alleen met zichzelf en met GitHub |
| `test_beveiligingsregel_blokkeert_andere_sites` | De beveiligingsregel blokkeert andere sites |

## Zelf draaien

```
pip install -r tests/requirements.txt
python -m playwright install chromium
python -m pytest tests
```

Heb je al Chrome of Chromium, zet dan `BREIN_CHROME` op het pad ervan, bijvoorbeeld `/usr/bin/google-chrome`.
