# Brein

Een persoonlijke app op zwart voor je projecten, ideeën en gedachten. Per project zie je waar je staat en wat de volgende stap is. De app is één webpagina zonder server. Je eigen gegevens staan apart, in een privé-bestand `brein.json` op GitHub.

Zonder sleutel toont de app een voorbeeldbrein (`voorbeeld.json`).

## Indeling

- **Projecten** is het startscherm: per project een kaart met waar je staat, de volgende stap en het aantal notities. Filter op Loopt, Stil, Klaar of Alles. Kies Bord om alles in kolommen te zien: Idee, Loopt, Stil en Klaar.
- **Ideeën** toont kaartjes in twee kolommen. Vastgezette ideeën staan bovenaan.
- **Stroom** toont gedachten, notities en nieuwe items op datum, met de nieuwste eerst.
- **Kaart** is de mindmap, met je brein in het midden.

Tik op een kaart voor alle details en notities. Op een telefoon staan de tabbladen onderin. Op een scherm van minstens 900 pixels breed, zoals een pc of een liggende iPad, toont de app drie kolommen: menu, lijst en details.

## Gebruiken

1. Open de app via GitHub Pages, bijvoorbeeld `https://<gebruiker>.github.io/Brein-app/`.
2. Zet hem op je beginscherm. Op iPhone en iPad: Safari, Deel, Zet op beginscherm. Open de app daarna via het icoon.
3. Tik op het instellingenicoon, kies Koppeling met GitHub en vul je GitHub-gebruiker, opslagplaats, bestand en leessleutel in.

Zolang de app openstaat, haalt hij elke minuut je nieuwste brein op. Een nieuwe versie van de app laadt hij vanzelf, zodra je hem even niet gebruikt. Opnieuw starten is dus niet nodig. Wil je niet wachten, tik dan in de instellingen bij Nieuwe versie op Zoek nu.

Zonder internet opent de app gewoon, met je laatst geladen brein. Lukt verversen niet, bijvoorbeeld omdat je leessleutel is verlopen, dan staat onder de titel een rode melding: Niet ververst sinds, met het tijdstip. Tik erop om de koppeling te controleren. Bij een korte storing wacht de app vijf minuten met die melding; bij een verlopen of verkeerde sleutel verschijnt hij meteen.

Zoeken (het vergrootglas, of `/` op een toetsenbord) doorzoekt titels, stand van zaken, volgende stappen, omschrijvingen en notities. Met meer woorden vind je alles waarin elk woord voorkomt, ook als de woorden in verschillende velden staan. Zo vindt `scriptie bronnen` de notitie over bronnen bij je scriptie. Op de kaart schuif je met één vinger en zoom je met twee. Op een computer sleep je met de muis en zoom je met Ctrl en het scrollwiel.

## Instellingen

Het instellingenicoon opent deze opties. Ze gelden per apparaat.

- **Startscherm**: het tabblad waarmee Brein opent, of het tabblad dat je het laatst gebruikte.
- **Tekstgrootte**: klein, normaal of groot, voor de lijsten en de pagina's van projecten, ideeën en gedachten.
- **Stil en klaar verbergen**: stille en afgeronde projecten verdwijnen overal.
- **Kaart opent met alles open**: alle takken, projecten en notities op de kaart staan meteen open.
- **Scherm aan laten**: je scherm gaat niet op slot zolang Brein openstaat. Niet elk apparaat staat dit toe.
- **Bijgewerkt**: wanneer de app je brein voor het laatst ophaalde, de datum `bijgewerkt` uit je `brein.json`, en sinds wanneer dit apparaat deze versie van de app heeft. Met **Zoek nu** kijkt de app meteen of er een nieuwe versie is, en laadt hij die.

Op de kaart klapt **Alles open** in één keer alle takken, projecten en notities open. Tik nog eens om de kaart terug te zetten zoals hij was. **Verras me** springt naar een willekeurig idee, een gedachte of een notitie.

## Je eigen brein koppelen

1. Maak een privé-opslagplaats, bijvoorbeeld `Brein-data`, met een bestand `brein.json` volgens het schema hieronder.
2. Maak een leessleutel op [github.com/settings/personal-access-tokens/new](https://github.com/settings/personal-access-tokens/new):
   - kies bij Repository access voor Only select repositories en selecteer alleen je privé-opslagplaats;
   - zet onder Permissions het onderdeel Contents op Read-only.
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
    { "id": "gedachten", "naam": "Gedachten", "kleur": "#5EE6F5" }
  ],
  "items": [
    {
      "id": "scriptie",
      "tak": "projecten",
      "titel": "Scriptie",
      "status": "loopt",
      "sinds": "2026-11-02",
      "waar": "De methode staat in concept.",
      "volgende": "Feedback verwerken.",
      "notities": [{ "datum": "2026-12-15", "tekst": "Twee extra bronnen gevonden." }]
    },
    {
      "id": "widget",
      "tak": "ideeen",
      "titel": "Widget met projecten",
      "vast": true,
      "sinds": "2026-12-16",
      "tekst": "Een widget op het beginscherm met de lopende projecten."
    }
  ]
}
```

- De tabbladen gebruiken de tak-ids `projecten`, `ideeen` en `gedachten`. Items in een andere tak staan in de Stroom, bij Zoeken en op de Kaart. Met een `status` tellen ze ook als project.
- `status` is `loopt`, `stil` of `klaar`. Een project zonder status telt als lopend.
- `sinds` is de datum waarop het item erbij kwam. De Stroom en de volgorde gebruiken die datum, dus vul hem altijd in.
- `vast: true` zet een idee bovenaan bij Ideeën.
- `waar`, `volgende`, `tekst` en `notities` zijn niet verplicht.
- Zet notities met de oudste eerst. De projectpagina toont ze allemaal, de kaart de nieuwste acht.

## Privacy

- De sleutel blijft in de browser van je apparaat en gaat alleen naar `api.github.com`.
- De sleutel kan je bestand alleen lezen.
- De app laadt geen scripts, lettertypes of gegevens van andere sites. Een beveiligingsregel in de pagina (Content Security Policy) dwingt dat af: de browser laat de app alleen verbinding maken met de eigen site en met `api.github.com`.

## Zelf publiceren

Zet de bestanden in een openbare opslagplaats en kies in de instellingen bij Pages voor Deploy from a branch, met `main` en `/ (root)`. Het bestand `sw.js` zorgt dat de app ook zonder internet opent; het bewaart alleen de bestanden van de app zelf, nooit je sleutel of je brein.

GitHub draait bij elke nieuwe versie vanzelf de tests in de map `tests`; zie `tests/LEESMIJ.md`.

Verhoog bij elke nieuwe versie `VERSIE` bovenaan het script in `index.html`, bijvoorbeeld van `2026.12.19` naar `2026.12.20`. Open apps zien dan dat er een nieuwe versie is en laden zichzelf opnieuw.

## Licenties

De lettertypes Inter en Space Grotesk vallen onder de SIL Open Font License; zie de map `fonts`.

Het brein-icoon is de emoji Brain uit [Noto Emoji](https://github.com/googlefonts/noto-emoji) van Google, onder de Apache-licentie 2.0; zie `LICENSE-icoon.txt`.
