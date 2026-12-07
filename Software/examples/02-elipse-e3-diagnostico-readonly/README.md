# Exemplo 02 — Diagnóstico Elipse E3 (somente leitura)

**Data:** 06/12/2026
**Agente:** OpenCode (`opencode/flint-40b-free`, esforço `medium`) — subagente de implementação do orquestrador T3 (thread `f83ca2eb-8547-4d03-b028-305c1dba2031`).

## Objetivo

- Rodar diagnóstico de alarmes e histórico do **Elipse E3** a partir de fixture SQL textual.
- Criar **SQLite efêmero em memória** a partir de `sample_e3_hist.sql`, ou consultar um arquivo existente com `--db` em modo SQLite `mode=ro`.

## Arquivos

| Arquivo | Papel |
| :--- | :--- |
| `sample_e3_hist.sql` | Fixture SQL textual (`.sql`); **zero arquivo `.db` binário** versionado no repositório. |
| `run_diagnostico.py` | Diagnóstico da fixture/SQLite existente e leitura Modbus real do simulador local. |

## Como rodar

```bash
python Software/examples/02-elipse-e3-diagnostico-readonly/run_diagnostico.py
python Software/examples/02-elipse-e3-diagnostico-readonly/run_diagnostico.py --modbus --modbus-host 127.0.0.1 --modbus-port 502
python Software/examples/02-elipse-e3-diagnostico-readonly/run_diagnostico.py --db CAMINHO_EXISTENTE.sqlite
```

## Regras

- Diagnóstico **somente leitura** (`PRAGMA query_only = ON` após carga do fixture).
- Consultas de histórico via `e3_query_history` (consulta **predefinida**; nunca SQL arbitrário).
- Modbus TCP não possui autenticação nem criptografia — não é fronteira de segurança; leitura apenas em **Simulador** (`127.0.0.1:502`).
- `E3DataAccess` requer processo **32-bit** e conexão serializada (mesma thread).

## Validação em 07/12/2026

`--modbus` lê coils 0–6 e `%MW0` do simulador, device ID 1, sem escrita ou retry.
Outros hosts/portas são recusados. `--db` não carrega a fixture sobre um arquivo
existente, não cria bancos ausentes e usa `PRAGMA query_only=ON` além de `mode=ro`.
Os sete testes novos verificam esses limites e o fechamento em caso de falha.
O sinalizador `--e3-data-access` agora informa explicitamente que não está
implementado neste CLI; para COM, usar o servidor `e3_live_mcp` em Python 32-bit.
O histórico apresentado pela fixture é demonstrativo; os valores Modbus são
leituras ao vivo, não registros históricos do domínio E3.

Saída real: [diagnóstico fixture + Modbus](evidencias/aplicacao-2026-12-07/diagnostico_fixture_e_modbus.txt).


## Evidências de Execução

- **Saída verificada do `run_diagnostico.py`:** carregou `sample_e3_hist.sql` em SQLite efêmero (`PRAGMA query_only = ON`), listou 2 alarmes (`Tanque01_NivelPV` HH prioridade 1 e `Bomba01.FalhaRetorno` H qualidade `BAD`) e consultou o histórico de `Bomba01.Ligada`.
- **Planilha exportada:** [evidencias/e3_diagnostico_alarmes.csv](evidencias/e3_diagnostico_alarmes.csv)

![Resumo de alarmes e histórico E3 read-only](evidencias/e3_diagnostico_resumo.png)
*Figura 3 — Diagnóstico read-only dos alarmes e tags históricas carregados da fixture SQL.*

![Resumo Suite PASSED e Planilha de Alarmes E3](evidencias/e3_diagnostico_tabela_passed.png)
*Figura 2 — Resumo da suíte completa (`98 passed`), validação `E3DataAccess` COM local e planilha `e3_diagnostico_alarmes.csv`.*
