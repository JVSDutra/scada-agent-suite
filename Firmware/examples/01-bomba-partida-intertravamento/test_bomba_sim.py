"""Mesmos cenários contra slave comportamental (padrão) ou ST no CE (--ce-sim)."""


def test_parada_prioritaria(bomba_io):
    io = bomba_io
    io.coil(0, True)
    io.coil(1, True)
    io.scan()
    assert not io.coil(4)
    assert io.word(0) == 0
    io.coil(1, False)
    io.scan()
    assert not io.coil(4), "Soltar parada com start mantido não religa"


def test_permissivo_e_nova_borda(bomba_io):
    io = bomba_io
    io.coil(2, False)
    io.coil(0, True)
    io.scan()
    assert not io.coil(4)
    io.coil(2, True)
    io.scan()
    assert not io.coil(4)
    io.coil(0, False)
    io.scan()
    io.coil(0, True)
    io.scan()
    assert io.coil(4) and io.word(0) == 1
    io.coil(3, True)
    io.scan()
    assert io.word(0) == 2
    io.coil(2, False)
    io.scan()
    assert not io.coil(4)
    io.coil(2, True)
    io.scan()
    assert not io.coil(4)


def test_falha_travada_reset_sem_religamento(bomba_io):
    io = bomba_io
    io.coil(0, True)
    io.scan(35)
    assert io.coil(5) and not io.coil(4) and io.word(0) == 3
    io.coil(3, True)
    io.scan()
    assert io.coil(5), "Retorno tardio não reconhece falha"
    io.coil(6, True)
    io.scan()
    assert io.coil(5), "Reset com start/retorno mantidos é recusado"
    io.coil(6, False)
    io.coil(0, False)
    io.coil(3, False)
    io.scan()
    io.coil(6, True)
    io.scan()
    assert not io.coil(5) and not io.coil(4) and io.word(0) == 0
    io.coil(6, False)
    io.scan()
    assert not io.coil(4)
    io.coil(0, True)
    io.coil(3, True)
    io.scan()
    assert io.coil(4) and io.word(0) == 2


def test_perda_retorno_em_marcha(bomba_io):
    io = bomba_io
    io.coil(3, True)
    io.coil(0, True)
    io.scan()
    assert io.word(0) == 2
    io.coil(3, False)
    io.scan(35)
    assert io.coil(5) and not io.coil(4)


def test_retorno_antes_timeout(bomba_io):
    io = bomba_io
    io.coil(0, True)
    io.scan(10)
    assert io.coil(4) and not io.coil(5)
    io.coil(3, True)
    io.scan(35)
    assert io.coil(4) and not io.coil(5) and io.word(0) == 2
