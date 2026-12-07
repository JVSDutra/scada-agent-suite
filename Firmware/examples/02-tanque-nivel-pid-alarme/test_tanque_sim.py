"""Tanque dinâmico comportamental: não executa ST nem se conecta ao CE."""
import pytest

from sim_support import DT, MemorySlave, TankPID, clamp


@pytest.fixture
def slave():
    io = MemorySlave()
    yield io
    io.close()


def tank_scan(io, pid):
    mv, alarms = pid.step(io.real(100), io.real(102), io.coil(20),
                          manual=io.real(104), kp=io.real(106), ki=io.real(108))
    io.real(104, mv)
    io.word(10, alarms)
    return mv


def test_pid_converge_com_tanque_dinamico(slave):
    io, pid = slave, TankPID()
    pv = 20.0
    io.real(102, 60.0)
    io.real(106, 2.0)
    io.real(108, 0.1)
    io.coil(20, True)
    for _ in range(1800):
        io.real(100, pv)
        mv = tank_scan(io, pid)
        assert 0 <= mv <= 100
        # Balanço: entrada 0.12*MV %/s, saída 0.08*PV %/s.
        pv = clamp(pv + DT * (0.12 * mv - 0.08 * pv))
    assert pv == pytest.approx(60.0, abs=0.3)
    assert io.real(104) == pytest.approx(40.0, abs=0.3)
    assert io.word(10) == 0


@pytest.mark.parametrize("pv,sp,expected", [(0.0, 100.0, 100.0), (100.0, 0.0, 0.0)])
def test_saturacao_anti_windup_e_recuperacao(pv, sp, expected):
    pid = TankPID()
    pid.step(50, 50, False, manual=50)
    pid.step(50, 50, True)
    mv, _ = pid.step(pv, sp, True)
    assert mv == expected
    frozen = pid.integral
    for _ in range(1000):
        mv, _ = pid.step(pv, sp, True)
        assert mv == expected
    assert pid.integral == frozen
    mv, _ = pid.step(50, 50, True)
    assert mv == pytest.approx(50.0), "Sem integral acumulada na saturação"


def test_manual_auto_sem_salto_e_retorno_manual():
    pid = TankPID()
    assert pid.step(20, 60, False, manual=37)[0] == 37
    assert pid.step(25, 70, True)[0] == 37  # Mudança de PV e SP na transição.
    assert pid.step(25, 70, True)[0] > 37
    assert pid.step(25, 70, False, manual=140)[0] == 100
    assert pid.step(25, 70, False, manual=-10)[0] == 0
    assert pid.step(25, 70, False, manual=42)[0] == 42
    assert pid.step(25, 70, True)[0] == 42


def test_derivada_na_medicao_sem_kick_de_setpoint():
    pid = TankPID()
    pid.step(50, 50, False, manual=50, ki=0, kd=1)
    pid.step(50, 50, True, ki=0, kd=1)
    assert pid.step(50, 60, True, ki=0, kd=1)[0] == 70
    assert pid.step(51, 60, True, ki=0, kd=1)[0] == pytest.approx(58)


def test_alarmes_bitmask_e_histerese_no_slave(slave):
    io, pid = slave, TankPID()
    io.real(106, 2)
    io.real(108, 0.1)
    for pv, mask in [(50, 0), (80, 2), (90, 3), (89, 3), (88, 2),
                     (79, 2), (78, 0), (20, 4), (10, 12), (11, 12),
                     (12, 4), (21, 4), (22, 0)]:
        io.real(100, pv)
        tank_scan(io, pid)
        assert io.word(10) == mask, f"PV={pv}"


def test_real_modicon_low_word_first(slave):
    slave.real(100, 1.0)
    assert slave.word(100) == 0x0000
    assert slave.word(101) == 0x3F80
    assert slave.real(100) == 1.0
