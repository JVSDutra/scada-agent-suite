"""sync_tags — gera artefatos de tags a partir do canonical (tags_canonical.yaml).

Saidas deterministicas (sem timestamp; a identidade e o SHA-256 do canonical):
  - tags.xsy        XML de simbolos para Control Expert
  - tags_e3.csv     CSV de importacao para Elipse E3
  - import_tags.vbs VBScript CP1252 para E3Studio
  - sync_manifest.json  hashes SHA-256 do canonical e de cada artefato

Validacoes: colisoes %M e %MW (REAL/DINT ocupam 2 words), coerencia de tipo/largura,
offsets Modbus conforme a convencao do canonical e colisoes Modbus por area.

Uso:
  python sync_tags.py                 # valida e gera em ./generated
  python sync_tags.py --check         # detecta drift entre canonical e artefatos
  python sync_tags.py --canonical CAMINHO --out DIR [--check]

Codigos de saida: 0 ok / 1 erros de validacao ou drift / 2 canonical ausente.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import yaml

DEFAULT_CANONICAL = Path(__file__).resolve().parent / "tags_canonical.yaml"
DEFAULT_OUT = Path(__file__).resolve().parent / "generated"

IEC_TYPES = {"BOOL", "INT", "WORD", "DINT", "REAL"}
IEC_WORDS = {"BOOL": 1, "INT": 1, "WORD": 1, "DINT": 2, "REAL": 2}
ALARM_LEVELS = {"HH", "H", "L", "LL"}
_CE_RE = re.compile(r"^%(M|MW)(\d+)$")

XSY_NAME = "tags.xsy"
CSV_NAME = "tags_e3.csv"
VBS_NAME = "import_tags.vbs"
MANIFEST_NAME = "sync_manifest.json"


def canonical_sha256(path: str | Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def load_canonical(path: str | Path) -> tuple[dict, str]:
    p = Path(path)
    data = yaml.safe_load(p.read_text(encoding="utf-8")) or {}
    return data, canonical_sha256(p)


def _intervals(tags: list[dict], area_key: str) -> list[tuple[int, int, str]]:
    out = []
    for t in tags:
        start = int(t[area_key])
        out.append((start, start + int(t["words"]), t["name_ce"]))
    return sorted(out)


def _collisions(intervals: list[tuple[int, int, str]]) -> list[tuple[str, str, int]]:
    found = []
    prev_end = -1
    prev_name = ""
    for start, end, name in intervals:
        if start < prev_end:
            found.append((prev_name, name, start))
        if end > prev_end:
            prev_end, prev_name = end, name
    return found


def validate_tags(tags: list[dict], convention: dict) -> list[str]:
    errors: list[str] = []
    mw_base = int(convention.get("mw_base_offset", 0))
    coil_base = int(convention.get("coil_base_offset", 0))
    seen_names: set[str] = set()
    seen_paths: set[str] = set()
    m_space: list[dict] = []
    mw_space: list[dict] = []
    coil_space: list[dict] = []
    holding_space: list[dict] = []

    for t in tags:
        name = str(t.get("name_ce", "<sem nome>"))
        path = str(t.get("path_e3", ""))
        if name in seen_names:
            errors.append(f"name_ce duplicado: {name}")
        seen_names.add(name)
        if path in seen_paths:
            errors.append(f"path_e3 duplicado: {path}")
        seen_paths.add(path)

        iec = str(t.get("iec_type", "")).upper()
        if iec not in IEC_TYPES:
            errors.append(f"{name}: iec_type invalido: {iec!r}")
            continue
        direction = str(t.get("direction", "")).upper()
        if direction not in ("R", "RW"):
            errors.append(f"{name}: direction invalida: {direction!r}")
        try:
            float(t.get("scale", 1.0))
        except (TypeError, ValueError):
            errors.append(f"{name}: scale nao numerico")

        m = _CE_RE.match(str(t.get("ce_address", "")))
        if not m:
            errors.append(f"{name}: ce_address invalido: {t.get('ce_address')!r}")
            continue
        area, index = m.group(1), int(m.group(2))
        expected_area = "M" if iec == "BOOL" else "MW"
        if area != expected_area:
            errors.append(f"{name}: {iec} deve usar %{expected_area}, nao %{area}")
        words = int(t.get("words", 0))
        if words != IEC_WORDS[iec]:
            errors.append(
                f"{name}: {iec} ocupa {IEC_WORDS[iec]} word(s), words={words} informado"
            )
        entry = {"name_ce": name, "words": words, "index": index}
        if area == "M":
            m_space.append({**entry, "offset": index})
        else:
            mw_space.append({**entry, "offset": index})

        expected_mb_area = "coil" if iec == "BOOL" else "holding"
        mb_area = str(t.get("modbus_area", ""))
        if mb_area != expected_mb_area:
            errors.append(f"{name}: {iec} deve mapear em {expected_mb_area}, nao {mb_area!r}")
        base = coil_base if mb_area == "coil" else mw_base
        mb_offset = int(t.get("modbus_offset", -1))
        if mb_offset != index + base:
            errors.append(
                f"{name}: offset Modbus {mb_offset} != endereco {index} + base {base}"
            )
        mb_entry = {"name_ce": name, "words": words, "offset": mb_offset}
        (coil_space if mb_area == "coil" else holding_space).append(mb_entry)

        for al in t.get("alarms", []) or []:
            if str(al.get("level", "")).upper() not in ALARM_LEVELS:
                errors.append(f"{name}: nivel de alarme invalido: {al.get('level')!r}")

    for a, b, at in _collisions(_intervals(m_space, "offset")):
        errors.append(f"colisao %M entre {a} e {b} no bit {at}")
    for a, b, at in _collisions(_intervals(mw_space, "offset")):
        errors.append(f"colisao %MW entre {a} e {b} na word {at} (largura de 2 words para REAL/DINT)")
    for a, b, at in _collisions(_intervals(coil_space, "offset")):
        errors.append(f"colisao Modbus coil entre {a} e {b} no offset {at}")
    for a, b, at in _collisions(_intervals(holding_space, "offset")):
        errors.append(f"colisao Modbus holding entre {a} e {b} no offset {at}")
    return errors


def generate_xsy(tags: list[dict], project: str, sha: str) -> bytes:
    root = ET.Element("ControlExpertSymbols", {
        "version": "1.0", "project": project, "canonicalSha256": sha,
    })
    for t in sorted(tags, key=lambda x: str(x["name_ce"])):
        addr = str(t["ce_address"]).upper()
        iec_type = str(t["iec_type"]).upper()
        ce_type = "EBOOL" if iec_type == "BOOL" and addr.startswith("%M") and not addr.startswith("%MW") else iec_type
        ET.SubElement(root, "Variable", {
            "name": str(t["name_ce"]),
            "dataType": ce_type,
            "address": str(t["ce_address"]),
            "group": str(t.get("group", "")),
            "direction": str(t.get("direction", "R")).upper(),
            "unit": str(t.get("unit", "")),
            "scale": str(float(t.get("scale", 1.0))),
            "words": str(int(t.get("words", 1))),
            "modbusArea": str(t.get("modbus_area", "")),
            "modbusOffset": str(int(t.get("modbus_offset", 0))),
            "comment": str(t.get("description", "")),
        })
    ET.indent(root, space="  ")
    return ET.tostring(root, encoding="utf-8", xml_declaration=True) + b"\n"


def generate_csv(tags: list[dict]) -> bytes:
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(["Path", "Type", "Group", "Direction", "Unit", "Scale", "Description"])
    for t in sorted(tags, key=lambda x: str(x["path_e3"])):
        w.writerow([
            t["path_e3"], str(t["iec_type"]).upper(), t.get("group", ""),
            str(t.get("direction", "R")).upper(), t.get("unit", ""),
            float(t.get("scale", 1.0)), t.get("description", ""),
        ])
    return buf.getvalue().encode("utf-8")


def _vbs_str(s: str) -> str:
    return '"' + str(s).replace('"', '""') + '"'


def generate_vbs(tags: list[dict], project: str, sha: str) -> bytes:
    ordered = sorted(tags, key=lambda x: str(x["name_ce"]))
    n = len(ordered)
    lines = [
        f"' sync_tags.py gerado - canonicalSha256: {sha}",
        f"' Projeto: {project}",
        "' NAO EDITAR MANUALMENTE - regenerar via sync_tags.py",
        "Option Explicit",
        "",
        "' Template de metadados; nao e importador autonomo de IOTags.",
        "' Requer a sub CreateTag(path, iecType, unit, scale, direction, description)",
        "' definida no script do projeto E3; nao fornecida por este template.",
        "' Configurar ParamDevice/ParamItem separadamente conforme o driver.",
        "Sub ImportCanonicalTags()",
    ]
    if n == 0:
        lines += ["  ' canonical sem tags", "End Sub", ""]
    else:
        lines.append(f"  Dim tags({n - 1}, 5)")
        for i, t in enumerate(ordered):
            cells = [
                _vbs_str(t["path_e3"]),
                _vbs_str(str(t["iec_type"]).upper()),
                _vbs_str(t.get("unit", "")),
                str(float(t.get("scale", 1.0))),
                _vbs_str(str(t.get("direction", "R")).upper()),
                _vbs_str(t.get("description", "")),
            ]
            lines.append(f"  tags({i},0) = {cells[0]} : tags({i},1) = {cells[1]} : "
                         f"tags({i},2) = {cells[2]} : tags({i},3) = {cells[3]} : "
                         f"tags({i},4) = {cells[4]} : tags({i},5) = {cells[5]}")
        lines += [
            "  Dim i",
            f"  For i = 0 To {n - 1}",
            "    CreateTag tags(i,0), tags(i,1), tags(i,2), tags(i,3), tags(i,4), tags(i,5)",
            "  Next",
            "End Sub",
            "",
        ]
    text = "\r\n".join(lines)
    return text.encode("cp1252")


def build_outputs(data: dict, sha: str) -> dict[str, bytes]:
    tags = data.get("tags", []) or []
    project = str(data.get("project", ""))
    outputs = {
        XSY_NAME: generate_xsy(tags, project, sha),
        CSV_NAME: generate_csv(tags),
        VBS_NAME: generate_vbs(tags, project, sha),
    }
    manifest = {
        "canonical_sha256": sha,
        "generated_by": "sync_tags.py",
        "files": {name: hashlib.sha256(content).hexdigest()
                  for name, content in sorted(outputs.items())},
    }
    outputs[MANIFEST_NAME] = (json.dumps(manifest, indent=2, sort_keys=True) + "\n").encode("utf-8")
    return outputs


def write_outputs(out_dir: str | Path, outputs: dict[str, bytes]) -> None:
    d = Path(out_dir)
    d.mkdir(parents=True, exist_ok=True)
    for name, content in outputs.items():
        (d / name).write_bytes(content)


def check_drift(out_dir: str | Path, outputs: dict[str, bytes]) -> list[dict]:
    d = Path(out_dir)
    drift: list[dict] = []
    for name, expected in outputs.items():
        f = d / name
        if not f.is_file():
            drift.append({"file": name, "reason": "ausente"})
        elif f.read_bytes() != expected:
            drift.append({"file": name, "reason": "conteudo_divergente"})
    manifest_f = d / MANIFEST_NAME
    if manifest_f.is_file():
        try:
            disk = json.loads(manifest_f.read_text(encoding="utf-8"))
            expected_manifest = json.loads(outputs[MANIFEST_NAME].decode("utf-8"))
            if disk.get("canonical_sha256") != expected_manifest["canonical_sha256"]:
                drift.append({"file": MANIFEST_NAME, "reason": "canonical_sha256_divergente"})
        except (ValueError, KeyError):
            drift.append({"file": MANIFEST_NAME, "reason": "manifest_invalido"})
    return drift


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Sincroniza tags canonicas para CE/E3.")
    ap.add_argument("--canonical", default=str(DEFAULT_CANONICAL))
    ap.add_argument("--out", default=str(DEFAULT_OUT))
    ap.add_argument("--check", action="store_true", help="detecta drift sem escrever")
    args = ap.parse_args(argv)

    canonical = Path(args.canonical)
    if not canonical.is_file():
        print(f"ERRO: canonical ausente: {canonical}")
        return 2
    data, sha = load_canonical(canonical)
    tags = data.get("tags", []) or []
    errors = validate_tags(tags, data.get("modbus_convention", {}) or {})
    if errors:
        print(f"ERRO: {len(errors)} problema(s) no canonical:")
        for e in errors:
            print(f"  - {e}")
        return 1
    outputs = build_outputs(data, sha)
    if args.check:
        drift = check_drift(args.out, outputs)
        if drift:
            print(f"DRIFT detectado ({len(drift)}):")
            for d in drift:
                print(f"  - {d['file']}: {d['reason']}")
            return 1
        print(f"OK: sem drift ({len(tags)} tags, canonical {sha[:12]}...)")
        return 0
    write_outputs(args.out, outputs)
    print(f"OK: {len(tags)} tags validadas; artefatos em {Path(args.out).resolve()}")
    print(f"canonical SHA-256: {sha}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
