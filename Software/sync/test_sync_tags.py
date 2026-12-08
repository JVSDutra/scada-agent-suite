"""Testes do sync_tags: validacao de colisoes/larguras, artefatos, hash e --check."""
from __future__ import annotations

import copy
import csv
import hashlib
import io
import json
import xml.etree.ElementTree as ET
from pathlib import Path

import pytest
import yaml

import sync_tags as st

CANONICAL = Path(__file__).resolve().parent / "tags_canonical.yaml"


@pytest.fixture
def canonical():
    data, sha = st.load_canonical(CANONICAL)
    return data, sha


def make_tag(**kw):
    base = dict(
        name_ce="Tag01", path_e3="Grupo01.Tag01", group="grupo01",
        iec_type="BOOL", ce_address="%M0", modbus_area="coil",
        modbus_offset=0, words=1, direction="RW", unit="", scale=1.0,
        description="tag de teste", alarms=[],
    )
    base.update(kw)
    return base


def real_tag(name, mw, offset=None, words=2):
    return make_tag(
        name_ce=name, path_e3=f"Grupo01.{name}", iec_type="REAL",
        ce_address=f"%MW{mw}", modbus_area="holding",
        modbus_offset=mw if offset is None else offset, words=words,
    )


def write_yaml(tmp_path, tags, convention=None, project="teste"):
    data = {
        "version": "1.0", "project": project,
        "modbus_convention": convention or {
            "mw_base_offset": 0, "coil_base_offset": 0,
            "real_word_order": "low_word_first",
        },
        "tags": tags,
    }
    p = tmp_path / "canonical.yaml"
    p.write_text(yaml.safe_dump(data, allow_unicode=True), encoding="utf-8")
    return p


def errors_for(tags, convention=None):
    return st.validate_tags(tags, convention or {
        "mw_base_offset": 0, "coil_base_offset": 0,
    })


# --------------------------------------------------------------- canonical real
def test_canonical_real_valido(canonical):
    data, _ = canonical
    assert st.validate_tags(data["tags"], data["modbus_convention"]) == []


def test_sha256_do_canonical(canonical):
    _, sha = canonical
    assert sha == hashlib.sha256(CANONICAL.read_bytes()).hexdigest()
    assert len(sha) == 64


# --------------------------------------------------------------- colisoes %M / %MW
def test_colisao_mw_real_largura_2_words():
    tags = [real_tag("RealA", 100), real_tag("RealB", 101)]
    errs = errors_for(tags)
    assert any("colisao %MW" in e and "RealA" in e and "RealB" in e for e in errs)


def test_colisao_m_duplicado():
    tags = [make_tag(name_ce="A", path_e3="G.A", ce_address="%M5", modbus_offset=5),
            make_tag(name_ce="B", path_e3="G.B", ce_address="%M5", modbus_offset=5)]
    errs = errors_for(tags)
    assert any("colisao %M" in e for e in errs)


def test_nomes_e_paths_duplicados():
    tags = [make_tag(), make_tag(ce_address="%M1", modbus_offset=1)]
    errs = errors_for(tags)
    assert any("name_ce duplicado" in e for e in errs)
    assert any("path_e3 duplicado" in e for e in errs)


def test_int_dentro_de_real_colide():
    tags = [real_tag("RealA", 100),
            make_tag(name_ce="IntB", path_e3="G.IntB", iec_type="INT",
                     ce_address="%MW101", modbus_area="holding", modbus_offset=101)]
    assert any("colisao %MW" in e for e in errors_for(tags))


def test_reais_adjacentes_sem_colisao():
    tags = [real_tag("RealA", 100), real_tag("RealB", 102)]
    assert errors_for(tags) == []


def test_real_words_um_invalido():
    assert any("ocupa 2" in e for e in errors_for([real_tag("R", 100, words=1)]))


def test_int_words_dois_invalido():
    t = make_tag(iec_type="INT", ce_address="%MW0", modbus_area="holding", words=2)
    assert any("ocupa 1" in e for e in errors_for([t]))


def test_bool_em_mw_invalido():
    t = make_tag(ce_address="%MW0", modbus_area="holding")
    assert any("deve usar %M" in e for e in errors_for([t]))


def test_int_em_m_invalido():
    t = make_tag(iec_type="INT", ce_address="%M0", modbus_area="holding")
    assert any("deve usar %MW" in e for e in errors_for([t]))


def test_dint_largura_2():
    t = make_tag(name_ce="D", path_e3="G.D", iec_type="DINT", ce_address="%MW200",
                 modbus_area="holding", modbus_offset=200, words=2)
    assert errors_for([t]) == []
    t2 = dict(t, words=1)
    assert any("ocupa 2" in e for e in errors_for([t2]))


# --------------------------------------------------------------- Modbus
def test_modbus_offset_inconsistente():
    t = make_tag(modbus_offset=5)
    assert any("offset Modbus" in e for e in errors_for([t]))


def test_modbus_colisao_holding():
    tags = [real_tag("RealA", 100, offset=100), real_tag("RealB", 102, offset=101)]
    errs = errors_for(tags)
    assert any("colisao Modbus holding" in e for e in errs)


def test_coil_e_holding_mesmo_offset_ok():
    tags = [make_tag(), make_tag(name_ce="W", path_e3="G.W", iec_type="INT",
                                 ce_address="%MW0", modbus_area="holding",
                                 modbus_offset=0)]
    assert errors_for(tags) == []


def test_base_offset_respeitada():
    conv = {"mw_base_offset": 10, "coil_base_offset": 0}
    t = make_tag(iec_type="INT", ce_address="%MW0", modbus_area="holding",
                 modbus_offset=10)
    assert st.validate_tags([t], conv) == []
    t0 = dict(t, modbus_offset=0)
    assert any("base 10" in e for e in st.validate_tags([t0], conv))


def test_direction_e_alarme_invalidos():
    t = make_tag(direction="W", alarms=[{"level": "XX", "priority": 1}])
    errs = errors_for([t])
    assert any("direction" in e for e in errs)
    assert any("nivel de alarme" in e for e in errs)


# --------------------------------------------------------------- artefatos
def test_xsy_gerado(canonical):
    data, sha = canonical
    xml = st.generate_xsy(data["tags"], data["project"], sha)
    root = ET.fromstring(xml)
    assert root.tag == "ControlExpertSymbols"
    assert root.attrib["canonicalSha256"] == sha
    variables = root.findall("Variable")
    assert len(variables) == len(data["tags"])
    names = [v.attrib["name"] for v in variables]
    assert names == sorted(names)
    bomba = next(v for v in variables if v.attrib["name"] == "Bomba01_CmdLigar")
    assert bomba.attrib["address"] == "%M0"
    assert bomba.attrib["dataType"] == "EBOOL"
    nivel = next(v for v in variables if v.attrib["name"] == "Tanque01_NivelPV")
    assert nivel.attrib["words"] == "2"
    assert nivel.attrib["modbusOffset"] == "100"


def test_csv_gerado(canonical):
    data, _ = canonical
    text = st.generate_csv(data["tags"]).decode("utf-8")
    rows = list(csv.reader(io.StringIO(text)))
    assert rows[0] == ["Path", "Type", "Group", "Direction", "Unit", "Scale", "Description"]
    assert len(rows) == len(data["tags"]) + 1
    paths = [r[0] for r in rows[1:]]
    assert paths == sorted(paths)
    nivel = next(r for r in rows[1:] if r[0] == "Tanque01.NivelPV")
    assert nivel[1] == "REAL"
    assert nivel[4] == "%"


def test_vbs_cp1252(canonical):
    data, sha = canonical
    raw = st.generate_vbs(data["tags"], data["project"], sha)
    text = raw.decode("cp1252")
    assert sha in text
    assert "Option Explicit" in text
    assert "Sub ImportCanonicalTags()" in text
    assert f"Dim tags({len(data['tags']) - 1}, 5)" in text
    assert "Dim tags(0 To" not in text
    assert text.count("tags(") >= len(data["tags"]) * 6


def test_vbs_acentuacao_cp1252():
    t = make_tag(description="Descrição com acentuação e ção")
    raw = st.generate_vbs([t], "teste", "abc123")
    text = raw.decode("cp1252")
    assert "Descrição com acentuação e ção" in text


def test_manifest_hashes(canonical, tmp_path):
    data, sha = canonical
    outputs = st.build_outputs(data, sha)
    manifest = json.loads(outputs[st.MANIFEST_NAME].decode("utf-8"))
    assert manifest["canonical_sha256"] == sha
    for name, content in outputs.items():
        if name == st.MANIFEST_NAME:
            continue
        assert manifest["files"][name] == hashlib.sha256(content).hexdigest()


def test_determinismo(canonical):
    data, sha = canonical
    assert st.build_outputs(data, sha) == st.build_outputs(copy.deepcopy(data), sha)


# --------------------------------------------------------------- drift / --check
def test_check_sem_drift(canonical, tmp_path):
    data, sha = canonical
    outputs = st.build_outputs(data, sha)
    st.write_outputs(tmp_path, outputs)
    assert st.check_drift(tmp_path, outputs) == []


def test_check_drift_conteudo(canonical, tmp_path):
    data, sha = canonical
    outputs = st.build_outputs(data, sha)
    st.write_outputs(tmp_path, outputs)
    (tmp_path / st.XSY_NAME).write_bytes(b"<hack/>")
    drift = st.check_drift(tmp_path, outputs)
    assert {"file": st.XSY_NAME, "reason": "conteudo_divergente"} in drift


def test_check_drift_ausente(canonical, tmp_path):
    data, sha = canonical
    outputs = st.build_outputs(data, sha)
    st.write_outputs(tmp_path, outputs)
    (tmp_path / st.CSV_NAME).unlink()
    drift = st.check_drift(tmp_path, outputs)
    assert {"file": st.CSV_NAME, "reason": "ausente"} in drift


def test_check_drift_canonical_mudou(canonical, tmp_path):
    data, sha = canonical
    outputs = st.build_outputs(data, sha)
    st.write_outputs(tmp_path, outputs)
    novo = tmp_path / "canonical.yaml"
    novo.write_bytes(CANONICAL.read_bytes() + b"\n# comentario novo\n")
    data2, sha2 = st.load_canonical(novo)
    assert sha2 != sha
    outputs2 = st.build_outputs(data2, sha2)
    drift = st.check_drift(tmp_path, outputs2)
    assert {"file": st.MANIFEST_NAME, "reason": "canonical_sha256_divergente"} in drift
    assert any(d["file"] == st.XSY_NAME for d in drift)


# --------------------------------------------------------------- CLI
def test_cli_gera_e_check(canonical, tmp_path, capsys):
    out = tmp_path / "gen"
    assert st.main(["--canonical", str(CANONICAL), "--out", str(out)]) == 0
    for name in (st.XSY_NAME, st.CSV_NAME, st.VBS_NAME, st.MANIFEST_NAME):
        assert (out / name).is_file()
    assert st.main(["--canonical", str(CANONICAL), "--out", str(out), "--check"]) == 0
    (out / st.VBS_NAME).write_bytes(b"' adulterado\r\n")
    assert st.main(["--canonical", str(CANONICAL), "--out", str(out), "--check"]) == 1
    assert "DRIFT" in capsys.readouterr().out


def test_cli_canonical_invalido(tmp_path):
    p = write_yaml(tmp_path, [real_tag("A", 100), real_tag("B", 101)])
    assert st.main(["--canonical", str(p), "--out", str(tmp_path / "o")]) == 1


def test_cli_canonical_ausente(tmp_path):
    assert st.main(["--canonical", str(tmp_path / "nada.yaml")]) == 2


def test_cli_canonical_customizado(tmp_path):
    p = write_yaml(tmp_path, [make_tag(description="Descrição acentuada")])
    out = tmp_path / "gen"
    assert st.main(["--canonical", str(p), "--out", str(out)]) == 0
    assert st.main(["--canonical", str(p), "--out", str(out), "--check"]) == 0
    vbs = (out / st.VBS_NAME).read_bytes().decode("cp1252")
    assert "Descrição acentuada" in vbs
