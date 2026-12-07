# 02 — Tanque: nível, PID e alarmes

CPU de referência: **Modicon M340 BMX P34 2020**. Criar projeto correspondente
no Control Expert e configurar **MAST periódica de 100 ms**. O DFB usa `dt=0.1 s`
fixo e deve ser chamado uma vez por scan, sem habilitação condicional. Monitorar
overrun e validar compatibilidade na versão instalada antes de bancada.

`tanque_dfb.st` contém a interface IEC, internas, corpo do DFB `TANQUE_PID` e um
exemplo de seção chamadora em comentário. Criar a definição no editor DFB CE,
copiar corpo e declarações nos campos correspondentes, declarar uma instância
`CtrlTanque01` e inserir a seção chamadora separadamente. Não importar o arquivo
inteiro como seção ST ou `.XDB`.

`tanque_ddt.xdd` é um **rascunho a validar em bancada**. Confirmar schema contra
exportação da versão instalada, importar em cópia offline, compilar e reexportar
antes de homologar. A verificação XML não valida o schema CE. O DDT proposto
agrupa uma cópia de estado não localizada; o controle usa as tags canônicas
individuais e não depende da importação desse DDT.

| Tag (prefixo `Tanque01_`) | Endereço | Contrato |
| --- | --- | --- |
| ModoAuto | `%M20` | FALSE manual / TRUE automático |
| NivelPV | `%MW100` + 101 | REAL, nível 0–100% |
| NivelSP | `%MW102` + 103 | REAL, setpoint 0–100% |
| ValvulaMV | `%MW104` + 105 | REAL, comando manual / saída 0–100% |
| Kp | `%MW106` + 107 | REAL, ganho proporcional |
| Ki | `%MW108` + 109 | REAL, ganho integral relativo a Kp, 1/s |
| AlarmeWord | `%MW10` | INT, bit0 HH / bit1 H / bit2 L / bit3 LL |

REALs low-word-first. Reservas `%MW110`…`%MW115` não recebem novos símbolos.
Kd é entrada interna do DFB, padrão 0, sem alterar o contrato YAML. Variáveis de
ganho inicializadas pelo CE como zero devem ser ajustadas explicitamente para
Kp=2 e Ki=0.1 no projeto de demonstração. O sync gerará os símbolos localizados.

## Controle e transições

Controle de enchimento, ação direta sobre erro `SP - PV`. PID paralelo:
`P = Kp * erro`, `ΔI = Kp * Ki * erro * 0.1`,
`D = -Kd * (PV - PV_anterior) / 0.1`. Não há kick derivativo de setpoint;
Kd=0 mantém operação PI. Ganhos negativos são limitados a zero, SP a 0–100 e
MV a 0–100%. PV e ganhos devem ter valores finitos e qualidade válida; falha de
sensor e estado seguro exigem camada própria de validação antes deste DFB.

Anti-windup por integração condicional: congela a integral se a saída bruta está
saturada e o incremento aprofunda a saturação; permite integrar no sentido de
recuperação. Um passo pode cruzar o limite; a saída aplicada continua saturada.

Em manual, MV segue o comando limitado e a integral rastreia `MV - P - D`.
No primeiro scan automático, a integral é recalculada para manter a última MV,
mesmo com mudança simultânea de SP/PV. A integração começa no scan seguinte.
No retorno a manual, o operador fornece a MV desejada; para transição sem salto,
usar a última MV lida como comando. O exemplo não suaviza uma mudança manual
intencional. O endereço `%MW104` é compartilhado por comando manual e resultado:
o supervisório só escreve em manual e não deve reescrever um comando antigo em
auto. A chamada usa uma saída interna antes de copiar o resultado ao mapa.

Alarmes independentes, ativos em manual e automático, sem reconhecimento ou
travamento. H e HH podem estar ativos simultaneamente, assim como L e LL:

| Bit | Liga | Desliga (histerese de 2 pontos percentuais) |
| --- | --- | --- |
| 0 HH | PV ≥ 90 | PV ≤ 88 |
| 1 H | PV ≥ 80 | PV ≤ 78 |
| 2 L | PV ≤ 20 | PV ≥ 22 |
| 3 LL | PV ≤ 10 | PV ≥ 12 |

## Testes comportamentais

```powershell
python -m pytest -q -p no:cacheprovider Firmware/examples/02-tanque-nivel-pid-alarme
```

Executar da raiz. O modelo dinâmico usa `dPV/dt = 0.12*MV - 0.08*PV`, limitado a
0–100%, Euler a cada 100 ms. Em SP=60%, o equilíbrio esperado é MV=40%.
O ensaio integra 180 s virtuais e verifica convergência, limites de saída e
ausência de alarmes no equilíbrio. Outros cenários verificam saturações superior
e inferior prolongadas e recuperação sem integral acumulada, manual/auto,
derivada na medição, todas as bordas de histerese e word order REAL no slave.

O teste não aguarda 180 s reais: executa Python com datastore PyModbus em memória.
Não compila nem executa `tanque_dfb.st`. Não há modo CE real para este tanque;
`--ce-sim` seleciona somente o backend da bomba. Permanecem pendentes no CE:
importação DDT, compilação DFB/chamadora, varredura real, reinício, sensor
inválido e comparação do PID carregado com o modelo dinâmico.


## Evidências de Execução

- **Suíte `pytest` (modelo dinâmico + slave `pymodbus`):** **7/7 testes passaram** (convergência em SP=60%, saturação/anti-windup superior e inferior, transição manual/auto, derivada na medição, histerese de alarmes HH/H/L/LL e word order `REAL` low-word-first).
- **Planilha de resposta dinâmica:** [evidencias/tanque_pid_resposta.csv](evidencias/tanque_pid_resposta.csv)

![Resposta PID, Anti-Windup, Manual/Auto e Alarmes](evidencias/tanque_pid_curva.png)
*Figura 2 — Resposta dinâmica do DFB PID: convergência para 60%, degrau para 92% com saturação de válvula e disparo de alarmes H/HH, passagem para Manual (t=85 s) e retorno bumpless para Automático (t=100 s).*
- **Compilação das variáveis canônicas e lógica de alarme/limite no Control Expert V16.2 (`BMX P34 2020`, `02.70`):** [evidencias/ce_v162_build.json](evidencias/ce_v162_build.json) — `build_state: "built_ok"`, **`0 Error(s), 0 Warning(s)`** via `control-expert-mcp` (`Tanque01_ModoAuto` como `EBOOL` em `%M20` e `REAL`/`INT` em `%MW100..%MW109` / `%MW10`). *(Nota: a definição DFB completa de `tanque_dfb.st` e a importação de `tanque_ddt.xdd` permanecem para validação interativa no editor DFB/DDT.)*

![Projeto tanque_v162 no EcoStruxure Control Expert V16.2](evidencias/ce_v162_ide.png)
*Figura 3 — Projeto `tanque_v162` (variáveis canônicas e lógica de alarme/limite compiladas com 0 erros) aberto no EcoStruxure Control Expert Classic V16.2 (Trial).*

![Planilha tanque_pid_resposta.csv](evidencias/tanque_tabela_simulacao.png)
*Figura 4 — Amostras da planilha `tanque_pid_resposta.csv` evidenciando convergência, saturação anti-windup, alarmes H/HH (`AlarmeWord` 2/3), modo Manual e retorno Automático (`7/7 pytest PASSED`).*
