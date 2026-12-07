"""Opções locais; nenhuma conexão CE ocorre sem --ce-sim."""
import pytest

from sim_support import MemorySlave, CESimulator


def pytest_addoption(parser):
    parser.addoption("--ce-sim", action="store_true", help="Executa bomba no CE em 127.0.0.1:502")


@pytest.fixture
def bomba_io(request):
    io = CESimulator() if request.config.getoption("--ce-sim") else MemorySlave()
    try:
        # Entradas de processo são injetáveis SOMENTE no projeto de simulação.
        io.coil(0, False)
        io.coil(1, True)
        io.coil(2, True)
        io.coil(3, False)
        io.coil(6, False)
        io.scan()
        io.coil(6, True)
        io.scan()
        io.coil(6, False)
        io.coil(1, False)
        io.scan()
        assert not io.coil(4) and not io.coil(5), "Projeto CE não está no estado inicial esperado"
        yield io
    finally:
        try:
            if io.connected:
                io.coil(0, False)
                io.coil(1, True)
                io.scan()
        finally:
            io.close()
