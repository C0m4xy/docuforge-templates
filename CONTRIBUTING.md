# Templates einsenden

Danke, dass du mithilfst! So kommt dein Template ins Repo.

## Kurz und knapp

1. Template in Docuforge bauen und als Datei exportieren.
2. Kopfdaten ergänzen (siehe unten).
3. Datei unter `kategorie/hersteller/geraet.json` ablegen, z. B. `firewall/sophos/xgs.json`.
4. Pull Request öffnen und die drei Häkchen in der Vorlage setzen.
5. Die automatische Prüfung läuft. Ist sie grün, schaue ich mir den Pull Request an. Antwort innerhalb von 7 Tagen.

## Regeln

- **Nur selbst erstellt.** Keine Texte, Tabellen oder Bilder aus Herstellerhandbüchern, Datenblättern oder fremden Dokus. Modellnamen und gängige Fachbegriffe sind natürlich erlaubt.
- **Keine echten Daten.** Keine Passwörter, Schlüssel, Tokens, IP-Adressen, Hostnamen, E-Mail-Adressen, Kunden-, Firmen- oder Personennamen. Für Zugangsdaten gibt es den Feldtyp `secret_ref`, der nur auf einen Passworteintrag verweist.
  Beispiele in Hilfetexten nur mit Dokumentations-Adressen: `192.0.2.x`, `198.51.100.x`, `203.0.113.x`, `2001:db8::`, `example.com`.
- **Lizenz CC0.** Mit dem Pull Request gibst du das Template gemeinfrei ab.
- **Sprache Deutsch**, gängige Fachbegriffe wie VLAN, Firmware oder Hostname bleiben englisch.
- **Datei- und Ordnernamen englisch**, klein, nur `a-z`, `0-9` und `-`.
- Ein Template pro Datei, eigene Listenarten (`list_types`) bitte nicht mitliefern. Für Standorte, VLANs und Subnetze gibt es die eingebauten Listen `standorte`, `vlans` und `subnetze`.

## Kopfdaten

Oben in jeder Datei stehen Titel, Beschreibung und ein `meta`-Block. Docuforge zeigt Titel und Beschreibung im Template-Browser an.

```json
{
  "format": "docuforge-templates",
  "version": 1,
  "title": "Sophos Firewall (XGS)",
  "description": "Sophos-XGS-Firewall mit Schnittstellen, Internetanschlüssen, Lizenzen und VPN.",
  "meta": {
    "author": "dein-github-name",
    "license": "CC0-1.0",
    "template_version": "1.0.0",
    "tags": ["firewall", "sophos"]
  },
  "selected": ["dft-sophos-xgs"],
  "modules": [ ... ],
  "list_types": []
}
```

- `template_version`: bei jeder Änderung erhöhen (`1.0.0` → `1.1.0` für neue Felder, `1.0.1` für Korrekturen).
- `exported_at` und `exported_by` aus dem Docuforge-Export darfst du stehen lassen.

## IDs

Docuforge vergibt beim Export zufällige IDs. Damit Templates eindeutig bleiben, nutzt das Repo sprechende IDs:

- Modul: `dft-<hersteller>-<geraet>`, passend zum Dateipfad, z. B. `dft-sophos-xgs`
- Bereich: Modul-ID plus Kürzel, z. B. `dft-sophos-xgs-basis`
- Feld: kurz, klein, mit Unterstrich, z. B. `firmware`, `mgmt_ip`

Die IDs müssen im ganzen Repo eindeutig sein. Ersetze die IDs aus dem Export entsprechend, auch in `selected`, `base_id`, `children`, `presets` und Verweisen.

## Vor dem Einsenden selbst prüfen

```bash
pip install -r scripts/requirements.txt
python scripts/validate.py
```

Das Skript prüft dasselbe wie die automatische Prüfung im Pull Request (außer den Häkchen). Was genau erlaubt ist, steht in [docs/format.md](docs/format.md) und im Schema [schema/template.schema.json](schema/template.schema.json).

## Was die Prüfung ablehnt

- ungültiges JSON, falscher Pfad oder Dateiname
- Verstöße gegen das Schema (unbekannte Bereichs- oder Feldtypen, fehlende Pflichtangaben, zu lange Texte)
- doppelte IDs, doppelte Titel oder inhaltsgleiche Templates
- Verdacht auf echte Daten (Adressen, Hostnamen, Passwörter, Tokens, Firmennamen)
- fehlende Häkchen im Pull Request
- Änderungen an anderen Dateien als Templates
