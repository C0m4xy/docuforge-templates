# Template-Format

Die Dateien haben das Exportformat von Docuforge (`"format": "docuforge-templates"`, `"version": 1`). Das Repo ist strenger als Docuforge selbst: Was Docuforge beim Import still kürzen oder verwerfen würde, lehnt die Prüfung hier ab. Maßgeblich ist [schema/template.schema.json](../schema/template.schema.json).

## Datei

| Schlüssel | Pflicht | Regel |
|---|---|---|
| `format` | ja | `"docuforge-templates"` |
| `version` | ja | `1` (Formatversion, nicht Template-Version) |
| `title` | ja | 3 bis 120 Zeichen, wird im Template-Browser angezeigt |
| `description` | ja | 10 bis 500 Zeichen, wird im Template-Browser angezeigt und durchsucht |
| `meta` | ja | `author` (GitHub-Name), `license` = `"CC0-1.0"`, `template_version` (z. B. `1.0.0`), optional `tags` |
| `selected` | nein | Modul-IDs, die der Browser als Hauptmodule zeigt |
| `modules` | ja | 1 bis 20 Module |
| `list_types` | nein | muss leer sein |
| `exported_at`, `exported_by` | nein | aus dem Export, werden nur angezeigt |

## Modul

| Schlüssel | Pflicht | Regel |
|---|---|---|
| `id` | ja | `dft-…`, nur `a-z`, `0-9`, `-`, höchstens 48 Zeichen, im Repo eindeutig |
| `name` | ja | höchstens 200 Zeichen |
| `group` | nein | höchstens 100 Zeichen, z. B. „Firewall“ |
| `description` | nein | höchstens 2000 Zeichen |
| `kind` | nein | `module` oder `chapter` (Abschnitt) |
| `in_library`, `has_location` | nein | true/false |
| `base_id` | nein | macht das Modul zur Variante; das Basis-Modul muss in derselben Datei stehen |
| `presets` | nein | nur bei Varianten: Vorbelegung geerbter Bereiche, Schlüssel = Bereichs-ID |
| `children` | nein | Untermodule `{ "module_id", "mode": "fixed" \| "multi" }`, in derselben Datei |
| `sections` | ja | Liste der Bereiche (höchstens 40) |

## Bereich

Jeder Bereich hat `id` (Modul-ID plus Kürzel), `type`, optional `title` (≤ 200), `help` (≤ 1000), `show_title` und `config`.

| Typ | config |
|---|---|
| `properties` | `{ "props": [Feld, …] }`, mindestens 1 Feld |
| `table` | `{ "columns": [Feld, …], "start_rows": [Zeile, …] }`, mindestens 1 Spalte |
| `ports` | wie `table`; die Spalten `port`, `lag` und `uplink` sind eingebaut und dürfen nicht selbst angelegt werden |
| `text` | `{ "default": null }` oder ein Textdokument |
| `text_template` | `{ "doc": null }` oder ein Textdokument |
| `code` | `{ "language": "text", "default": "" }` |
| `cabling` | `{ "scope": "document" \| "customer", "all_ports": false }` |
| `signature` | `{ "signers": [{ "id", "role", "name": "" }], "place_date": true }`, 1 bis 4 Rollen, keine Namen |
| `image`, `drawio`, `links`, `attachments` | `{}` |

Eine Zeile in `start_rows` ist `{ "id": "r1", "cells": { "<spalten-id>": "Wert" } }`. Nur bekannte Spalten-IDs (bei `ports` zusätzlich `port`).

## Feld

| Schlüssel | Pflicht | Regel |
|---|---|---|
| `id` | ja | klein, beginnt mit Buchstabe, `a-z`, `0-9`, `_`, höchstens 40 Zeichen, im Bereich eindeutig |
| `name` | ja | höchstens 200 Zeichen |
| `type` | nein | `text` (Standard), `number`, `select`, `bool`, `ip`, `date`, `secret_ref`, `ref` |
| `required` | nein | true/false |
| `options` | bei `select` | Liste der Auswahlwerte; bei anderen Typen leer |
| `default` | nein | Vorbelegung; bei `ip` und `secret_ref` immer `null`; bei `select` einer der `options` |
| `hint` | nein | höchstens 300 Zeichen |
| `ref` | bei `ref` | `{ "list_id": "standorte" \| "vlans" \| "subnetze", "display_field": "name" }` oder Verweis auf ein Feld eines Moduls derselben Datei: `{ "module_id", "section_id", "field_id" }` |

`secret_ref` ist nur ein Verweis auf einen Passworteintrag in Docuforge. Im Template steht nie ein Geheimnis.
