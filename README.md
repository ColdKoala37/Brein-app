# Brein

Een persoonlijke app op zwart voor je projecten, ideeën en gedachten. Per project zie je waar je staat en wat de volgende stap is. De app is één webpagina zonder server. Je eigen gegevens staan apart, in een privé-bestand `brein.json` op GitHub.

Zonder sleutel toont de app een voorbeeldbrein (`voorbeeld.json`).

## Indeling

- **Projecten** is het startscherm: per project een kaart met waar je staat, sinds wanneer, en de volgende stap. Een project met een datum in de toekomst staat onderaan bij Wacht nog. Filter op Loopt, Stil, Klaar of Alles. Kies Bord om alles in kolommen te zien: Idee, Loopt, Stil en Klaar.
- **Ideeën** toont kaartjes in twee kolommen. Vastgezette ideeën staan bovenaan.
- **Aan de beurt** (op een telefoon: Nu) toont wat nu aandacht vraagt: taken, herinneringen en gedachten om weer even te bekijken. Zie hieronder.
- **Stroom** toont wat er per dag bij kwam, met de nieuwste dag eerst. Elk item heeft per dag één blok, met de notities in de volgorde waarin je ze typte. Bovenaan staat het postvak: wat je in de app typte en Claude nog niet heeft ingedeeld. Bij wat van vandaag of gisteren is, staat de plek als knop, zoals nieuwe taak. Daarmee verplaats je iets nieuws naar een andere soort, of een notitie naar een ander item.
- **Kaart** is de mindmap, met je brein in het midden. Op een klein scherm begint hij met alleen de takken; een tik opent een tak. Tik je op een project, idee of gedachte, dan brengt Open je naar de pagina ervan. Een stippellijn verbindt wat bij elkaar hoort, zodra beide openstaan. Taken die klaar zijn, staan niet op de kaart; je vindt ze bij Aan de beurt onder Klaar.

Tik op een kaartje, taak of blok voor alle details en notities. Een webadres in een tekst is daar aan te tikken. Op een telefoon staan de tabbladen onderin. Op een scherm van minstens 900 pixels breed, zoals een pc of een liggende iPad, toont de app drie kolommen: menu, lijst en details.

## Gebruiken

1. Open de app via GitHub Pages, bijvoorbeeld `https://<gebruiker>.github.io/Brein-app/`.
2. Zet hem op je beginscherm. Op iPhone en iPad: Safari, Deel, Zet op beginscherm. Open de app daarna via het icoon.
3. Tik op het instellingenicoon, kies Koppeling met GitHub en vul je GitHub-gebruiker, opslagplaats, bestand en sleutel in.

Zolang de app openstaat, haalt hij elke minuut je nieuwste brein op. Een nieuwe versie van de app laadt hij vanzelf, zodra je hem even niet gebruikt. Opnieuw starten is dus niet nodig. Wil je niet wachten, tik dan in de instellingen bij Nieuwe versie op Zoek nu.

Zonder internet opent de app gewoon, met je laatst geladen brein. Lukt verversen niet, bijvoorbeeld omdat je sleutel is verlopen, dan staat onder de titel een rode melding: Niet ververst sinds, met het tijdstip. Tik erop om de koppeling te controleren. Bij een korte storing wacht de app vijf minuten met die melding; bij een verlopen of verkeerde sleutel verschijnt hij meteen.

Zoeken (het vergrootglas, of `/` op een toetsenbord) doorzoekt titels, stand van zaken, stappen, omschrijvingen en notities. Met meer woorden vind je alles waarin elk woord voorkomt, ook als de woorden in verschillende velden staan. Zo vindt `scriptie bronnen` de notitie over bronnen bij je scriptie. Enter opent het eerste resultaat. Op een smal scherm gebeurt dat alleen als er maar één is; anders verdwijnt het toetsenbord en zie je de hele lijst. Op de kaart schuif je met één vinger en zoom je met twee. Op een computer sleep je met de muis en zoom je met Ctrl en het scrollwiel.

## Voltooien en invoeren

Dit werkt met je eigen brein en een sleutel die mag schrijven. In het voorbeeld zie je de knoppen niet.

- **Klaar**: tik op het rondje bij een taak, of op Klaar op de pagina van een project, idee of gedachte. De app zet dat meteen in je `brein.json`. Een vergissing draai je terug met Ongedaan maken, of door nog eens op het rondje te tikken: een afgevinkte taak blijft tot de volgende dag bij Aan de beurt staan. Bij Klaar vind je hem altijd terug. Van de kaart en uit Alle taken verdwijnt hij meteen. Op de pagina van een item heet de knop Toch niet klaar.
- **Nieuwe gedachte**: tik op de plus, of op een toetsenbord op `n`. De tekst komt in het veld `postvak` van je `brein.json`. Claude, of jijzelf, deelt hem daarna in. Met Weghalen trek je hem terug.
- **Aanvullen**: op de pagina van een item zet je er tekst bij. Die staat meteen bij de notities. Moet Claude er iets mee doen, zet dan de schakelaar eronder aan; de tekst gaat dan via het postvak. Begint een zin met Herinner me of Claude, dan gaat die schakelaar vanzelf aan.

Elke wijziging bij een item kun je ongedaan maken met de knop onderin.

### Keuzes op de pagina

Onder de titel staan knoppen met wat er nu gekozen is. Een tik opent de andere keuzes. Je ziet alleen wat bij de soort past.

| Soort | Knoppen |
| :- | :- |
| Project | Loopt, Stil of Klaar |
| Taak | Plek op urgentie en belang, moeite, uiterste datum |
| Idee | Vastzetten |
| Alle soorten | Soort, Later terugzien, Hoort bij |

- Een **voorstel van Claude** voor de plek is groen en gestreept, met een vraagteken. Eén tik bevestigt het. Het pijltje ernaast geeft de andere plekken. In de lijst met taken en in Stroom kun je het ook bevestigen.
- Geef je iets een andere **soort**, dan vervalt wat alleen bij de oude soort past, zoals de moeite van een taak.
- **Hoort bij** verbindt twee items. Het verband staat bij allebei, en een tik brengt je naar de ander.

### Stappen en stand van een project

- **Stappen** hebben elk een rondje. De eerste open stap staat als Volgende stap op de kaart. Wat je afvinkt, blijft tot de volgende dag op zijn plek en staat daarna bij Gedaan. Tik op de tekst om een stap als eerste te doen, te wijzigen of weg te halen. Bij Stap erbij wordt elke regel een eigen stap.
- **Bijwerken** bij Waar sta ik vervangt de tekst. De oude tekst gaat naar de notities, met de datum waarop hij inging.

### Bewaren en versturen

Je ziet een wijziging meteen. Lukt versturen niet, dan bewaart de app hem op je apparaat, staat onder de titel hoeveel er wachten, en probeert hij het vanzelf opnieuw.

Schrijven overschrijft niets van een ander. De app haalt eerst het nieuwste bestand op, past alleen jouw wijziging toe en stuurt het terug met het kenmerk (`sha`) van wat hij ophaalde. Heeft iemand intussen iets anders geschreven, dan weigert GitHub en begint de app opnieuw met het nieuwste bestand.

## Aan de beurt

Taken en beslissingen staan in de tak `te-doen`. Dit tabblad toont niet alles tegelijk, maar wat er nu toe doet:

- **Dringt**: taken met de plek Nu doen, een uiterste datum binnen een week, of een herinnering van de afgelopen week. Die staan er altijd. Het getal bij het tabblad telt alleen deze, en verdwijnt zodra je het tabblad opent. Het komt terug als er iets nieuws dringt of als de laatste dag eraan komt.
- **Aanvulling**: daarna komen andere taken erbij, tot 4 punten samen. Een kleine taak kost 1 punt, een middelgrote 2 en een grote 4. Bij zware taken zie je er dus minder. Een taak die je afvinkt, telt tot maandag mee. Er schuift dan niets nieuws aan en de week is af te krijgen.
- **Weer even bekijken**: elke dag één idee of gedachte. Zie hieronder.

Bij **Alle taken** staan alle open taken, op volgorde van urgentie en belang. Afgeronde taken staan bij **Klaar**, net als ideeën en gedachten die klaar zijn.

## Weer even bekijken

Elke dag staat er één idee of gedachte terug: wat je het langst niet zag. Je antwoordt met een knop.

- **Houden**: het blijft, en komt na 8 weken terug. De keer daarna duurt het 16 weken, en dan steeds een half jaar.
- **Later**: je kiest zelf een dag. Op die dag staat het bovenaan bij Aan de beurt.
- **Taak**: het verhuist naar je taken.
- **Weg**: het gaat naar Klaar. Er wordt niets verwijderd.

Elk antwoord kun je ongedaan maken. Antwoord je niet, dan blijft hetzelfde kaartje staan, dus er stapelt niets op. Iets komt pas aan de beurt als je er vijf dagen niets bij schreef. Projecten en vastgezette ideeën doen niet mee.

Heeft je `brein.json` een `overzicht`, bijvoorbeeld van een wekelijkse terugblik door Claude, dan gaat dat een week lang voor. Er staan dan soms meer kaartjes tegelijk.

## Meldingen

De app kan een melding sturen bij een uiterste datum, een herinnering of een nieuw overzicht, ook als hij dicht is. Een webpagina kan zichzelf niet wakker maken, dus een dagelijks script in je privé-opslagplaats verstuurt de meldingen.

1. Zet de app op iPhone of iPad op je beginscherm en open hem daar. Dat kan vanaf iOS 16.4.
2. Zet in de instellingen Meldingen op dit apparaat aan en geef toestemming.
3. Kopieer de code en zet hem als geheim in je privé-opslagplaats, met de naam die de app noemt. Doe dit op elk apparaat dat meldingen moet krijgen.

De code bestaat uit base64url van `{ e, p, a, k, u }` achter `brein1.`: het adres en de sleutels van het abonnement, de privésleutel waarmee je script zich meldt (VAPID) en het adres van de app. Wie de code heeft, kan dat ene apparaat meldingen sturen en verder niets. De app bewaart hem niet.

Het script stuurt een versleuteld bericht in de vorm van [Declarative Web Push](https://webkit.org/?p=16535), bijvoorbeeld:

```json
{ "web_push": 8030, "notification": { "title": "Aan de beurt", "body": "Tandarts bellen: nog 3 dagen", "navigate": "https://<gebruiker>.github.io/Brein-app/#nu/tandarts" } }
```

Raakt een apparaat zijn abonnement kwijt, dan staat dat bovenaan bij Aan de beurt.

## Instellingen

Het instellingenicoon opent deze opties. Ze gelden per apparaat.

- **Startscherm**: het tabblad waarmee Brein opent, of het tabblad dat je het laatst gebruikte.
- **Tekstgrootte**: klein, normaal of groot, voor de lijsten en de pagina's van projecten, ideeën en gedachten.
- **Stil en klaar verbergen**: stille projecten en alles wat klaar is, verdwijnen overal.
- **Kaart opent met alles open**: alle takken, projecten en notities op de kaart staan meteen open.
- **Scherm aan laten**: je scherm gaat niet op slot zolang Brein openstaat. Niet elk apparaat staat dit toe.
- **Meldingen op dit apparaat**: meldingen aan- of uitzetten, en wanneer de laatste binnenkwam.
- **Bijgewerkt**: wanneer de app je brein voor het laatst ophaalde, de datum `bijgewerkt` uit je `brein.json`, en sinds wanneer dit apparaat deze versie van de app heeft. Met **Zoek nu** kijkt de app meteen of er een nieuwe versie is, en laadt hij die.

Op de kaart klapt **Alles open** in één keer alle takken, projecten en notities open. Tik nog eens om de kaart terug te zetten zoals hij was. **Verras me** springt naar een willekeurig idee, een gedachte of een notitie.

## Je eigen brein koppelen

1. Maak een privé-opslagplaats, bijvoorbeeld `Brein-data`, met een bestand `brein.json` volgens het schema hieronder.
2. Maak een sleutel op [github.com/settings/personal-access-tokens/new](https://github.com/settings/personal-access-tokens/new):
   - kies bij Repository access voor Only select repositories en selecteer alleen je privé-opslagplaats;
   - zet onder Permissions het onderdeel Contents op Read and write. Met Read-only kun je alles bekijken, maar niets vanuit de app wijzigen.
3. Vul de sleutel in de app in. Doe dat op elk apparaat één keer, en op iPhone of iPad pas nadat je de app op het beginscherm hebt gezet.

## Schema `brein/1`

```json
{
  "schema": "brein/1",
  "titel": "Mijn brein",
  "bijgewerkt": "2026-12-17",
  "takken": [
    { "id": "projecten", "naam": "Projecten", "kleur": "#FF8A4C" },
    { "id": "ideeen", "naam": "Ideeën", "kleur": "#FFD447" },
    { "id": "gedachten", "naam": "Gedachten", "kleur": "#5EE6F5" },
    { "id": "te-doen", "naam": "Nog te doen", "kleur": "#7CF29A" }
  ],
  "items": [
    {
      "id": "scriptie",
      "tak": "projecten",
      "titel": "Scriptie",
      "status": "loopt",
      "sinds": "2026-11-02",
      "waar": "De methode staat in concept.",
      "waarsinds": "2026-12-08",
      "stappen": [
        { "tekst": "Onderzoeksvraag aanscherpen", "klaar": "2026-12-04" },
        { "tekst": "Feedback verwerken" }
      ],
      "hoortbij": ["widget"],
      "notities": [{ "datum": "2026-12-15", "tekst": "Twee extra bronnen gevonden." }]
    },
    {
      "id": "widget",
      "tak": "ideeen",
      "titel": "Widget met projecten",
      "vast": true,
      "sinds": "2026-12-16",
      "tekst": "Een widget op het beginscherm met de lopende projecten."
    },
    {
      "id": "tandarts",
      "tak": "te-doen",
      "titel": "Tandarts bellen",
      "sinds": "2026-12-13",
      "voorstel": "inplannen",
      "moeite": "klein",
      "deadline": "2026-12-31"
    }
  ],
  "overzicht": {
    "datum": "2026-12-20",
    "terug": [{ "id": "widget" }, { "id": "scriptie", "notitie": "Twee extra bronnen gevonden." }]
  },
  "postvak": [
    { "id": "p-mb1x2c-a4f9k2", "datum": "2026-12-20", "tekst": "Vraag om een afspraak in januari.", "bij": "scriptie" }
  ]
}
```

- De tabbladen gebruiken de tak-ids `projecten`, `ideeen`, `gedachten` en `te-doen`. Items in een andere tak staan in de Stroom, bij Zoeken en op de Kaart. Met een `status` tellen ze ook als project.
- `status` is `loopt`, `stil` of `klaar`. Een project zonder status telt als lopend. Ook een taak, idee of gedachte kan `klaar` zijn. `klaarop` is de dag waarop dat gebeurde.
- `sinds` is de datum waarop het item erbij kwam. De Stroom en de volgorde gebruiken die datum, dus vul hem altijd in.
- `matrix` geeft een taak een plek: `nu-doen`, `inplannen`, `afhandelen` of `later`. `voorstel` is een plek die nog bevestigd moet worden; de app zet hem na een tik in `matrix`. `moeite` is `klein`, `middel` of `groot`.
- `deadline` is de laatste dag waarop een taak nog kan. `herinner` is de dag waarop je iets terug wilt zien; dat mag bij elk item. Een project met een `herinner` in de toekomst staat bij Wacht nog.
- `waar` is waar je staat, en `waarsinds` de dag waarop die tekst inging.
- `stappen` zijn de stappen in volgorde, elk met een eigen `tekst`. `klaar` is de dag waarop een stap klaar was. De eerste zonder `klaar` is de volgende stap. Een los veld `volgende` telt als eerste stap.
- `hoortbij` is een lijst met het `id` van andere items. Eén kant noteren is genoeg.
- `gezien` en `rust` horen bij Weer even bekijken: de dag van je laatste antwoord, en het aantal dagen dat het daarna rust. De app vult ze zelf in, net als `klaarop`.
- `overzicht` is niet verplicht: de gedachten en notities voor Weer even bekijken. `notitie` is de letterlijke tekst van een notitie bij dat item.
- `postvak` is niet verplicht: tekst uit de app die nog een plek moet krijgen. `bij` is het `id` van het item waar hij bij hoort.
- `vast: true` zet een idee bovenaan bij Ideeën.
- `waar`, `stappen`, `tekst` en `notities` zijn niet verplicht.
- Zet notities met de oudste eerst. De pagina van een item toont ze allemaal, met de nieuwste dag bovenaan; de kaart toont de laatste acht.

## Privacy

- De sleutel blijft in de browser van je apparaat en gaat alleen naar `api.github.com`.
- Wie de sleutel heeft, kan alles in je privé-opslagplaats lezen en wijzigen, ook de geschiedenis. Geef hem daarom alleen toegang tot die ene opslagplaats en trek hem in op GitHub als je een apparaat kwijtraakt. Wil je dat risico niet, neem dan een sleutel met Contents op Read-only.
- Een melding loopt via de maker van je browser, zoals Apple of Google. De inhoud is versleuteld; alleen je apparaat kan hem lezen. Hij kan wel op je vergrendelscherm staan.
- De app laadt geen scripts, lettertypes of gegevens van andere sites. Een beveiligingsregel in de pagina (Content Security Policy) dwingt dat af: de browser laat de app alleen verbinding maken met de eigen site en met `api.github.com`.

## Zelf publiceren

Zet de bestanden in een openbare opslagplaats en kies in de instellingen bij Pages voor Deploy from a branch, met `main` en `/ (root)`. Het bestand `sw.js` zorgt dat de app ook zonder internet opent; het bewaart alleen de bestanden van de app zelf, nooit je sleutel of je brein.

GitHub draait bij elke nieuwe versie vanzelf de tests in de map `tests`; zie `tests/LEESMIJ.md`.

Verhoog bij elke nieuwe versie `VERSIE` bovenaan het script in `index.html`, bijvoorbeeld van `2026.12.19` naar `2026.12.20`. Open apps zien dan dat er een nieuwe versie is en laden zichzelf opnieuw.

## Licenties

De lettertypes Inter en Space Grotesk vallen onder de SIL Open Font License; zie de map `fonts`.

Het brein-icoon is de emoji Brain uit [Noto Emoji](https://github.com/googlefonts/noto-emoji) van Google, onder de Apache-licentie 2.0; zie `LICENSE-icoon.txt`.
