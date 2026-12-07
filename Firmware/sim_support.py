"""Oráculos comportamentais independentes do runtime ST; não são compiladores CE."""
import asyncio
import math
import struct
import time

from pymodbus.client import ModbusTcpClient
from pymodbus.server import ModbusTcpServer
from pymodbus.simulator import DataType, SimData, SimDevice

DT = 0.1


def clamp(value):
    return min(100.0, max(0.0, value))


class Pump:
    def __init__(self):
        self.running = self.fault = False
        self.prev_start = self.prev_reset = True
        self.missing_seconds = 0.0

    def step(self, start, stop, level, feedback, reset):
        start_edge = start and not self.prev_start
        reset_edge = reset and not self.prev_reset
        self.prev_start, self.prev_reset = start, reset
        if reset_edge and not start and not feedback:
            self.fault = False
            self.running = False
        if stop or not level or self.fault:
            self.running = False
        elif start_edge and not reset:
            self.running = True
        self.missing_seconds = self.missing_seconds + DT if self.running and not feedback else 0.0
        if self.missing_seconds >= 3.0 - 1e-9:
            self.fault = True
            self.running = False
        state = 3 if self.fault else (2 if feedback else 1) if self.running else 0
        return self.running, self.fault, state


class TankPID:
    """PID paralelo: Ki relativo a Kp [1/s], derivada na medição, tracking manual."""
    def __init__(self):
        self.integral = self.mv = 0.0
        self.prev_pv = None
        self.was_auto = False
        self.alarms = [False] * 4

    def step(self, pv, sp, auto, manual=0.0, kp=2.0, ki=0.1, kd=0.0):
        if not all(math.isfinite(x) for x in (pv, sp, manual, kp, ki, kd)):
            raise ValueError("O modelo requer entradas finitas; qualidade deve ser tratada a montante")
        error = clamp(sp) - pv
        p = max(0.0, kp) * error
        d = 0.0 if self.prev_pv is None else -max(0.0, kd) * (pv - self.prev_pv) / DT
        if not auto:
            self.mv = clamp(manual)
            self.integral = self.mv - p - d
        elif not self.was_auto:
            self.integral = self.mv - p - d
        else:
            increment = max(0.0, kp) * max(0.0, ki) * error * DT
            raw = p + self.integral + d
            if 0.0 <= raw <= 100.0 or (raw > 100.0 and increment < 0.0) or (raw < 0.0 and increment > 0.0):
                self.integral += increment
            self.mv = clamp(p + self.integral + d)
        self.prev_pv, self.was_auto = pv, auto
        for i, (threshold, high) in enumerate(((90, True), (80, True), (20, False), (10, False))):
            if high:
                if pv >= threshold:
                    self.alarms[i] = True
                elif pv <= threshold - 2:
                    self.alarms[i] = False
            else:
                if pv <= threshold:
                    self.alarms[i] = True
                elif pv >= threshold + 2:
                    self.alarms[i] = False
        return self.mv, sum(int(active) << i for i, active in enumerate(self.alarms))


class MemorySlave:
    """Datastore do slave PyModbus 3.16.3, sem bind TCP; offsets zero-based."""
    connected = True

    def __init__(self):
        self.loop = asyncio.new_event_loop()
        async def create():
            bits = lambda: [SimData(0, count=128, values=False, datatype=DataType.BITS)]
            words = lambda: [SimData(0, count=256, values=0, datatype=DataType.UINT16)]
            device = SimDevice(1, (bits(), bits(), words(), words()), use_bit_addressing=True)
            return ModbusTcpServer(device, address=("127.0.0.1", 0))
        self.server = self.loop.run_until_complete(create())
        self.pump = Pump()

    def coil(self, address, value=None):
        if value is not None:
            self.loop.run_until_complete(self.server.async_setValues(1, 5, address, [bool(value)]))
        return self.loop.run_until_complete(self.server.async_getValues(1, 1, address, 1))[0]

    def word(self, address, value=None):
        if value is not None:
            self.loop.run_until_complete(self.server.async_setValues(1, 6, address, [value]))
        return self.loop.run_until_complete(self.server.async_getValues(1, 3, address, 1))[0]

    def real(self, address, value=None):
        if value is not None:
            low, high = struct.unpack("<HH", struct.pack("<f", value))
            self.word(address, low)
            self.word(address + 1, high)
        return struct.unpack("<f", struct.pack("<HH", self.word(address), self.word(address + 1)))[0]

    def scan(self, count=1):
        for _ in range(count):
            running, fault, state = self.pump.step(*(self.coil(i) for i in (0, 1, 2, 3, 6)))
            self.coil(4, running)
            self.coil(5, fault)
            self.word(0, state)

    def close(self):
        self.loop.run_until_complete(self.server.shutdown())
        self.loop.close()
        self.connected = False


class CESimulator:
    """Alvo fixo; sem retries nem fallback silencioso para modelo em memória."""
    def __init__(self):
        self.client = ModbusTcpClient("127.0.0.1", port=502, timeout=2, retries=0)
        self.connected = self.client.connect()
        if not self.connected:
            self.client.close()
            raise ConnectionError("Simulador CE indisponível em 127.0.0.1:502")

    @staticmethod
    def checked(response):
        if response.isError():
            raise RuntimeError(f"Erro Modbus, sem retry: {response}")
        return response

    def coil(self, address, value=None):
        if value is not None:
            if address not in (0, 1, 2, 3, 6):
                raise ValueError("Escrita fora da allowlist da bomba de simulação")
            self.checked(self.client.write_coil(address, bool(value), device_id=1))
            return bool(value)
        return self.checked(self.client.read_coils(address, count=1, device_id=1)).bits[0]

    def word(self, address):
        return self.checked(self.client.read_holding_registers(address, count=1, device_id=1)).registers[0]

    def scan(self, count=1):
        # Espera de processo, nunca retry de comunicação. MAST configurada em 100 ms.
        time.sleep(count * DT + 0.05)

    def close(self):
        self.client.close()
        self.connected = False
