#!/usr/bin/env python3
"""Prüft alle Templates im Repo.

Aufruf:
    python scripts/validate.py                       # ganzes Repo prüfen
    python scripts/validate.py --pr-body pr_body.md  # zusätzlich Häkchen im PR prüfen

Gibt Fehler im GitHub-Actions-Format aus (::error file=...::) und endet mit
Exit-Code 1, wenn mindestens ein Fehler gefunden wurde.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
from pathlib import Path

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parent.parent
SCHEMA_PATH = ROOT / "schema" / "template.schema.json"

# Ordner, die keine Templates enthalten.
SKIP_DIRS = {".git", ".github", "schema", "scripts", "node_modules"}

# Grenzen von Docuforge je Template-Quelle.
MAX_FILES = 200
WARN_FILES = 180
MAX_BYTES = 2 * 1024 * 1024

PATH_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*/[a-z0-9]+(?:-[a-z0-9]+)*/[a-z0-9]+(?:-[a-z0-9]+)*\.json$")

# ---------------------------------------------------------------------------
# Verdächtige Inhalte
# ---------------------------------------------------------------------------
IPV4_RE = re.compile(r"(?<![\d.])((?:25[0-5]|2[0-4]\d|1?\d?\d)(?:\.(?:25[0-5]|2[0-4]\d|1?\d?\d)){3})(?![\d.])")
# Adressbereiche für Dokumentation (RFC 5737) sind erlaubt, z. B. in Hilfetexten.
IPV4_ALLOWED = ("192.0.2.", "198.51.100.", "203.0.113.", "0.0.0.0", "255.255.255.")
IPV6_RE = re.compile(r"(?<![0-9A-Fa-f:])(?:[0-9A-Fa-f]{1,4}:){2,7}[0-9A-Fa-f]{1,4}(?![0-9A-Fa-f:])")
EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@([A-Za-z0-9-]+\.)+[A-Za-z]{2,}")
HOST_RE = re.compile(
    r"\b(?:[a-z0-9-]+\.)+(?:de|com|net|org|eu|at|ch|io|biz|info|local|lan|intern|internal|corp|home)\b",
    re.IGNORECASE,
)
HOST_ALLOWED = re.compile(r"(?:^|\.)example\.(?:com|net|org)$|(?:^|\.)beispiel\.de$", re.IGNORECASE)
SECRET_PATTERNS = [
    (re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"), "privater Schlüssel"),
    (re.compile(r"\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{20,}"), "GitHub-Token"),
    (re.compile(r"\bgithub_pat_[A-Za-z0-9_]{20,}"), "GitHub-Token"),
    (re.compile(r"\bxox[abprs]-[A-Za-z0-9-]{10,}"), "Slack-Token"),
    (re.compile(r"\bAKIA[0-9A-Z]{16}\b"), "AWS-Schlüssel"),
    (re.compile(r"\bsk-[A-Za-z0-9_-]{20,}"), "API-Schlüssel"),
    (re.compile(r"\beyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\."), "JWT-Token"),
    (re.compile(r"(?i)\b(?:passwor[dt]|kennwort|pwd|secret|token|api[_-]?key)\s*[:=]\s*\S+"), "Zugangsdaten im Klartext"),
    (re.compile(r"(?<![A-Za-z0-9])[A-Fa-f0-9]{32,}(?![A-Za-z0-9])"), "langer Hex-Schlüssel"),
    (re.compile(r"(?<![A-Za-z0-9+/])[A-Za-z0-9+/]{40,}={0,2}(?![A-Za-z0-9+/=])"), "langer Base64-Wert"),
]
COMPANY_RE = re.compile(r"\b[\wÄÖÜäöüß&.-]+(?:\s+[\wÄÖÜäöüß&.-]+){0,3}\s+(?:GmbH|AG|KG|OHG|UG|e\.\s?K\.|mbH|Inc\.|Ltd\.?|LLC)\b")

# Häkchen, die im PR-Text gesetzt sein müssen (Teile des Wortlauts genügen).
REQUIRED_CHECKS = [
    ("selbst erstellt", "Bestätigung: selbst erstellt und unter CC0 abgegeben"),
    ("Herstellerhandbüchern", "Bestätigung: keine Inhalte aus Herstellerhandbüchern"),
    ("keine echten Daten", "Bestätigung: keine echten Daten"),
]

errors: list[str] = []
warnings: list[str] = []


def error(msg: str, file: str | None = None) -> None:
    errors.append(f"::error file={file}::{msg}" if file else f"::error::{msg}")


def warn(msg: str, file: str | None = None) -> None:
    warnings.append(f"::warning file={file}::{msg}" if file else f"::warning::{msg}")


def iter_strings(node, path="$"):
    """Liefert (Pfad, Text) für jeden String im JSON, auch Schlüssel."""
    if isinstance(node, dict):
        for k, v in node.items():
            yield f"{path}.{k}", k
            yield from iter_strings(v, f"{path}.{k}")
    elif isinstance(node, list):
        for i, v in enumerate(node):
            yield from iter_strings(v, f"{path}[{i}]")
    elif isinstance(node, str):
        yield path, node


def check_suspicious(data, rel: str) -> None:
    for jpath, text in iter_strings(data):
        if jpath.startswith("$.meta.author"):
            continue  # Autor darf ein GitHub-Name sein
        for m in IPV4_RE.finditer(text):
            if not m.group(1).startswith(IPV4_ALLOWED):
                error(f"{jpath}: IP-Adresse '{m.group(1)}' gefunden. Bitte keine echten Adressen, nur 192.0.2.x als Beispiel.", rel)
        for m in IPV6_RE.finditer(text):
            if not m.group(0).lower().startswith("2001:db8"):
                error(f"{jpath}: IPv6-Adresse '{m.group(0)}' gefunden. Als Beispiel nur 2001:db8:: verwenden.", rel)
        for m in EMAIL_RE.finditer(text):
            domain = m.group(0).split("@", 1)[1]
            if not HOST_ALLOWED.search(domain):
                error(f"{jpath}: E-Mail-Adresse '{m.group(0)}' gefunden.", rel)
        for m in HOST_RE.finditer(text):
            if "@" in text[max(0, m.start() - 1):m.start()]:
                continue
            if not HOST_ALLOWED.search(m.group(0)):
                error(f"{jpath}: Hostname oder Domain '{m.group(0)}' gefunden. Als Beispiel nur example.com verwenden.", rel)
        for pattern, label in SECRET_PATTERNS:
            if pattern.search(text):
                error(f"{jpath}: Verdacht auf {label}.", rel)
        m = COMPANY_RE.search(text)
        if m:
            error(f"{jpath}: Firmenname '{m.group(0)}' gefunden. Bitte keine Kunden- oder Firmennamen.", rel)


def section_fields(section) -> list:
    cfg = section.get("config") or {}
    if section["type"] == "properties":
        return cfg.get("props", [])
    if section["type"] in ("table", "ports"):
        return cfg.get("columns", [])
    return []


def check_semantics(data, rel: str, module_ids: dict, section_ids: dict) -> None:
    """Regeln, die sich im JSON-Schema nicht ausdrücken lassen."""
    modules = {m["id"]: m for m in data["modules"]}
    if len(modules) != len(data["modules"]):
        error("Modul-IDs innerhalb der Datei doppelt.", rel)

    for sel in data.get("selected", []):
        if sel not in modules:
            error(f"selected: Modul '{sel}' gibt es in dieser Datei nicht.", rel)

    for m in data["modules"]:
        mid = m["id"]
        where = f"Modul '{mid}'"
        if mid in module_ids and module_ids[mid] != rel:
            error(f"{where}: ID ist schon in {module_ids[mid]} vergeben.", rel)
        module_ids.setdefault(mid, rel)

        # Basis-Modul und Presets
        base = m.get("base_id")
        if base:
            if base not in modules:
                error(f"{where}: base_id '{base}' muss in derselben Datei stehen.", rel)
            else:
                seen, cur = {mid}, base
                inherited = set()
                while cur:
                    if cur in seen:
                        error(f"{where}: Kreis bei base_id.", rel)
                        break
                    seen.add(cur)
                    inherited |= {s["id"] for s in modules[cur]["sections"]}
                    cur = modules[cur].get("base_id") if cur in modules else None
                for key in m.get("presets", {}):
                    if key not in inherited:
                        error(f"{where}: presets verweist auf Bereich '{key}', den das Basis-Modul nicht hat.", rel)
        elif m.get("presets"):
            error(f"{where}: presets gibt es nur bei Varianten (mit base_id).", rel)

        # Untermodule
        kids = [c["module_id"] for c in m.get("children", [])]
        if len(kids) != len(set(kids)):
            error(f"{where}: Untermodul doppelt in children.", rel)
        if kids and m.get("kind") == "chapter":
            error(f"{where}: Ein Abschnitt (chapter) darf keine Untermodule haben.", rel)
        for k in kids:
            if k not in modules:
                error(f"{where}: Untermodul '{k}' muss in derselben Datei stehen.", rel)
            elif modules[k].get("kind") == "chapter":
                error(f"{where}: Abschnitt '{k}' kann kein Untermodul sein.", rel)

        # Bereiche
        local = set()
        for si, section in enumerate(m["sections"]):
            sid = section["id"]
            sw = f"{where}, Bereich '{sid}'"
            if not sid.startswith(mid + "-"):
                error(f"{sw}: Bereichs-ID muss mit der Modul-ID und einem Bindestrich beginnen.", rel)
            if sid in local:
                error(f"{sw}: ID doppelt im Modul.", rel)
            local.add(sid)
            if sid in section_ids and section_ids[sid] != rel:
                error(f"{sw}: ID ist schon in {section_ids[sid]} vergeben.", rel)
            section_ids.setdefault(sid, rel)

            fields = section_fields(section)
            ids = [f["id"] for f in fields]
            for dup in {i for i in ids if ids.count(i) > 1}:
                error(f"{sw}: Feld-ID '{dup}' doppelt.", rel)
            for f in fields:
                if f.get("type") == "select" and f.get("default") not in (None, "") and f["default"] not in f["options"]:
                    error(f"{sw}: Standardwert von '{f['id']}' steht nicht in options.", rel)
                ref = f.get("ref") or {}
                if "module_id" in ref:
                    tm = modules.get(ref["module_id"])
                    ts = next((s for s in tm["sections"] if s["id"] == ref["section_id"]), None) if tm else None
                    tf = [x["id"] for x in section_fields(ts)] if ts else []
                    if not tm or not ts or ref["field_id"] not in tf:
                        error(f"{sw}: Feld '{f['id']}' verweist auf ein Modul/Feld, das es in dieser Datei nicht gibt.", rel)

            cfg = section.get("config") or {}
            if section["type"] in ("table", "ports"):
                allowed = set(ids) | ({"port"} if section["type"] == "ports" else set())
                row_ids = [r["id"] for r in cfg.get("start_rows", [])]
                if len(row_ids) != len(set(row_ids)):
                    error(f"{sw}: Zeilen-IDs in start_rows doppelt.", rel)
                for r in cfg.get("start_rows", []):
                    for c in r["cells"]:
                        if c not in allowed:
                            error(f"{sw}: Zeile '{r['id']}' hat unbekannte Spalte '{c}'.", rel)
            if section["type"] == "signature":
                sids = [x["id"] for x in cfg.get("signers", [])]
                if len(sids) != len(set(sids)):
                    error(f"{sw}: Unterzeichner-IDs doppelt.", rel)


def canonical_modules(data) -> str:
    return hashlib.sha256(json.dumps(data.get("modules"), sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def find_templates() -> list[Path]:
    out = []
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS and not d.startswith(".")]
        for name in filenames:
            if name.endswith(".json"):
                out.append(Path(dirpath) / name)
    return sorted(out)


def check_pr_body(body: str) -> None:
    lines = body.splitlines()
    for needle, label in REQUIRED_CHECKS:
        ok = any(re.match(r"\s*[-*]\s*\[[xX]\]", ln) and needle in ln for ln in lines)
        if not ok:
            error(f"Im Pull Request fehlt das Häkchen: {label}. Bitte die Beschreibung bearbeiten und das Kästchen ankreuzen.")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--pr-body", help="Datei mit dem Text des Pull Requests")
    args = ap.parse_args()

    schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    validator = Draft202012Validator(schema)

    files = find_templates()
    if len(files) > MAX_FILES:
        error(f"{len(files)} Templates im Repo, Docuforge liest höchstens {MAX_FILES} pro Quelle.")
    elif len(files) > WARN_FILES:
        warn(f"{len(files)} Templates im Repo, Grenze von Docuforge liegt bei {MAX_FILES}.")

    titles: dict[str, str] = {}
    hashes: dict[str, str] = {}
    module_ids: dict[str, str] = {}
    section_ids: dict[str, str] = {}
    for path in files:
        rel = path.relative_to(ROOT).as_posix()
        if path.stat().st_size > MAX_BYTES:
            error("Datei größer als 2 MB.", rel)
            continue
        if not PATH_RE.match(rel):
            error("Pfad muss 'kategorie/hersteller/geraet.json' sein, nur Kleinbuchstaben, Ziffern und Bindestriche.", rel)
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            error(f"Kein gültiges JSON (UTF-8): {exc}", rel)
            continue

        schema_errors = sorted(validator.iter_errors(data), key=lambda e: list(e.absolute_path))
        for e in schema_errors:
            loc = "/".join(str(p) for p in e.absolute_path) or "(oben)"
            error(f"{loc}: {e.message}", rel)
        check_suspicious(data, rel)
        if schema_errors:
            continue

        check_semantics(data, rel, module_ids, section_ids)

        title_key = re.sub(r"\s+", " ", data["title"]).strip().casefold()
        if title_key in titles:
            error(f"Titel '{data['title']}' gibt es schon in {titles[title_key]}.", rel)
        else:
            titles[title_key] = rel
        h = canonical_modules(data)
        if h in hashes:
            error(f"Inhalt ist identisch mit {hashes[h]}.", rel)
        else:
            hashes[h] = rel

    if args.pr_body:
        check_pr_body(Path(args.pr_body).read_text(encoding="utf-8"))

    for line in warnings + errors:
        print(line)
    print(f"{len(files)} Templates geprüft, {len(errors)} Fehler, {len(warnings)} Warnungen.")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
