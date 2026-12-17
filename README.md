# Brein

Een persoonlijke mindmap op zwart: je brein in het midden, met takken voor projecten, ideeën en gedachten die als een cirkel uitdijen. De app is één webpagina zonder server. Je eigen gegevens staan apart, in een privé-bestand `brein.json` op GitHub.

Zonder sleutel toont de app een voorbeeldbrein (`voorbeeld.json`).

## Gebruiken

1. Open de app via GitHub Pages, bijvoorbeeld `https://<gebruiker>.github.io/Brein-app/`.
2. Zet hem op je beginscherm. Op iPhone en iPad: Safari, Deel, Zet op beginscherm. Open de app daarna via het icoon.
3. Tik op het instellingenicoon en vul je GitHub-gebruiker, opslagplaats, bestand en leessleutel in.

Met één vinger schuif je de kaart, met twee vingers zoom je. Op een computer sleep je met de muis en zoom je met Ctrl en het scrollwiel. Zoeken kan in titels, stand van zaken, volgende stappen en notities.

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
    { "id": "projecten", "naam": "Projecten", "kleur": "#FF8A4C" }
  ],
  "items": [
    {
      "id": "scriptie",
      "tak": "projecten",
      "titel": "Scriptie",
      "status": "loopt",
      "waar": "De methode staat in concept.",
      "volgende": "Feedback verwerken.",
      "tekst": "Korte omschrijving, vooral bij ideeën en gedachten.",
      "notities": [{ "datum": "2026-12-15", "tekst": "Twee extra bronnen gevonden." }]
    }
  ]
}
```

- `status` is `loopt`, `stil` of `klaar` en mag ontbreken.
- `waar`, `volgende`, `tekst` en `notities` zijn niet verplicht. Een item met een van die velden klapt open.
- Zet notities met de oudste eerst. De app toont de nieuwste acht.

## Privacy

- De sleutel blijft in de browser van je apparaat en gaat alleen naar `api.github.com`.
- De sleutel kan je bestand alleen lezen.
- De app laadt geen scripts, lettertypes of gegevens van andere sites.

## Zelf publiceren

Zet de bestanden in een openbare opslagplaats en kies in de instellingen bij Pages voor Deploy from a branch, met `main` en `/ (root)`.

## Licenties

De lettertypes Inter en Space Grotesk vallen onder de SIL Open Font License; zie de map `fonts`.
