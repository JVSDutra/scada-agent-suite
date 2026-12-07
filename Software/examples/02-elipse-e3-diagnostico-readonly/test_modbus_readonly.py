"""Confere que o diagnóstico só lê, fecha a conexão e não faz retry."""
from types import SimpleNamespace

import pytest
import pymodbus.client

from run_diagnostico import consultar_modbus_readonly
from run_diagnostico import abrir_banco, SAMPLE_SQL
import sqlite3


@pytest.mark.parametrize("fail", [None, "connect", "coils", "words"])
def test_readonly_and_close(monkeypatch, fail):
    calls = []

    class Client:
        def __init__(self, host, **kwargs):
            assert host == "127.0.0.1"
            assert kwargs == {"port": 502, "timeout": 2, "retries": 0}

        def connect(self):
            calls.append("connect")
            return fail != "connect"

        def read_coils(self, address, **kwargs):
            calls.append("coils")
            assert (address, kwargs) == (0, {"count": 7, "device_id": 1})
            return SimpleNamespace(isError=lambda: fail == "coils",
                                   bits=[False, True, True, False, False, False, False])

        def read_holding_registers(self, address, **kwargs):
            calls.append("words")
            assert (address, kwargs) == (0, {"count": 1, "device_id": 1})
            return SimpleNamespace(isError=lambda: fail == "words", registers=[0])

        def close(self):
            calls.append("close")

    monkeypatch.setattr(pymodbus.client, "ModbusTcpClient", Client)
    if fail:
        with pytest.raises((ConnectionError, RuntimeError)):
            consultar_modbus_readonly("127.0.0.1", 502)
    else:
        result = consultar_modbus_readonly("127.0.0.1", 502)
        assert result["somente_leitura"] is True
        assert result["bomba"]["CmdParar"] is True
        assert result["EstadoCodigo"] == 0
    expected = ["connect"]
    if fail != "connect":
        expected.append("coils")
    if fail not in ("connect", "coils"):
        expected.append("words")
    assert calls == expected + ["close"]


@pytest.mark.parametrize("host,port", [("192.168.1.10", 502), ("127.0.0.1", 503)])
def test_reject_other_targets(host, port):
    with pytest.raises(ValueError, match="apenas o Simulador"):
        consultar_modbus_readonly(host, port)


def test_external_database_remains_readonly(tmp_path):
    path = tmp_path / "history.sqlite"
    with sqlite3.connect(path) as seed:
        seed.executescript(SAMPLE_SQL.read_text(encoding="utf-8"))
    before = path.read_bytes()
    conn = abrir_banco(str(path))
    try:
        assert conn.execute("SELECT COUNT(*) FROM HistoricoAlarmes").fetchone()[0] == 2
        with pytest.raises(sqlite3.OperationalError):
            conn.execute("DELETE FROM HistoricoAlarmes")
    finally:
        conn.close()
    assert path.read_bytes() == before
    missing = tmp_path / "missing.sqlite"
    with pytest.raises(sqlite3.OperationalError):
        abrir_banco(str(missing))
    assert not missing.exists()


def test_main_closes_database_when_modbus_fails(monkeypatch):
    import run_diagnostico as diag

    closed = []
    conn = abrir_banco(None)

    class TrackedConnection:
        def execute(self, *args, **kwargs):
            return conn.execute(*args, **kwargs)

        def close(self):
            closed.append(True)
            conn.close()

    def fail(*args):
        raise ConnectionError("Falha de comunicacao")

    monkeypatch.setattr(diag, "abrir_banco", lambda path: TrackedConnection())
    monkeypatch.setattr(diag, "consultar_modbus_readonly", fail)
    with pytest.raises(ConnectionError, match="Falha de comunicacao"):
        diag.main(["--modbus"])
    assert closed == [True]
