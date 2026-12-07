# CE-02 — Tanque: nível, PID e alarmes

CPU de referência: **Modicon M340 BMX P34 2020**. Criar projeto correspondente
no Control Expert e configurar **MAST periódica de 100 ms**. O DFB usa `dt=0.1 s`
fixo e deve ser chamado uma vez por scan, sem habilitação condicional. Monitorar
overrun e validar compatibilidade na versão instalada antes de bancada.

`tanque_dfb.st` contém a interface IEC, internas, corpo do DFB `TANQUE_PID` e um
exemplo de seção chamadora em comentário. Criar a definição no editor DFB CE,
copiar corpo e declarações nos campos correspondentes, declarar uma instância
`CtrlTanque01` e inserir a seção chamadora separadamente. Não importar o arquivo
inteiro como seção ST ou `.XDB`.

`tanque_ddt.xdd` foi importado, compilado e reexportado pelo CE 16.2 em
07/12/2026; o invólucro incorreto `dataBlock` do rascunho foi corrigido.
A homologação em bancada física continua pendente. O DDT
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
.\.venv64\Scripts\python.exe -m pytest -q -p no:cacheprovider Firmware/examples/02-tanque-nivel-pid-alarme
```

Executar da raiz. O modelo dinâmico usa `dPV/dt = 0.12*MV - 0.08*PV`, limitado a
0–100%, Euler a cada 100 ms. Em SP=60%, o equilíbrio esperado é MV=40%.
O ensaio integra 180 s virtuais e verifica convergência, limites de saída e
ausência de alarmes no equilíbrio. Outros cenários verificam saturações superior
e inferior prolongadas e recuperação sem integral acumulada, manual/auto,
derivada na medição, todas as bordas de histerese e word order REAL no slave.

O pytest acima executa Python com datastore PyModbus em memória, sem aguardar
180 s reais nem executar ST. `--ce-sim` seleciona somente o backend da bomba.
O ensaio CE do tanque é separado: `registrar_tanque_ce.py`, descrito abaixo.
Reinício, sensor inválido, overrun e equipamento físico continuam pendentes.

## Execução completa no CE em 07/12/2026

O DFB `TANQUE_PID`, suas entradas/saídas/internas e a seção `TanqueControl`
foram importados, compilados com **0 erros e 0 avisos**, transferidos e
executados no simulador CE 16.2. A MAST é periódica de **100 ms**.
O arquivo [DFB reexportado](evidencias/aplicacao-2026-12-07/tanque_pid_reexportado.xdb)
é textual. Os binários STU/STA ficaram fora do Git.

O ensaio real passou nas 18 verificações iniciais, incluindo as 11 bordas de
alarme, manual/auto sem salto em erro zero, limites de MV e convergência.
O replay para captura passou em 17 verificações, acrescentando recuperação
da saturação superior para MV=35% e inferior para MV=50%, sem trocar de modo
entre a saturação e a recuperação. Os resultados estão em
[ensaio de 180 s](evidencias/aplicacao-2026-12-07/tanque_ce_verificacoes.json) e
[cenários adicionais](evidencias/aplicacao-2026-12-07/tanque_ce_cenarios_verificacoes.json).

Durante 180 segundos reais, o **PID executou no CE** e a **planta de nível
executou em Python local**. Resultado: PV=59,99994%, SP=60%, MV=39,99996% e
AlarmeWord=0. Não houve tanque físico nesse ensaio.

![Resposta real do PID no CE](evidencias/aplicacao-2026-12-07/curva_pid_ce_real.png)
*PID no CE, planta em Python: PV converge para 60% e MV para 40%.*

![Alarme H e HH no CE](evidencias/aplicacao-2026-12-07/65_alarme_pv_90.png)

Para reproduzir, usar uma exportação XEF do exemplo da bomba como base:

```powershell
.\.venv64\Scripts\python.exe Firmware/examples/02-tanque-nivel-pid-alarme/gerar_importacao_ce.py --base-xef BASE.xef --saida PASTA_TEMP
```

O gerador usa o ST e as tags canônicas, acrescenta os pinos de interface
`PositionPin`, o DDT, as variáveis e a seção chamadora no XEF de uma cópia.
Abrir o XEF gerado, selecionar o simulador **antes do build**, compilar,
salvar uma cópia STU, conectar somente a `127.0.0.1:502`, transferir com o
simulador parado e colocar em RUN. Depois, sem outro escritor concorrente:

```powershell
.\.venv64\Scripts\python.exe Firmware/examples/02-tanque-nivel-pid-alarme/registrar_tanque_ce.py --saida NOVA_PASTA_DE_EVIDENCIAS
```

O ensaio termina em manual com MV=0. As escritas de PV são entradas sintéticas
de simulação; não usar o roteiro em CLP físico. Para prints, abrir a tabela
animada antes do ensaio e fornecer `--captura-ps1 CAMINHO_DO_SCRIPT`.


*PV=90% ativa H e HH; valores lidos do DFB executado no CE.*

As evidências de 18 e 17 verificações pertencem aos dois ensaios registrados.
O roteiro atual reúne os cenários e produz 20 verificações; ainda não foi
reexecutado inteiro nessa forma consolidada. Os casos adicionais foram
exercitados no replay, sem contá-los duas vezes como casos independentes.

[Voltar aos quatro exemplos](../../../README.md) · [Todos os prints e amostras](evidencias/aplicacao-2026-12-07/)
