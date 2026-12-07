"""Testes dos artefatos do Exemplo 01 (Elipse E3 - faceplate da Bomba 01)."""

import re
from pathlib import Path

import pytest

EXAMPLE_DIR = Path(__file__).resolve().parent
VBS_FILES = ["XcBomba_scripts.vbs", "gerar_objetos_e3.vbs"]

BANNED_PATTERNS = [
    r"\bwscript\b",
    r"\bshell\b",
    r"\bcscript\b",
    r"\bcreateobject\b",
    r"\bexecute\b",
    r"\bruntime\b",
    r"\bdocument\b",
    r"\bactiveworkbook\b",
]


def _read_bytes(name: str) -> bytes:
    return (EXAMPLE_DIR / name).read_bytes()


def _read_text(name: str) -> str:
    return _read_bytes(name).decode("cp1252")


@pytest.mark.parametrize("name", VBS_FILES)
def test_vbs_exists(name: str) -> None:
    assert (EXAMPLE_DIR / name).is_file(), f"Arquivo obrigatorio ausente: {name}"


@pytest.mark.parametrize("name", VBS_FILES)
def test_vbs_cp1252_round_trip(name: str) -> None:
    data = _read_bytes(name)
    assert not data.startswith(b"\xef\xbb\xbf"), f"{name}: nao deve ter BOM (UTF-8/UTF-16)."
    text = data.decode("cp1252")
    assert text.encode("cp1252") == data, f"{name}: conteudo nao e CP1252 estrita."
    assert all(ord(char) <= 0xFF for char in text), f"{name}: caractere fora do CP1252."


def test_gerar_objetos_usa_screen_addobject() -> None:
    assert "Screen.AddObject" in _read_text("gerar_objetos_e3.vbs")


def test_sem_chamadas_inseguras() -> None:
    for name in VBS_FILES:
        text = _read_text(name).lower()
        for pattern in BANNED_PATTERNS:
            assert not re.search(pattern, text, flags=re.IGNORECASE), f"{name}: chamada insegura detectada ({pattern})."


def test_xcbomba_covers_comando_retorno_qualidade_rejeicao() -> None:
    text = _read_text("XcBomba_scripts.vbs")
    for expected in ["CmdLigar", "CmdParar", "Retorno", "Qualidade", "Rejeicao"]:
        assert expected in text, f"XcBomba_scripts.vbs: conteudo essencial ausente ({expected})."


def test_exemplo_nao_duplica_csv_ou_tags() -> None:
    assert not (EXAMPLE_DIR / "tags_bomba.yaml").exists(), "Nao duplicar fonte de tags: use tags_canonical.yaml via sync."
    assert not list(EXAMPLE_DIR.glob("*.csv")), "Exemplo nao deve versionar CSV (gerado pelo sync_tags.py)."
