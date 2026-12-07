#!/usr/bin/env python3
"""Diagnostico read-only do historico do Elipse E3 (Exemplo 02)."""

from __future__ import annotations

import argparse
import sqlite3
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence

EXAMPLE_DIR = Path(__file__).resolve().parent
SAMPLE_SQL = EXAMPLE_DIR / "sample_e3_hist.sql"


def abrir_banco(db_path: Optional[str] = None) -> sqlite3.Connection:
    """Abre SQLite efemero (memoria) e carrega o fixture SQL."""
    conn = sqlite3.connect(db_path if db_path else ":memory:")
    script = SAMPLE_SQL.read_text(encoding="utf-8")
    conn.executescript(script)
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


def consultar_modbus_readonly(host: str, port: int) -> None:
    """Consulta read-only via Modbus TCP (Simulador 127.0.0.1:502)."""
    try:
        from pymodbus.client import ModbusTcpClient  # type: ignore[attr-defined]
    except Exception as exc:  # pragma: no cover - ambiente sem pymodbus
        raise SystemExit(f"pymodbus indisponivel: {exc}") from exc
    # Placeholder: leitura read-only via Modbus TCP no Simulador (127.0.0.1:502)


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

    conn = abrir_banco(args.db)
    alarmes = diagnosticar_alarmes(conn, args.limite)
    historico = diagnosticar_historico_tag(conn, args.tag)

    print("Diagnostico E3 (somente leitura)")
    print("  banco: SQLite efemero (in memoria) a partir de sample_e3_hist.sql")
    print(f"  total de alarmes: {len(alarmes)}")
    for alarme in alarmes:
        print(f"   - {alarme}")
    print(f"  historico da tag {args.tag}: {len(historico)} registros")
    for registro in historico[:10]:
        print(f"   - {registro}")

    if args.modbus:
        print("Modo Modbus habilitado (read-only)")
        consultar_modbus_readonly(args.modbus_host, args.modbus_port)

    if args.e3_data_access:
        print("Modo E3DataAccess habilitado (read-only)")

    conn.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
