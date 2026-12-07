# 01 — Bomba: partida, intertravamento e falha de retorno

`bomba_control.st` é um corpo de seção ST para inserir no CE. Criar a tabela de
variáveis indicada no cabeçalho; as tags localizadas virão do sync. Usar MAST
periódica de **100 ms**, instância TON exclusiva e estado de comando inicialmente
desligado. Não há `symbols.xsy` manual.

| Tag (prefixo `Bomba01_`) | Endereço | Uso |
| --- | --- | --- |
| CmdLigar | `%M0` | Partida por borda de subida |
| CmdParar | `%M1` | Parada com prioridade |
| PermissivoNivel | `%M2` | Permissão de sucção |
| RetornoMarcha | `%M3` | Confirmação de marcha |
| Ligada | `%M4` | Saída de acionamento |
| FalhaRetorno | `%M5` | Falha travada |
| CmdReset | `%M6` | Reset por borda de subida |
| EstadoCodigo | `%MW0` | 0 parada; 1 partindo; 2 marcha; 3 falha |

O permissivo falso desliga a bomba em qualquer scan. A parada domina partida
simultânea. Depois de parada, perda de permissivo ou falha, um start mantido não
religa: soltar e gerar uma nova borda. Os anteriores de start/reset começam TRUE,
evitando tratar comandos já altos na inicialização como novos comandos.

Ausência de retorno por **3 s contínuos**, tanto na partida quanto após perda em
marcha, trava a falha e desliga. Um retorno tardio não elimina a falha. Retorno
presente interrompe a temporização. Retorno colado com saída desligada não é
diagnosticado por este exemplo; implementar supervisão própria antes de uso real.

Reset exige nova borda com start solto e retorno desligado. Ele limpa a falha,
mantém a saída desligada e não inicia o motor; é preciso soltar reset e dar nova
partida. A seção trata `%S0`/`%S1` para zerar acionamento e bloquear borda após
reinício; validar partida fria/quente na CPU escolhida. Falha não é reconhecida
implicitamente no caminho de reinício. Não reter acionamento ou anteriores de
borda para obter retomada automática.

## Executar os testes

Da raiz do repositório, com `Firmware/requirements-test.txt` instalado:

```powershell
python -m pytest -q -p no:cacheprovider Firmware/examples/01-bomba-partida-intertravamento
python -m pytest -q -p no:cacheprovider Firmware/examples/01-bomba-partida-intertravamento --ce-sim
```

O padrão executa um oráculo Python contra slave PyModbus em memória, sem porta
TCP. O segundo comando requer a seção ST previamente compilada, transferida e
em RUN no **Simulador CE real em `127.0.0.1:502`**, device ID 1. Preparação e
RUN/download exigem a aprovação descrita no README principal; o teste não faz
essas operações nem força I/O. Usar projeto isolado sem E3 ou outro escritor.

No simulador, `%M2` e `%M3` precisam ser variáveis de entrada sintéticas, sem uma
seção de I/O sobrescrevendo-as. O cliente escreve somente coils 0, 1, 2, 3 e 6;
lê 4, 5 e `%MW0`, sem escrever resultados esperados no CE. Essas entradas são
somente leitura no contrato HMI real. Cada cenário normaliza comandos, reseta
falha e, ao terminar, solicita parada. Erros/timeout não têm retry; se a limpeza
falhar, verificar a parada manualmente. Há esperas maiores que o scan e a janela
de 3 s, mas não se mede precisão de temporização do CE com este teste.

Cobertura: parada simultânea, permissivo ausente/perdido, falta inicial e perda
de retorno, retorno antes do timeout, falha travada, reset recusado com comandos
inseguros e nova partida explícita. Reinícios e o ST compilado precisam ser
verificados no CE; os testes em memória não os comprovam.


## Evidências de Execução

- **Suíte `pytest` (modo comportamental `pymodbus`):** **5/5 testes passaram** (`test_parada_prioritaria`, `test_permissivo_e_nova_borda`, `test_falha_travada_reset_sem_religamento`, `test_perda_retorno_em_marcha`, `test_retorno_antes_timeout`).
- **Planilha de simulação:** [evidencias/bomba_ciclo_operacao.csv](evidencias/bomba_ciclo_operacao.csv)

![Curva de estados da Bomba 01](evidencias/bomba_curva_estados.png)
*Figura 1 — Ciclo completo validado: partida normal, parada prioritária (`%M1`), falha travada após 3 s sem retorno (`%M5`) e reset explícito (`%M6`) sem religamento automático.*
- **Compilação real no EcoStruxure Control Expert V16.2 (`BMX P34 2020`, `02.70`):** [evidencias/ce_v162_build.json](evidencias/ce_v162_build.json) — `build_state: "built_ok"`, **`0 Error(s), 0 Warning(s)`** via `control-expert-mcp` (`PSBroker` COM, `%M0`..`%M6` declarados como `EBOOL`).

![Projeto bomba_v162_ok no EcoStruxure Control Expert V16.2](evidencias/ce_v162_ide.png)
*Figura 2 — Projeto `bomba_v162_ok` (Modicon M340, compilado com 0 erros e 0 avisos) aberto no EcoStruxure Control Expert Classic V16.2 (Trial).*
- **Execução ao vivo no Simulador PLC real do Control Expert V16.2 (`127.0.0.1:502`):** [evidencias/ce_v162_sim_run.json](evidencias/ce_v162_sim_run.json) — `pytest --ce-sim` passou **5/5 em 20.05s**, deixando `Bomba01_Ligada (%M4) = true` e `Bomba01_EstadoCodigo (%MW0) = 2` (Em Marcha) ao vivo.

![Execucao real pytest --ce-sim no Simulador Control Expert V16.2](evidencias/pytest_ce_sim_terminal.png)
*Figura 3 — Saída real do `pytest -v --ce-sim` (`5 passed in 20.05s`) e estado ao vivo lido do Simulador Control Expert V16.2 (`127.0.0.1:502`).*

![Planilha bomba_ciclo_operacao.csv](evidencias/bomba_tabela_simulacao.png)
*Figura 4 — Planilha visualizada com todas as fases testadas (Repouso, Partida, Em Marcha, Parada Prioritária, Timeout de Falha 3s e Reset sem religamento).*

![Seção ST BombaControl e Build 0 Erros no Control Expert V16.2](evidencias/ce_v162_st_build.png)
*Figura 5 — Control Expert Classic V16.2 exibindo Project Browser, código ST `BombaControl : [MAST]` e `Process succeeded : 0 Error(s) , 0 Warning(s)` antes de entrar em RUN.*

![Data Editor e Simulador em RUN no Control Expert V16.2](evidencias/ce_v162_data_editor_run.png)
*Figura 6 — Control Expert Classic V16.2 em estado `RUN` conectado ao Simulador (`TCPIP:127.0.0.1 | EQUAL | RUN | BUILT`) com o `Data Editor` aberto mostrando as variáveis `EBOOL`/`INT` (`%M0`..`%M6`, `%MW0`).*
