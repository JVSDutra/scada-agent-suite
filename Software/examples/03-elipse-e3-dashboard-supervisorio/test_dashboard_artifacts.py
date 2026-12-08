"""Testes dos artefatos do Exemplo 03 (Elipse E3 - Dashboard supervisório).

Validam encoding CP1252, ausência de chamadas inseguras, contrato Modbus
contra o YAML canônico, uso correto da API E3 (TableLink Item, FillStyle,
BorderStyle, BackgroundStyle) e as travas OT (sem retry, MV só em manual,
qualidade 192 global e por tag, nenhuma escrita na abertura). Não executam
o Viewer.
"""

import re
from pathlib import Path

import pytest
import yaml

EXAMPLE_DIR = Path(__file__).resolve().parent
CANONICAL = EXAMPLE_DIR.parents[1] / "sync" / "tags_canonical.yaml"
VBS_FILES = ["dashboard_onstart.vbs", "dashboard_mousedown.vbs", "dashboard_keydown.vbs"]
DISPATCH_FILES = ["dashboard_mousedown.vbs", "dashboard_keydown.vbs"]
SHARED_MARKER = "' --- despacho comum (identico nos eventos MouseDown e KeyDown) ---"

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

BUTTONS = [
    "BtnLigar", "BtnParar", "BtnReset", "BtnPermissivo", "BtnRetorno",
    "BtnModo", "BtnSPMenos", "BtnSPMais", "BtnMVMenos", "BtnMVMais",
]

WRITE_ALLOWLIST = {
    "CmdLigar", "CmdParar", "CmdReset", "PermissivoNivel", "RetornoMarcha",
    "ModoAuto", "NivelSP", "ValvulaMV",
}

ALARM_BITS = {"AlarmeHH": "hr10/1", "AlarmeH": "hr10/2", "AlarmeL": "hr10/3", "AlarmeLL": "hr10/4"}


def _read_bytes(name: str) -> bytes:
    return (EXAMPLE_DIR / name).read_bytes()


def _read_text(name: str) -> str:
    return _read_bytes(name).decode("cp1252").replace("\r\n", "\n")


def _array_literal(text: str, var: str) -> list[str]:
    match = re.search(rf"^{var} = Array\((.*)\)$", text, flags=re.MULTILINE)
    assert match, f"Array '{var}' nao encontrado"
    return re.findall(r'"([^"]*)"', match.group(1))


def _canonical_tags() -> list[dict]:
    data = yaml.safe_load(CANONICAL.read_text(encoding="utf-8"))
    return data["tags"]


def _expected_item(tag: dict) -> str:
    offset = tag["modbus_offset"]
    if tag["modbus_area"] == "coil":
        return f"scl{offset}"
    if tag["iec_type"] == "REAL":
        return f"hr{offset}.f.b2"
    return f"hr{offset}"


@pytest.mark.parametrize("name", VBS_FILES)
def test_vbs_exists(name: str) -> None:
    assert (EXAMPLE_DIR / name).is_file(), f"Arquivo obrigatorio ausente: {name}"


@pytest.mark.parametrize("name", VBS_FILES)
def test_vbs_cp1252_round_trip(name: str) -> None:
    data = _read_bytes(name)
    assert not data.startswith(b"\xef\xbb\xbf"), f"{name}: nao deve ter BOM."
    text = data.decode("cp1252")
    assert text.encode("cp1252") == data, f"{name}: conteudo nao e CP1252 estrita."


@pytest.mark.parametrize("name", VBS_FILES)
def test_sem_chamadas_inseguras(name: str) -> None:
    text = _read_text(name).lower()
    for pattern in BANNED_PATTERNS:
        assert not re.search(pattern, text, flags=re.IGNORECASE), f"{name}: chamada insegura ({pattern})."


def test_onstart_itens_batem_com_canonical() -> None:
    text = _read_text("dashboard_onstart.vbs")
    nomes = _array_literal(text, "nomes")
    itens = _array_literal(text, "itens")
    assert len(nomes) == len(itens) == 19
    mapa = dict(zip(nomes, itens))
    for tag in _canonical_tags():
        short = tag["name_ce"].split("_", 1)[1]
        assert short in mapa, f"Tag canonica ausente no dashboard: {short}"
        assert mapa[short] == _expected_item(tag), f"Item divergente para {short}: {mapa[short]}"
    for name, item in ALARM_BITS.items():
        assert mapa[name] == item, f"Bit de alarme divergente: {name}"


def test_onstart_allowwrite_apenas_rw_e_sinteticos() -> None:
    text = _read_text("dashboard_onstart.vbs")
    nomes = _array_literal(text, "nomes")
    rw = [int(x) for x in re.search(r"^rw = Array\((.*)\)$", text, flags=re.MULTILINE).group(1).split(",")]
    assert len(rw) == len(nomes)
    # O dashboard restringe o contrato RW: ganhos ficam apenas para leitura.
    esperados = WRITE_ALLOWLIST
    for name, flag in zip(nomes, rw):
        assert flag == (1 if name in esperados else 0), f"AllowWrite incorreto para {name}"


def test_onstart_sem_retry_e_sem_escrita_na_abertura() -> None:
    text = _read_text("dashboard_onstart.vbs")
    assert "drv.ReadRetries = 0" in text
    assert "drv.WriteRetries = 0" in text
    assert "WriteEx" not in text, "OnStartRunning nao pode escrever no CLP"
    assert not re.search(r"\.Write(Ex)?\s*\(", text), "Nenhuma chamada de escrita na abertura"
    assert 'tag.ParamDevice = "1:"' in text


def test_onstart_usa_screen_addobject_e_links() -> None:
    text = _read_text("dashboard_onstart.vbs")
    assert "Screen.AddObject" in text
    assert "Links.CreateLink" in text
    assert "hr100.f.b2" in text and "hr108.f.b2" in text


def test_onstart_tablelink_usa_item() -> None:
    text = _read_text("dashboard_onstart.vbs")
    assert ".Item(1).Min" in text and ".Item(1).Max" in text and ".Item(1).Value" in text
    assert not re.search(r"lnk\.(Min|Max|Value)\(", text), "TableLink deve usar Item(n).campo"


def test_onstart_estilos_de_preenchimento_e_borda() -> None:
    text = _read_text("dashboard_onstart.vbs")
    assert "FillStyle = 11" in text, "Paineis solidos devem pintar com BackgroundColor (FillStyle=11)"
    assert "BorderStyle = 5" in text, "Sem borda deve ser BorderStyle=5 (Null)"
    assert "BorderStyle = 0" in text, "Borda solida deve ser BorderStyle=0 (Normal)"
    assert "BorderStyle = 1" not in text, "BorderStyle=1 e tracejada; nao usar"
    assert "BorderStyle = 2" not in text, "BorderStyle=2 e pontilhada; nao usar"
    # 10 botoes + ModoBadge + 2 lacos de badges (4+4) + TanquePV + BarraMV
    assert text.count("BackgroundStyle = 1") >= 15, "Botoes e badges precisam de fundo opaco"
    assert "BackgroundStyle = 0" in text, "Rotulos devem ter fundo transparente"
    for button in BUTTONS:
        anchor = f'Screen.AddObject("DrawString", True, "{button}")'
        assert anchor in text, f"Botao nao criado: {button}"
        block = text.split(anchor, 1)[1].split("Set obj = Screen.AddObject", 1)[0]
        assert "BackgroundStyle = 1" in block, f"{button}: fundo opaco obrigatorio"
        assert "BorderStyle = 0" in block, f"{button}: borda solida obrigatoria"


def test_onstart_escala_sem_truncamento() -> None:
    text = _read_text("dashboard_onstart.vbs")
    assert "Screen.FromPixelX(1000) / 1000.0" in text
    assert "Screen.FromPixelY(1000) / 1000.0" in text


def test_mousedown_hit_test_direto_sem_conversao() -> None:
    text = _read_text("dashboard_mousedown.vbs")
    assert "ToPixelX(" not in text and "ToPixelY(" not in text, "MouseX ja esta em coordenadas de tela"
    assert "MouseX >= obj.X" in text and "MouseY >= obj.Y" in text


@pytest.mark.parametrize("name", DISPATCH_FILES)
def test_despacho_cobre_botoes_e_allowlist(name: str) -> None:
    text = _read_text(name)
    for button in BUTTONS:
        assert button in text, f"Botao ausente no despacho: {button}"
    escritos = set(re.findall(r'nome = "(\w+)"', text))
    assert escritos <= WRITE_ALLOWLIST, f"Escrita fora da allowlist: {escritos - WRITE_ALLOWLIST}"
    assert "WriteEx(valor, , , status, 1)" in text, "Escrita deve ser sincrona"


@pytest.mark.parametrize("name", DISPATCH_FILES)
def test_despacho_trava_qualidade_global_e_por_tag(name: str) -> None:
    text = _read_text(name)
    assert 'Quality <> 192' in text
    assert "BLOQUEADO" in text
    assert "precisa(qi)).Quality <> 192" in text, "Guardas devem checar qualidade por tag"
    assert "BLOQUEADO: qualidade ruim em " in text
    for guard_tag in ["ModoAuto", "NivelSP", "ValvulaMV", "PermissivoNivel", "FalhaRetorno", "RetornoMarcha"]:
        assert guard_tag in text


@pytest.mark.parametrize("name", DISPATCH_FILES)
def test_despacho_mv_somente_em_manual(name: str) -> None:
    text = _read_text(name)
    case_mv = text.split('Case "BtnMVMenos", "BtnMVMais"')[-1].split("End Select")[0]
    assert 'ModoAuto").Value <> 0' in case_mv
    assert case_mv.index("REJEITADO") < case_mv.index('nome = "ValvulaMV"')
    assert "If v < 0 Then v = 0" in case_mv and "If v > 100 Then v = 100" in case_mv


@pytest.mark.parametrize("name", DISPATCH_FILES)
def test_despacho_guardas_de_reset_e_partida(name: str) -> None:
    text = _read_text(name)
    assert "RESET RECUSADO: solte partida e retorno" in text
    assert "REJEITADO: permissivo ausente" in text
    assert "REJEITADO: falha travada no CLP" in text


def test_despacho_compartilhado_identico() -> None:
    md = _read_text("dashboard_mousedown.vbs")
    kd = _read_text("dashboard_keydown.vbs")
    assert SHARED_MARKER in md and SHARED_MARKER in kd
    assert md.split(SHARED_MARKER, 1)[1] == kd.split(SHARED_MARKER, 1)[1], (
        "O bloco de despacho deve ser identico em MouseDown e KeyDown"
    )


def test_keydown_mapeia_teclas() -> None:
    text = _read_text("dashboard_keydown.vbs")
    for code, button in [
        (76, "BtnLigar"), (80, "BtnParar"), (82, "BtnReset"), (78, "BtnPermissivo"),
        (77, "BtnRetorno"), (65, "BtnModo"), (83, "BtnSPMenos"), (68, "BtnSPMais"),
        (86, "BtnMVMenos"), (66, "BtnMVMais"),
    ]:
        assert f"Case {code}: alvo = \"{button}\"" in text


@pytest.mark.parametrize("name", DISPATCH_FILES)
def test_comandos_podem_ser_soltos_durante_falha(name: str) -> None:
    text = _read_text(name).split(SHARED_MARKER, 1)[1]
    ligar = text.split('Case "BtnLigar"\n', 1)[1].split('Case "BtnParar"', 1)[0]
    assert ligar.index('nome = "CmdLigar": valor = 0') < ligar.index("permissivo ausente")
    assert ligar.index('nome = "CmdLigar": valor = 0') < ligar.index("falha travada")
    reset = text.split('Case "BtnReset"\n', 1)[1].split('Case "BtnPermissivo"', 1)[0]
    assert reset.index('nome = "CmdReset": valor = 0') < reset.index("RESET RECUSADO")


def test_alias_existente_validado_antes_dos_links() -> None:
    text = _read_text("dashboard_onstart.vbs")
    assert text.index('tag.ParamItem <> itens(i)') < text.index('Links.CreateLink')
    assert 'tag.ParamDevice <> "1:"' in text
    assert 'tag.AllowWrite <> (rw(i) = 1)' in text
    assert 'Err.Raise 513' in text and 'Err.Raise 514' in text


def test_modo_booleano_usa_link_digital() -> None:
    text = _read_text("dashboard_onstart.vbs")
    assert 'CreateLink("Value", "Driver1.ModoAuto.Value", 3)' in text
    assert 'lnk.OnValue = "AUTO" : lnk.OffValue = "MANUAL"' in text


@pytest.mark.parametrize("name", VBS_FILES)
def test_nome_da_tela_nao_colide_com_demo(name: str) -> None:
    text = _read_text(name)
    assert "Sub Dashboard_SCADA_" in text
    assert "Dashboard01" not in text


def test_exemplo_nao_duplica_csv_ou_tags() -> None:
    assert not list(EXAMPLE_DIR.glob("*.csv")), "CSV e gerado pelo sync_tags.py"
    assert not list(EXAMPLE_DIR.glob("*.yaml")), "Nao duplicar o contrato canonico de tags"
