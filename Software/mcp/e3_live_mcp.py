"""e3-live — servidor MCP para Elipse E3 (contrato congelado em TOOLS_CONTRACT.md).

Expoe exatamente as 7 tools do contrato. Perfis: offline / simulador / bancada.
- COM E3DataAccess (Python 32-bit + pywin32): todas as chamadas COM rodam em um
  worker dedicado, sempre na mesma thread (STA), via fila.
- x64 / CI / sem pywin32: fallback simulado (memoria + SQLite de demonstracao).
- Simulador Modbus TCP opcional (pymodbus) quando E3_MCP_MODBUS_HOST esta definido.
- Escrita gated: E3_MCP_ENABLE_WRITE=1 + approval_token vinculado a sessao/alvo
  + allowlist + checagem de tipo/faixa. Historia: apenas consultas predefinidas
  somente leitura (nunca SQL arbitrario). Saidas sanitizadas contra prompt injection.

Variaveis de ambiente:
  E3_MCP_PROFILE            offline (padrao) | simulador | bancada
  E3_MCP_ENABLE_WRITE       1 habilita escrita (padrao 0)
  E3_MCP_APPROVAL_TOKEN     token de aprovacao HITL da sessao
  E3_MCP_WRITE_ALLOWLIST    paths E3 separados por virgula
  E3_MCP_SQLITE_PATH        banco historico (padrao: temp do sistema)
  E3_MCP_CANONICAL          tags_canonical.yaml (padrao: ../sync/tags_canonical.yaml)
  E3_MCP_COM_PROGID         ProgID E3DataAccess (validar na bancada)
  E3_MCP_MODBUS_HOST/PORT/DEVICE_ID  escravo Modbus do simulador
  E3_MCP_STUDIO_EXE         caminho do E3Studio.exe
  E3_MCP_FORCE_SIMULATED    1 forca fallback mesmo em 32-bit
"""
from __future__ import annotations

import concurrent.futures
import hmac
import importlib.util
import math
import os
import queue
import re
import shutil
import sqlite3
import struct
import subprocess
import sys
import tempfile
import threading
import unicodedata
import uuid
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable

import yaml
from mcp.server.mcpserver import MCPServer

CONTRACT_TOOLS = (
    "e3_status",
    "e3_backup_project",
    "e3_inspect_exports",
    "e3_read_tag",
    "e3_write_tag",
    "e3_query_history",
    "e3_launch_or_attach_studio",
)
PROFILES = ("offline", "simulador", "bancada")
MAX_QUERY_LIMIT = 1000

_TAG_PATH_RE = re.compile(r"^[A-Za-z0-9_][A-Za-z0-9_.\-]{0,127}$")
_INJECTION_RE = re.compile(
    r"ignore\s+(all\s+)?(previous|prior)\s+instructions"
    r"|disregard\s+(all\s+)?(previous|prior)\s+instructions"
    r"|ignore\s+as\s+instru[cç][oõ]es"
    r"|system\s+prompt|you\s+are\s+now|<\s*script"
    r"|begin\s+instruction|nova\s+instru[cç][aã]o",
    re.IGNORECASE,
)

# Consultas predefinidas somente leitura. Unico ponto de entrada SQL do servidor.
PREDEFINED_QUERIES: dict[str, str] = {
    "recent_history": (
        "SELECT tag_path, ts, value, quality FROM history "
        "ORDER BY ts DESC, id DESC LIMIT ?"
    ),
    "tag_summary": (
        "SELECT tag_path, COUNT(*) AS samples, MIN(value) AS min_value, "
        "MAX(value) AS max_value, AVG(value) AS avg_value "
        "FROM history GROUP BY tag_path ORDER BY tag_path LIMIT ?"
    ),
    "bad_quality": (
        "SELECT tag_path, ts, value, quality FROM history "
        "WHERE quality <> 'GOOD' ORDER BY ts DESC, id DESC LIMIT ?"
    ),
}

# Faixas de processo por path E3 (complementam o tipo IEC).
_RANGE_OVERRIDES: dict[str, tuple[float | None, float | None]] = {
    "Tanque01.NivelPV": (0.0, 100.0),
    "Tanque01.NivelSP": (0.0, 100.0),
    "Tanque01.ValvulaMV": (0.0, 100.0),
    "Tanque01.Kp": (0.0, 1.0e6),
    "Tanque01.Ki": (0.0, 1.0e6),
}

_DEFAULT_DEMO_TAGS = [
    {"path_e3": "Bomba01.CmdLigar", "iec_type": "BOOL", "direction": "RW",
     "modbus_area": "coil", "modbus_offset": 0, "words": 1, "unit": "", "scale": 1.0},
    {"path_e3": "Bomba01.FalhaRetorno", "iec_type": "BOOL", "direction": "R",
     "modbus_area": "coil", "modbus_offset": 5, "words": 1, "unit": "", "scale": 1.0},
    {"path_e3": "Tanque01.NivelPV", "iec_type": "REAL", "direction": "R",
     "modbus_area": "holding", "modbus_offset": 100, "words": 2, "unit": "%", "scale": 1.0},
    {"path_e3": "Tanque01.NivelSP", "iec_type": "REAL", "direction": "RW",
     "modbus_area": "holding", "modbus_offset": 102, "words": 2, "unit": "%", "scale": 1.0},
    {"path_e3": "Tanque01.ValvulaMV", "iec_type": "REAL", "direction": "RW",
     "modbus_area": "holding", "modbus_offset": 104, "words": 2, "unit": "%", "scale": 1.0},
]


def utcnow_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def sanitize_text(value: Any, max_len: int = 400) -> tuple[str, bool]:
    """Neutraliza controles/formatos invisiveis e sinaliza texto com cara de instrucao.

    Retorna (texto_limpo, injection_suspected). O texto e sempre dado, nunca ordem.
    """
    text = str(value)
    suspected = bool(_INJECTION_RE.search(text))
    cleaned = "".join(
        " " if unicodedata.category(ch)[0] == "C" else ch for ch in text
    )
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    if len(cleaned) > max_len:
        cleaned = cleaned[:max_len] + "..."
    return cleaned, suspected


def _ok(**payload: Any) -> dict:
    return {"ok": True, **payload}


def _err(code: str, message: str, **extra: Any) -> dict:
    msg, _ = sanitize_text(message)
    return {"ok": False, "error": {"code": code, "message": msg}, **extra}


def _valid_tag_path(tag_path: Any) -> bool:
    return isinstance(tag_path, str) and bool(_TAG_PATH_RE.match(tag_path))


@dataclass
class TagSpec:
    path_e3: str
    iec_type: str
    direction: str = "R"
    unit: str = ""
    scale: float = 1.0
    words: int = 1
    modbus_area: str = "holding"
    modbus_offset: int = 0
    vmin: float | None = None
    vmax: float | None = None


def _spec_from_dict(t: dict) -> TagSpec:
    iec = str(t.get("iec_type", "BOOL")).upper()
    path = str(t["path_e3"])
    vmin, vmax = _RANGE_OVERRIDES.get(path, (None, None))
    if iec == "INT":
        vmin = -32768 if vmin is None else vmin
        vmax = 32767 if vmax is None else vmax
    elif iec == "DINT":
        vmin = -(2**31) if vmin is None else vmin
        vmax = 2**31 - 1 if vmax is None else vmax
    elif iec == "WORD":
        vmin = 0 if vmin is None else vmin
        vmax = 65535 if vmax is None else vmax
    return TagSpec(
        path_e3=path,
        iec_type=iec,
        direction=str(t.get("direction", "R")).upper(),
        unit=str(t.get("unit", "")),
        scale=float(t.get("scale", 1.0)),
        words=int(t.get("words", 2 if iec in ("REAL", "DINT") else 1)),
        modbus_area=str(t.get("modbus_area", "coil" if iec == "BOOL" else "holding")),
        modbus_offset=int(t.get("modbus_offset", 0)),
        vmin=vmin,
        vmax=vmax,
    )


def load_tag_specs(canonical_path: str | Path) -> dict[str, TagSpec]:
    p = Path(canonical_path)
    if p.is_file():
        data = yaml.safe_load(p.read_text(encoding="utf-8")) or {}
        tags = data.get("tags", [])
    else:
        tags = _DEFAULT_DEMO_TAGS
    return {str(t["path_e3"]): _spec_from_dict(t) for t in tags}


def default_value(spec: TagSpec) -> Any:
    if spec.iec_type == "BOOL":
        return False
    if spec.iec_type in ("INT", "DINT", "WORD"):
        return 0
    return 0.0


@dataclass
class ServerConfig:
    profile: str = "offline"
    enable_write: bool = False
    approval_token: str = ""
    allowlist: tuple[str, ...] = ()
    sqlite_path: str = ""
    canonical_path: str = ""
    com_progid: str = "E3DataAccess.E3DataAccess"
    modbus_host: str = ""
    modbus_port: int = 502
    modbus_device_id: int = 1
    studio_exe: str = ""
    force_simulated: bool = False

    def __post_init__(self) -> None:
        self.profile = str(self.profile).lower()
        if self.profile not in PROFILES:
            raise ValueError(f"perfil invalido: {self.profile!r} (use {PROFILES})")
        if self.profile == "simulador" and self.modbus_host:
            if self.modbus_host != "127.0.0.1" or self.modbus_port != 502:
                raise ValueError("perfil simulador exige Modbus em 127.0.0.1:502")
        if not self.sqlite_path:
            self.sqlite_path = str(Path(tempfile.gettempdir()) / "e3_live_mcp_history.sqlite")
        if not self.canonical_path:
            self.canonical_path = str(
                Path(__file__).resolve().parent.parent / "sync" / "tags_canonical.yaml"
            )

    @classmethod
    def from_env(cls) -> "ServerConfig":
        allow = tuple(
            x.strip() for x in os.environ.get("E3_MCP_WRITE_ALLOWLIST", "").split(",")
            if x.strip()
        )
        return cls(
            profile=os.environ.get("E3_MCP_PROFILE", "offline"),
            enable_write=os.environ.get("E3_MCP_ENABLE_WRITE") == "1",
            approval_token=os.environ.get("E3_MCP_APPROVAL_TOKEN", ""),
            allowlist=allow,
            sqlite_path=os.environ.get("E3_MCP_SQLITE_PATH", ""),
            canonical_path=os.environ.get("E3_MCP_CANONICAL", ""),
            com_progid=os.environ.get("E3_MCP_COM_PROGID", "E3DataAccess.E3DataAccess"),
            modbus_host=os.environ.get("E3_MCP_MODBUS_HOST", ""),
            modbus_port=int(os.environ.get("E3_MCP_MODBUS_PORT", "502")),
            modbus_device_id=int(os.environ.get("E3_MCP_MODBUS_DEVICE_ID", "1")),
            studio_exe=os.environ.get("E3_MCP_STUDIO_EXE", ""),
            force_simulated=os.environ.get("E3_MCP_FORCE_SIMULATED") == "1",
        )


class COMWorker:
    """Thread STA dedicada: toda chamada COM E3DataAccess executa somente aqui."""

    def __init__(self, name: str = "e3-com-worker") -> None:
        self._queue: queue.Queue = queue.Queue()
        self._thread = threading.Thread(target=self._run, name=name, daemon=True)
        self._started = False
        self.thread_ident: int | None = None

    def start(self) -> None:
        if not self._started:
            self._thread.start()
            self._started = True

    def _run(self) -> None:
        self.thread_ident = threading.get_ident()
        pythoncom = None
        try:
            import pythoncom  # type: ignore
            pythoncom.CoInitialize()
        except ImportError:
            pythoncom = None
        try:
            while True:
                item = self._queue.get()
                if item is None:
                    break
                fn, fut = item
                try:
                    fut.set_result(fn())
                except BaseException as exc:  # noqa: BLE001 - repassa ao caller
                    fut.set_exception(exc)
        finally:
            if pythoncom is not None:
                pythoncom.CoUninitialize()

    def submit(self, fn: Callable[[], Any], timeout: float = 15.0) -> Any:
        self.start()
        fut: concurrent.futures.Future = concurrent.futures.Future()
        self._queue.put((fn, fut))
        return fut.result(timeout)

    def stop(self) -> None:
        if self._started:
            self._queue.put(None)
            self._thread.join(timeout=5)
            self._started = False


class E3ComAccess:
    """Adapter E3DataAccess via COM. ProgID/metodos devem ser validados na bancada."""

    def __init__(self, progid: str, read_method: str = "ReadValue",
                 write_method: str = "WriteValue") -> None:
        import win32com.client  # type: ignore
        self._access = win32com.client.Dispatch(progid)
        self._read_method = read_method
        self._write_method = write_method

    def read(self, tag_path: str) -> dict:
        raw = getattr(self._access, self._read_method)(tag_path)
        if isinstance(raw, (tuple, list)) and len(raw) >= 1:
            value = raw[0]
            quality = str(raw[1]) if len(raw) > 1 else "GOOD"
            ts = str(raw[2]) if len(raw) > 2 else utcnow_iso()
        else:
            value, quality, ts = raw, "GOOD", utcnow_iso()
        return {"value": value, "quality": quality, "timestamp": ts}

    def write(self, tag_path: str, value: Any) -> None:
        getattr(self._access, self._write_method)(tag_path, value)


def decode_registers(regs: list[int], iec_type: str) -> Any:
    """Modicon low-word-first: primeiro registrador = word baixa."""
    if iec_type == "REAL":
        return struct.unpack("<f", struct.pack("<HH", regs[0], regs[1]))[0]
    if iec_type == "DINT":
        return struct.unpack("<i", struct.pack("<HH", regs[0], regs[1]))[0]
    v = int(regs[0])
    if iec_type == "WORD":
        return v
    return v - 0x10000 if v >= 0x8000 else v


def encode_registers(value: Any, iec_type: str) -> list[int]:
    if iec_type == "REAL":
        return list(struct.unpack("<HH", struct.pack("<f", float(value))))
    if iec_type == "DINT":
        return list(struct.unpack("<HH", struct.pack("<i", int(value))))
    return [int(value) & 0xFFFF]


class ModbusBridge:
    """Ponte Modbus TCP do perfil simulador (pymodbus 3.x, device_id)."""

    def __init__(self, host: str, port: int = 502, device_id: int = 1,
                 client: Any = None) -> None:
        self.host = host
        self.port = port
        self.device_id = device_id
        self._client = client
        self._own_client = client is None

    def _ensure(self) -> Any:
        if self._client is None:
            from pymodbus.client import ModbusTcpClient
            self._client = ModbusTcpClient(self.host, port=self.port, retries=0)
            self._client.connect()
        return self._client

    def read(self, spec: TagSpec) -> Any:
        c = self._ensure()
        if spec.modbus_area == "coil":
            rr = c.read_coils(spec.modbus_offset, count=1, device_id=self.device_id)
            if rr.isError():
                raise ConnectionError(f"erro Modbus lendo coil {spec.modbus_offset}")
            return bool(rr.bits[0])
        rr = c.read_holding_registers(
            spec.modbus_offset, count=spec.words, device_id=self.device_id
        )
        if rr.isError():
            raise ConnectionError(f"erro Modbus lendo holding {spec.modbus_offset}")
        return decode_registers(list(rr.registers), spec.iec_type)

    def write(self, spec: TagSpec, value: Any) -> None:
        c = self._ensure()
        if spec.modbus_area == "coil":
            rr = c.write_coil(spec.modbus_offset, bool(value), device_id=self.device_id)
        else:
            rr = c.write_registers(
                spec.modbus_offset, encode_registers(value, spec.iec_type),
                device_id=self.device_id,
            )
        if rr.isError():
            raise ConnectionError(f"erro Modbus escrevendo {spec.path_e3}")

    def close(self) -> None:
        if self._own_client and self._client is not None:
            self._client.close()
            self._client = None


def coerce_value(spec: TagSpec, value: Any) -> Any:
    """Checagem de tipo/faixa para escrita. Levanta TypeError/ValueError."""
    iec = spec.iec_type
    if iec == "BOOL":
        if isinstance(value, bool):
            out: Any = value
        elif isinstance(value, int) and value in (0, 1):
            out = bool(value)
        else:
            raise TypeError(f"BOOL exige bool ou 0/1, recebeu {type(value).__name__}")
    elif iec in ("INT", "DINT", "WORD"):
        if isinstance(value, bool) or not isinstance(value, int):
            raise TypeError(f"{iec} exige int, recebeu {type(value).__name__}")
        out = value
    elif iec == "REAL":
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise TypeError(f"REAL exige numero, recebeu {type(value).__name__}")
        out = float(value)
        if not math.isfinite(out):
            raise TypeError("REAL exige valor finito")
    else:
        raise TypeError(f"tipo IEC nao suportado: {iec}")
    if isinstance(out, (int, float)) and not isinstance(out, bool):
        if spec.vmin is not None and out < spec.vmin:
            raise ValueError(f"valor {out} abaixo do minimo {spec.vmin}")
        if spec.vmax is not None and out > spec.vmax:
            raise ValueError(f"valor {out} acima do maximo {spec.vmax}")
    return out


def _default_process_lister() -> bool:
    if sys.platform != "win32":
        return False
    try:
        out = subprocess.run(
            ["tasklist", "/FI", "IMAGENAME eq E3Studio.exe", "/FO", "CSV", "/NH"],
            capture_output=True, text=True, timeout=10,
        ).stdout.lower()
    except (OSError, subprocess.SubprocessError):
        return False
    return "e3studio.exe" in out


def _default_launcher(argv: list[str]) -> None:
    subprocess.Popen(argv, close_fds=True)  # noqa: S603 - caminho validado antes


class E3Live:
    """Nucleo do servidor e3-live (independente do transporte MCP)."""

    def __init__(self, config: ServerConfig | None = None, *,
                 com_access_factory: Callable[[], Any] | None = None,
                 modbus_client: Any = None,
                 process_lister: Callable[[], bool] | None = None,
                 launcher: Callable[[list[str]], None] | None = None) -> None:
        self.config = config or ServerConfig.from_env()
        self.session_id = uuid.uuid4().hex
        self.specs = load_tag_specs(self.config.canonical_path)
        self._store: dict[str, Any] = {p: default_value(s) for p, s in self.specs.items()}
        self._worker: COMWorker | None = None
        self._com: Any = None
        self._com_error: str | None = None
        self._modbus: ModbusBridge | None = None
        self._process_lister = process_lister or _default_process_lister
        self._launcher = launcher or _default_launcher
        self._approvals: dict[str, dict] = {}
        if self.config.approval_token:
            self._approvals[self.config.approval_token] = {
                "session_id": self.session_id,
                "targets": set(self.config.allowlist),
            }
        self.mode = self._select_mode(com_access_factory)
        if self.config.profile == "simulador" and self.config.modbus_host:
            self._modbus = ModbusBridge(
                self.config.modbus_host, self.config.modbus_port,
                self.config.modbus_device_id, client=modbus_client,
            )
        self._init_history()

    # ------------------------------------------------------------------ setup
    def _com_capable(self) -> bool:
        return (
            sys.platform == "win32"
            and struct.calcsize("P") == 4
            and importlib.util.find_spec("win32com") is not None
            and self.config.profile in ("simulador", "bancada")
            and not self.config.force_simulated
        )

    def _select_mode(self, com_access_factory: Callable[[], Any] | None) -> str:
        if self.config.profile == "offline":
            return "simulado"
        if com_access_factory is not None:
            self._worker = COMWorker()
            try:
                self._com = self._worker.submit(com_access_factory)
                return "com"
            except Exception as exc:  # noqa: BLE001
                self._com_error = sanitize_text(exc)[0]
                self._worker.stop()
                self._worker = None
                return "simulado"
        if self._com_capable():
            self._worker = COMWorker()
            progid = self.config.com_progid
            try:
                self._com = self._worker.submit(lambda: E3ComAccess(progid))
                return "com"
            except Exception as exc:  # noqa: BLE001
                self._com_error = sanitize_text(exc)[0]
                self._worker.stop()
                self._worker = None
        return "simulado"

    def _init_history(self) -> None:
        con = sqlite3.connect(self.config.sqlite_path)
        try:
            con.execute(
                "CREATE TABLE IF NOT EXISTS history ("
                "id INTEGER PRIMARY KEY AUTOINCREMENT, "
                "tag_path TEXT NOT NULL, ts TEXT NOT NULL, "
                "value REAL, quality TEXT NOT NULL)"
            )
            n = con.execute("SELECT COUNT(*) FROM history").fetchone()[0]
            if n == 0 and self.mode == "simulado":
                con.executemany(
                    "INSERT INTO history (tag_path, ts, value, quality) VALUES (?,?,?,?)",
                    [
                        ("Tanque01.NivelPV", "2026-01-01T00:00:00+00:00", 42.5, "GOOD"),
                        ("Tanque01.NivelPV", "2026-01-01T00:01:00+00:00", 43.0, "GOOD"),
                        ("Tanque01.NivelSP", "2026-01-01T00:00:00+00:00", 50.0, "GOOD"),
                        ("Bomba01.CmdLigar", "2026-01-01T00:00:00+00:00", 1.0, "GOOD"),
                        ("Bomba01.FalhaRetorno", "2026-01-01T00:02:00+00:00", 1.0, "BAD"),
                    ],
                )
            con.commit()
        finally:
            con.close()

    def _append_history(self, tag_path: str, value: Any, quality: str = "GOOD") -> None:
        con = sqlite3.connect(self.config.sqlite_path)
        try:
            con.execute(
                "INSERT INTO history (tag_path, ts, value, quality) VALUES (?,?,?,?)",
                (tag_path, utcnow_iso(), float(value) if not isinstance(value, bool)
                 else float(int(value)), quality),
            )
            con.commit()
        finally:
            con.close()

    def close(self) -> None:
        if self._worker is not None:
            self._worker.stop()
        if self._modbus is not None:
            self._modbus.close()

    # ------------------------------------------------------------------ tools
    def status(self) -> dict:
        if self._modbus is not None:
            backend, connection = "modbus", "modbus_configurado"
        elif self.mode == "com":
            backend, connection = "E3DataAccess COM", "com_ok"
        else:
            backend = "SQLite + memoria (simulado)"
            connection = "com_erro" if self._com_error else "simulado_local"
        return _ok(
            profile=self.config.profile,
            mode=self.mode,
            backend=backend,
            connection=connection,
            session_id=self.session_id,
            python_bitness=struct.calcsize("P") * 8,
            write_enabled=self.config.enable_write,
            approval_configured=bool(self.config.approval_token),
            allowlist=list(self.config.allowlist),
            predefined_queries=sorted(PREDEFINED_QUERIES),
            contract_tools=list(CONTRACT_TOOLS),
            sanitization="ativo",
            com_error=self._com_error,
        )

    def backup_project(self, project_dir: str, backup_root: str) -> dict:
        p = Path(project_dir).expanduser().resolve()
        if not p.is_dir():
            return _err("PROJECT_NOT_FOUND", f"pasta do projeto nao encontrada: {p}")
        root = Path(backup_root).expanduser().resolve()
        if root == p or p in root.parents:
            return _err("BACKUP_INSIDE_PROJECT", "backup_root nao pode ficar dentro do projeto")
        root.mkdir(parents=True, exist_ok=True)
        ts = datetime.now().strftime("%Y-%m-%d_%H%M%S")
        dest = root / f"{ts}_{p.name}"
        if dest.exists():
            return _err("BACKUP_EXISTS", f"ja existe backup em {dest}")
        shutil.copytree(p, dest)
        count = sum(1 for f in dest.rglob("*") if f.is_file())
        name, _ = sanitize_text(p.name)
        return _ok(backup_dir=str(dest), timestamp=ts, files_copied=count, project=name)

    def inspect_exports(self, exports_dir: str) -> dict:
        d = Path(exports_dir).expanduser().resolve()
        if not d.is_dir():
            return _err("EXPORTS_NOT_FOUND", f"pasta de exports nao encontrada: {d}")
        files: list[dict] = []
        for f in sorted(d.iterdir()):
            if not f.is_file():
                continue
            suffix = f.suffix.lower()
            if suffix not in (".vbs", ".csv"):
                continue
            data = f.read_bytes()
            issues: list[str] = []
            encoding = "desconhecido"
            text: str | None = None
            if suffix == ".vbs":
                if data.startswith((b"\xff\xfe", b"\xfe\xff")):
                    issues.append("bom_utf16")
                elif data.startswith(b"\xef\xbb\xbf"):
                    issues.append("bom_utf8")
                try:
                    text = data.decode("cp1252")
                    encoding = "cp1252"
                except UnicodeDecodeError:
                    try:
                        text = data.decode("utf-8")
                        encoding = "utf-8"
                        issues.append("nao_cp1252")
                    except UnicodeDecodeError:
                        issues.append("encoding_invalido")
            else:
                try:
                    text = data.decode("utf-8-sig")
                    encoding = "utf-8"
                except UnicodeDecodeError:
                    try:
                        text = data.decode("cp1252")
                        encoding = "cp1252"
                    except UnicodeDecodeError:
                        issues.append("encoding_invalido")
            name, suspected = sanitize_text(f.name)
            entry = {
                "name": name,
                "kind": suffix.lstrip("."),
                "encoding": encoding,
                "size_bytes": len(data),
                "ok": not issues,
                "issues": issues,
                "injection_suspected": suspected,
            }
            if text is not None:
                entry["line_count"] = len(text.splitlines())
            files.append(entry)
        vbs = [e for e in files if e["kind"] == "vbs"]
        return _ok(
            files=files,
            summary={
                "total": len(files),
                "vbs": len(vbs),
                "vbs_ok": sum(1 for e in vbs if e["ok"]),
                "csv": sum(1 for e in files if e["kind"] == "csv"),
            },
        )

    def read_tag(self, tag_path: str) -> dict:
        if not _valid_tag_path(tag_path):
            return _err("TAG_PATH_INVALID", f"path de tag invalido: {tag_path!r}")
        if self.config.profile == "offline":
            return _err("PROFILE_OFFLINE", "perfil offline nao permite leitura ao vivo")
        spec = self.specs.get(tag_path)
        try:
            if self._modbus is not None:
                if spec is None:
                    return _err("TAG_UNKNOWN", f"tag fora do canonical: {tag_path}")
                value = self._modbus.read(spec)
                source = "modbus"
            elif self.mode == "com":
                result = self._worker.submit(lambda: self._com.read(tag_path))
                value = result["value"]
                quality, _ = sanitize_text(result.get("quality", "GOOD"))
                ts, _ = sanitize_text(result.get("timestamp", utcnow_iso()))
                return _ok(tag_path=tag_path, value=value, quality=quality,
                           timestamp=ts, source="com")
            else:
                if spec is None:
                    return _err("TAG_UNKNOWN", f"tag fora do canonical: {tag_path}")
                value = self._store[tag_path]
                source = "simulado"
        except ConnectionError as exc:
            return _err("MODBUS_ERROR", str(exc))
        except Exception as exc:  # noqa: BLE001
            return _err("READ_FAILED", sanitize_text(exc)[0])
        if isinstance(value, str):
            value, _ = sanitize_text(value)
        return _ok(tag_path=tag_path, value=value, quality="GOOD",
                   timestamp=utcnow_iso(), source=source)

    def _check_approval(self, tag_path: str, approval_token: str) -> dict | None:
        for token, reg in self._approvals.items():
            if hmac.compare_digest(str(token), str(approval_token or "")):
                if reg["session_id"] != self.session_id:
                    return _err("WRITE_APPROVAL_INVALID", "token de outra sessao")
                if tag_path not in reg["targets"]:
                    return _err("WRITE_APPROVAL_TARGET",
                                f"aprovacao nao cobre o alvo {tag_path}")
                return None
        return _err("WRITE_APPROVAL_INVALID",
                    "approval_token ausente ou invalido para esta sessao")

    def write_tag(self, tag_path: str, value: Any, approval_token: str) -> dict:
        if not _valid_tag_path(tag_path):
            return _err("TAG_PATH_INVALID", f"path de tag invalido: {tag_path!r}")
        if self.config.profile == "offline":
            return _err("WRITE_BLOCKED_PROFILE", "perfil offline nunca escreve tags")
        if not self.config.enable_write:
            return _err("WRITE_DISABLED", "escrita desabilitada (E3_MCP_ENABLE_WRITE != 1)")
        approval_err = self._check_approval(tag_path, approval_token)
        if approval_err is not None:
            return approval_err
        if tag_path not in self.config.allowlist:
            return _err("WRITE_NOT_ALLOWLISTED", f"tag fora da allowlist: {tag_path}")
        spec = self.specs.get(tag_path)
        if spec is None:
            return _err("TAG_UNKNOWN", f"tag fora do canonical: {tag_path}")
        if spec.direction != "RW":
            return _err("WRITE_READ_ONLY", f"tag {tag_path} e somente leitura (R)")
        try:
            coerced = coerce_value(spec, value)
        except TypeError as exc:
            return _err("WRITE_TYPE_INVALID", str(exc))
        except ValueError as exc:
            return _err("WRITE_RANGE_INVALID", str(exc))
        previous = self._store.get(tag_path)
        try:
            if self._modbus is not None:
                self._modbus.write(spec, coerced)
                source = "modbus"
            elif self.mode == "com":
                self._worker.submit(lambda: self._com.write(tag_path, coerced))
                source = "com"
            else:
                source = "simulado"
            self._store[tag_path] = coerced
        except ConnectionError as exc:
            return _err("MODBUS_ERROR", str(exc))
        except Exception as exc:  # noqa: BLE001
            return _err("WRITE_FAILED", sanitize_text(exc)[0])
        self._append_history(tag_path, coerced)
        return _ok(tag_path=tag_path, value=coerced, previous_value=previous,
                   source=source, timestamp=utcnow_iso())

    def query_history(self, query_name: str, limit: int = 100) -> dict:
        if not isinstance(query_name, str) or query_name not in PREDEFINED_QUERIES:
            return _err(
                "QUERY_NOT_PREDEFINED",
                f"consulta nao predefinida: {query_name!r}; "
                f"permitidas: {sorted(PREDEFINED_QUERIES)} (SQL arbitrario e proibido)",
            )
        try:
            n = int(limit)
        except (TypeError, ValueError):
            return _err("LIMIT_INVALID", f"limit invalido: {limit!r}")
        n = max(1, min(n, MAX_QUERY_LIMIT))
        sql = PREDEFINED_QUERIES[query_name]
        uri = Path(self.config.sqlite_path).resolve().as_uri() + "?mode=ro"
        con = sqlite3.connect(uri, uri=True)
        try:
            con.row_factory = sqlite3.Row
            rows = con.execute(sql, (n,)).fetchall()
        finally:
            con.close()
        out = []
        suspected_any = False
        for r in rows:
            item = {}
            for k in r.keys():
                v = r[k]
                if isinstance(v, str):
                    v, suspected = sanitize_text(v)
                    suspected_any = suspected_any or suspected
                item[k] = v
            out.append(item)
        return _ok(query_name=query_name, limit=n, rows=out, row_count=len(out),
                   injection_suspected=suspected_any)

    def launch_or_attach_studio(self, domain_or_prj_path: str) -> dict:
        if self.config.profile == "offline":
            return _err("PROFILE_OFFLINE", "perfil offline nao abre o E3Studio")
        arg, _ = sanitize_text(domain_or_prj_path)
        if not arg:
            return _err("ARG_INVALID", "informe um dominio ou caminho de projeto .prj")
        if self._process_lister():
            return _ok(action="attached", already_running=True, target=arg)
        exe = self.config.studio_exe
        if not exe:
            return _err("STUDIO_NOT_CONFIGURED", "E3_MCP_STUDIO_EXE nao configurado")
        exe_p = Path(exe)
        if not exe_p.is_file():
            return _err("STUDIO_NOT_FOUND", f"E3Studio.exe nao encontrado: {exe_p}")
        launch_arg = arg
        if arg.lower().endswith(".prj") or "\\" in arg or "/" in arg:
            p = Path(arg).expanduser()
            if not p.is_file():
                return _err("PROJECT_NOT_FOUND", f"projeto nao encontrado: {p}")
            launch_arg = str(p.resolve())
        self._launcher([str(exe_p), launch_arg])
        return _ok(action="launched", already_running=False, exe=str(exe_p),
                   target=arg, ui_automation=False)


# ---------------------------------------------------------------------- MCP
mcp = MCPServer("e3-live")
_default_server: E3Live | None = None


def _get_server() -> E3Live:
    global _default_server
    if _default_server is None:
        _default_server = E3Live()
    return _default_server


@mcp.tool()
def e3_status() -> dict:
    """Perfil ativo (offline/simulador/bancada), modo COM/SQLite, conexao e flags de seguranca."""
    return _get_server().status()


@mcp.tool()
def e3_backup_project(project_dir: str, backup_root: str) -> dict:
    """Copia datada (AAAA-MM-DD_HHMMSS) da pasta do projeto E3 antes de qualquer edicao."""
    return _get_server().backup_project(project_dir, backup_root)


@mcp.tool()
def e3_inspect_exports(exports_dir: str) -> dict:
    """Lista e valida .vbs (encoding CP1252) e .csv exportados do E3Studio."""
    return _get_server().inspect_exports(exports_dir)


@mcp.tool()
def e3_read_tag(tag_path: str) -> dict:
    """Le valor, qualidade e timestamp de uma tag no E3Server (fila COM) ou simulado."""
    return _get_server().read_tag(tag_path)


@mcp.tool()
def e3_write_tag(tag_path: str, value: bool | int | float, approval_token: str) -> dict:
    """Escreve tag somente com E3_MCP_ENABLE_WRITE=1, approval_token valido e allowlist/tipo/faixa."""
    return _get_server().write_tag(tag_path, value, approval_token)


@mcp.tool()
def e3_query_history(query_name: str, limit: int = 100) -> dict:
    """Consulta somente leitura predefinida no historico (nunca SQL arbitrario)."""
    return _get_server().query_history(query_name, limit)


@mcp.tool()
def e3_launch_or_attach_studio(domain_or_prj_path: str) -> dict:
    """Abre o E3Studio.exe (ou verifica janela ja aberta) em modo controlado, sem cliques de UI."""
    return _get_server().launch_or_attach_studio(domain_or_prj_path)


if __name__ == "__main__":
    mcp.run()
