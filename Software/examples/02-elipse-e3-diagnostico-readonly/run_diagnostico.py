#!/usr/bin/env python3
"""Diagnostico read-only do historico do Elipse E3 (Exemplo 02)."""

from __future__ import annotations

import argparse
import json
import sqlite3
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence

EXAMPLE_DIR = Path(__file__).resolve().parent
SAMPLE_SQL = EXAMPLE_DIR / "sample_e3_hist.sql"


def abrir_banco(db_path: Optional[str] = None) -> sqlite3.Connection:
    """Usa fixture em memória ou abre arquivo existente sem permissão de escrita."""
    if db_path:
        conn = sqlite3.connect(Path(db_path).resolve().as_uri() + "?mode=ro", uri=True)
    else:
        conn = sqlite3.connect(":memory:")
        conn.executescript(SAMPLE_SQL.read_text(encoding="utf-8"))
    conn.execute("PRAGMA query_only = ON")
    return conn


def diagnosticar_alarmes(conn: sqlite3.Connection, limit: int = 200) -> List[Dict[str, Any]]:
    cur = conn.execute(
        "SELECT Timestamp, Tag, Valor, Qualidade, Nivel, Prioridade "
        "FROM HistoricoAlarmes ORDER BY Timestamp DESC LIMIT ?",
        (limit,),
    )
    columns = [d[0] for d in cur.description]
    return [dict(zip(columns, row)) for row in cur.fetchall()]


def diagnosticar_historico_tag(
    conn: sqlite3.Connection, tag: str, limit: int = 100
) -> List[Dict[str, Any]]:
    cur = conn.execute(
        "SELECT Timestamp, Valor, Qualidade FROM HistoricoTags "
        "WHERE Tag = ? ORDER BY Timestamp DESC LIMIT ?",
        (tag, limit),
    )
    columns = [d[0] for d in cur.description]
    return [dict(zip(columns, row)) for row in cur.fetchall()]


def relatar(alarmes: Sequence[Dict[str, Any]]) -> Dict[str, Any]:
    return {"total": len(alarmes), "alarmes": [dict(a) for a in alarmes]}


def consultar_modbus_readonly(host: str, port: int) -> Dict[str, Any]:
    """Consulta read-only via Modbus TCP (Simulador 127.0.0.1:502)."""
    if host != "127.0.0.1" or port != 502:
        raise ValueError("Este exemplo permite apenas o Simulador CE em 127.0.0.1:502")
    try:
        from pymodbus.client import ModbusTcpClient  # type: ignore[attr-defined]
    except Exception as exc:  # pragma: no cover - ambiente sem pymodbus
        raise SystemExit(f"pymodbus indisponivel: {exc}") from exc
    client = ModbusTcpClient(host, port=port, timeout=2, retries=0)
    try:
        if not client.connect():
            raise ConnectionError("Simulador CE indisponível; nenhuma nova tentativa foi feita")
        coils = client.read_coils(0, count=7, device_id=1)
        if coils.isError():
            raise RuntimeError(f"Leitura de coils falhou: {coils}")
        words = client.read_holding_registers(0, count=1, device_id=1)
        if words.isError():
            raise RuntimeError(f"Leitura de EstadoCodigo falhou: {words}")
        names = ("CmdLigar", "CmdParar", "PermissivoNivel", "RetornoMarcha",
                 "Ligada", "FalhaRetorno", "CmdReset")
        return {"fonte": "Simulador CE 127.0.0.1:502", "somente_leitura": True,
                "bomba": dict(zip(names, map(bool, coils.bits[:7]))),
                "EstadoCodigo": words.registers[0]}
    finally:
        client.close()


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Diagnostico read-only do historico do Elipse E3.")
    parser.add_argument("--db", default=None, help="Caminho SQLite de arquivo (default: SQLite efemero em memoria).")
    parser.add_argument("--tag", default="Bomba01.Ligada", help="Tag consultada no historico.")
    parser.add_argument("--limite", type=int, default=200, help="Limite de alarmes retornados.")
    parser.add_argument("--modbus", action="store_true", help="Modo opcional: diagnostico read-only via Modbus TCP.")
    parser.add_argument("--modbus-host", default="127.0.0.1")
    parser.add_argument("--modbus-port", type=int, default=502)
    parser.add_argument("--e3-data-access", action="store_true", help="Modo opcional: diagnostico read-only via E3DataAccess (COM 32-bit).")
    args = parser.parse_args(argv)

    if args.e3_data_access:
        parser.error("E3DataAccess não implementado neste CLI; use e3_live_mcp em Python 32-bit")

    conn = abrir_banco(args.db)
    try:
        alarmes = diagnosticar_alarmes(conn, args.limite)
        historico = diagnosticar_historico_tag(conn, args.tag)

        print("Diagnostico E3 (somente leitura)")
        print(f"  banco: {args.db} (somente leitura)" if args.db else
              "  banco: SQLite efemero (in memoria) a partir de sample_e3_hist.sql")
        print(f"  total de alarmes: {len(alarmes)}")
        for alarme in alarmes:
            print(f"   - {alarme}")
        print(f"  historico da tag {args.tag}: {len(historico)} registros")
        for registro in historico[:10]:
            print(f"   - {registro}")

        if args.modbus:
            print("Modo Modbus habilitado (read-only)")
            print(json.dumps(consultar_modbus_readonly(args.modbus_host, args.modbus_port),
                             ensure_ascii=False, indent=2))

    finally:
        conn.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
