# Aplicação dos quatro exemplos — 07/12/2026

Agente: Codex, gpt-6.1-sol, esforço medium. Execução local, sem push,
sem CLP físico, sem alteração do Demo E3 original instalado.

## Resultado verificado

| Frente | Execução e evidência |
| --- | --- |
| Base | 105 testes passaram; sync sem drift nas 15 tags |
| Bomba CE | Build 0 erros/0 avisos, transferência, RUN/EQUAL, pytest real 5/5 e roteiro de 15 fases |
| Tanque CE | DFB completo, chamadora e DDT importados; build 0 erros/0 avisos; RUN/EQUAL; controle real e planta Python por 180 s |
| Faceplate E3 6.9 | Tela local criada, dois eventos compilados, comandos/retorno/permissivo/qualidade/falha/reset exercitados no Viewer |
| Diagnóstico | Fixture SQLite e Modbus ao vivo; sete testes novos de leitura, fechamento, ausência de retry e banco existente protegido |

O ensaio do tanque terminou com PV=59,99994%, SP=60%, MV=39,99996% e
AlarmeWord=0. Foram 18 verificações no ensaio de convergência e 17 no replay
dos cenários, que acrescentou recuperação das duas saturações sem trocar de
modo entre saturar e recuperar. Os resultados se sobrepõem; não são 35 casos
independentes.

## Índice das evidências

- [Bomba: prints, valores lidos e roteiro](../Firmware/examples/01-bomba-partida-intertravamento/README.md)
- [Tanque: DFB reexportado, prints, CSVs e curvas](../Firmware/examples/02-tanque-nivel-pid-alarme/README.md)
- [E3: tela funcional, scripts e prints por função](../Software/examples/01-elipse-e3-faceplate-bomba/README.md)
- [Diagnóstico: alterações, testes e saída real](../Software/examples/02-elipse-e3-diagnostico-readonly/README.md)
- [Manifesto com SHA-256 dos artefatos](aplicacao-2026-12-07-manifesto.json)

Os PNGs do CE foram recortados para a área da janela/tabela. Não se alteraram
os valores exibidos. Capturas brutas ficaram no WORK temporário, fora do Git.
As curvas identificam a fonte: modelo Python ou PID executado no CE com
planta sintética externa.

## Vídeos locais

Em `outputs/videos/aplicacao-2026-12-07/`, ignorado pelo Git:

- `01_control_expert_pid.mp4`: 3 min, captura da janela CE com PID e cenários.
- `02_elipse_e3_faceplate.mp4`: 2 min, captura do Viewer com comandos e bloqueios.

As gravações são H.264, 10 fps, sem áudio; ambas foram decodificadas até o
fim para conferir integridade. Na parte final do replay E3 houve nova perda
de ativação da janela pelo helper; os resets estão comprovados nos PNGs
anteriores, e não são anunciados como cobertos integralmente pelo vídeo.
Não houve upload de vídeos ou binários a um serviço externo.

## Projetos e reprodução local

WORK: `C:\Users\joaov\AppData\Local\Temp\scada-aplicacao-2026-12-07`.
Backup inicial: `WORK\backup-2026-12-07_012347`.
Projeto CE: `WORK\scada_aplicacao0712.stu`.
Fonte completa reexportada: `WORK\scada_completo_exportado.xef`.
E3: `C:\Users\joaov\AppData\Local\Temp\E3DemoRun\ElipseE3Demo.dom`,
com `Bomba01_Aplicacao` em `root_view.prj`.

Os roteiros `registrar_aplicacao_ce.py` e `registrar_tanque_ce.py` exigem
`--saida` e somente conectam ao simulador local. O gerador do tanque usa
`tanque_dfb.st`, o YAML canônico e uma exportação XEF da bomba; ele não
transfere nem executa aplicações. A aprovação desta sessão não autoriza
operações futuras em CLP físico.

Para o MCP CE 0.9.1 há um adaptador local em
`Software/mcp/ce_simulator_session.py`: ele acrescenta `select_simulator_build`,
invocando `SetSelectTarget` como METHOD COM e confirmando `SelectTarget=1`
antes do build. Não altera o pacote instalado ou configurações dos clientes.
Executar com o Python onde o `control-expert-mcp` está instalado, acrescentando
`Software/mcp` ao `PYTHONPATH` somente desse processo. As políticas de acesso
online do servidor original continuam aplicáveis.

O caminho do simulador detectado nesta máquina foi
`D:\Software\Schneider Electric\PLC_Simulator\sim.exe`; o pacote MCP tinha
um caminho padrão antigo para a versão 14.0. Foi usado o executável instalado
da 16.2. O primeiro simulador precisou ser reiniciado para aceitar a nova
transferência. Nenhum ajuste global foi feito para isso.

O STU antigo da bomba pôde ser aberto, mas o STA apresentou erro
`ASRootMC.ASRMgr.1`. Uma exportação XEF em aplicação nova eliminou a disputa
de acesso de escrita com a GUI antiga. O primeiro build do DFB mostrou nove
erros de pinos; o gerador passou a definir `PositionPin`, e a reimportação em
aplicação nova compilou corretamente. Os registros das tentativas e dos
sucessos foram preservados.

Uma execução da bomba durante a abertura modal da GUI falhou em dois cenários
de temporização. Após liberar a GUI, a execução passou 5/5 em 26,57 s.
O ensaio não certifica precisão temporal do simulador sob carga Windows.

## Limites e estado final

O E3 demonstra a interface por objetos locais da tela e teclas, sem tags de
servidor associadas ao CE. A qualidade e a rejeição são sintéticas; a falha
é injetada no Viewer. O temporizador de 3 s foi testado no CE separadamente.
O histórico consultado é a fixture, não um histórico coletado do Demo.

Continuam fora desta validação: hardware físico, reinícios frios/quentes,
falha de sensor, overrun e integração completa E3↔CE com qualidade real.
Ao final foi verificado: bomba desligada com parada solicitada e tanque em
manual com MV=0. O simulador pode permanecer em RUN; a conexão de engenharia
é encerrada no fechamento da sessão.
