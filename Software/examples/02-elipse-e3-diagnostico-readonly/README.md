# E3-02 — Diagnóstico: alarmes, histórico e leitura Modbus

Consulta alarmes/histórico de uma base SQLite demonstrativa e, opcionalmente,
lê os estados da bomba no simulador CE. **Somente leitura.** O histórico de
exemplo não foi coletado do domínio E3; a leitura Modbus é ao vivo.

## Arquivos

| Arquivo | Papel |
| --- | --- |
| [sample_e3_hist.sql](sample_e3_hist.sql) | Base textual de exemplo, carregada em memória por padrão |
| [run_diagnostico.py](run_diagnostico.py) | Consultas SQLite e leitura Modbus do simulador |
| [test_modbus_readonly.py](test_modbus_readonly.py) | Verifica alvos, ausência de escrita/retry e fechamento em erro |

## Como reproduzir

Da raiz do clone, usando o ambiente preparado no [início rápido](../../../README.md):

```powershell
# Fixture em memória, sem E3 ou CE
.\.venv64\Scripts\python.exe Software/examples/02-elipse-e3-diagnostico-readonly/run_diagnostico.py

# Fixture e leitura ao vivo do simulador CE em RUN
.\.venv64\Scripts\python.exe Software/examples/02-elipse-e3-diagnostico-readonly/run_diagnostico.py --modbus

# Arquivo existente com o esquema da fixture, aberto somente para leitura
.\.venv64\Scripts\python.exe Software/examples/02-elipse-e3-diagnostico-readonly/run_diagnostico.py --db CAMINHO_EXISTENTE.sqlite

.\.venv64\Scripts\python.exe -m pytest -q Software/examples/02-elipse-e3-diagnostico-readonly
```

`--db` não cria um arquivo ausente nem carrega a fixture sobre uma base existente.
O arquivo deve conter as tabelas/colunas da fixture; não é um leitor universal
de qualquer banco de histórico E3. As consultas são predefinidas.

## Resultados de 07/12/2026

![Diagnóstico com fixture e leitura real](evidencias/aplicacao-2026-12-07/diagnostico_readonly.png)
*Dois alarmes e um registro histórico vêm da fixture; coils e EstadoCodigo são
leituras ao vivo do simulador. A imagem registra a execução anterior à integração.*

[Saída textual](evidencias/aplicacao-2026-12-07/diagnostico_fixture_e_modbus.txt)
e [demais evidências](evidencias/aplicacao-2026-12-07/). O modo Modbus lê coils
0–6 e holding 0, unit ID 1, sem escrita e com retries=0. Alvos diferentes de
127.0.0.1:502 são recusados. A base existente usa SQLite mode=ro e query_only=ON.
O fechamento do banco também ocorre se a comunicação falhar.

## Limites

`--e3-data-access` informa que não é implementado neste CLI. Para COM E3DataAccess,
use [e3_live_mcp.py](../../mcp/e3_live_mcp.py) com Python 32-bit. A conexão COM
verificada anteriormente não comprova coleta deste histórico pelo E3.
Nenhum alarme é reconhecido e nenhum comando é escrito pelo diagnóstico.

[Voltar aos quatro exemplos](../../../README.md) · [Contribuições](../../../Docs/CONTRIBUICOES.md)
