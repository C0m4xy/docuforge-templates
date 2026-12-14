# Docuforge Templates

Fertige Geräte-Templates für Docuforge, das Doku-Tool für IT-Dienstleister und IT-Abteilungen.
Ein Template legt fest, welche Bereiche und Felder ein Gerät in der Doku bekommt, zum Beispiel Basisdaten, Ports, VLANs, Lizenzen und Zugänge. Es enthält **nur die Struktur, keine echten Daten**.

## Templates in Docuforge nutzen

1. In Docuforge die Template-Quellen öffnen und diese Adresse hinzufügen:
   `https://github.com/C0m4xy/docuforge-templates`
2. Im Template-Browser ein Template auswählen und importieren.

Docuforge liest alle `.json`-Dateien dieses Repos direkt von GitHub. Beim Import wird nichts überschrieben: Gibt es ein Modul schon, wählst du, ob eine Kopie angelegt oder das vorhandene genutzt wird.

## Was gibt es?

| Ordner | Inhalt |
|---|---|
| [`firewall/`](firewall) | Sophos, Fortinet, Securepoint |
| [`router/`](router) | LANCOM, AVM FRITZ!Box |
| [`switch/`](switch) | UniFi, HPE Aruba Networking, LANCOM |
| [`wlan/`](wlan) | UniFi, LANCOM |
| [`nas/`](nas) | Synology, QNAP |
| [`server/`](server) | Dell PowerEdge, Windows Server, Active Directory |
| [`cloud/`](cloud) | Microsoft 365 |
| [`virtualization/`](virtualization) | Proxmox VE, Proxmox Backup Server, VMware ESXi, vCenter |
| [`backup/`](backup) | Veeam Backup & Replication |
| [`printer/`](printer) | Multifunktionsdrucker allgemein, Kyocera |
| [`pbx/`](pbx) | 3CX, STARFACE |
| [`ups/`](ups) | APC, Eaton |

Dir fehlt ein Gerät? [Wunsch eintragen](../../issues/new?template=template-wunsch.md) oder selbst eins einsenden.

## Template einsenden

Neue Templates und Verbesserungen kommen per Pull Request. Wie das geht, steht in [CONTRIBUTING.md](CONTRIBUTING.md).
Jeder Pull Request wird automatisch geprüft. Danach schaue ich ihn mir an: **Du bekommst innerhalb von 7 Tagen eine Antwort.**

## Lizenz

Alle Templates stehen unter [CC0 1.0](LICENSE), sind also gemeinfrei. Du darfst sie ohne Einschränkung nutzen, ändern und weitergeben, auch kommerziell.
