# E3-01 — Integração da bomba com o simulador Control Expert

[Voltar ao exemplo](README.md) · [Quatro exemplos](../../../README.md)

## Resultado de 07/12/2026

O E3 Viewer enviou comandos Modbus e exibiu estados calculados pelo programa ST
no simulador CE 16.2. Foi usado o **Modbus.dll 4.0.18**, IOKit 3.0.25, com
assinatura Authenticode válida da Elipse. O driver foi extraído do ZIP obtido
pelo operador no site oficial e selecionado no Studio; não exige instalador.

| Função | Evidência |
| --- | --- |
| Leitura inicial e qualidade real 192 | [Repouso](evidencias/integracao-2026-12-07/02_repouso_leitura_real.png) |
| Partida bloqueada sem permissivo | [Rejeição](evidencias/integracao-2026-12-07/03_rejeicao_permissivo.png) |
| Partida pelo E3, saída ligada e estado 2 vindos do CE | [Marcha](evidencias/integracao-2026-12-07/10_marcha_antes_perda_permissivo.png) |
| Parada comandada pelo E3 | [Parada](evidencias/integracao-2026-12-07/05_parada_pelo_e3.png) |
| Ausência de retorno temporizada pelo ST: falha 1 e estado 3 | [Falha](evidencias/integracao-2026-12-07/06_falha_temporizada_ce.png) |
| Nova partida rejeitada com falha travada | [Bloqueio](evidencias/integracao-2026-12-07/07_partida_rejeitada_falha.png) |
| Retorno tardio não limpa falha; reset recusado com retorno | [Reset recusado](evidencias/integracao-2026-12-07/08_reset_recusado_retorno.png) |
| Reset seguro limpa falha sem religar | [Reset](evidencias/integracao-2026-12-07/09_reset_sem_religamento.png) |
| Perda de permissivo desliga saída | [Desligamento](evidencias/integracao-2026-12-07/11_perda_permissivo_desliga.png) |
| Estado final: parada solicitada, saída/falha/reset desligados | [Estado final](evidencias/integracao-2026-12-07/12_estado_final_parado.png) |

![E3 lendo marcha do simulador](evidencias/integracao-2026-12-07/10_marcha_antes_perda_permissivo.png)
*Ligada=1, EstadoCodigo=2 e qualidade=192 são leituras do driver; a tela não
calcula esses estados localmente.*

Um segundo cliente Modbus, sem escrita, registrou **41 mudanças** em
[leituras_modbus.json](evidencias/integracao-2026-12-07/leituras_modbus.json),
incluindo os estados 0/1/2/3. Os comandos do ensaio vieram do Viewer, enquanto
esse cliente apenas observou coils 0–6 e holding 0. Scan do E3 de 200 ms e
MAST de 100 ms: aguarde a atualização das leituras entre comandos dependentes.

## Preparação

1. Prepare a bomba conforme [CE-01](../../../Firmware/examples/01-bomba-partida-intertravamento/README.md).
   O simulador deve estar em RUN, em **127.0.0.1:502**, unit ID 1.
2. Faça backup e abra uma cópia descartável do domínio no E3 Studio, sem
   elevação quando o controle de desktop usar o usuário comum.
3. Obtenha o **Driver Modicon Modbus Master (ASC/RTU/TCP)** nos
   [downloads oficiais](https://www.elipse.com.br/downloads/). Extraia o ZIP
   para uma pasta local estável. Não coloque a DLL no Git.
4. Em Objetos de Servidor → Drivers e OPC, insira um driver na cópia do projeto
   de servidor, nomeado **Driver1**, e selecione `Modbus.dll`.
5. Configure Modbus Mode=`ModbusTCP`, Use Gateway Modbus/TCP ligado,
   Data is addressed from **0**. Em Setup, escolha Ethernet e desmarque
   Retry failed connection every. Em Ethernet, TCP/IP, Main IP=`127.0.0.1`,
   Port=`502`, sem IP de backup. [Print da configuração](evidencias/integracao-2026-12-07/01_configuracao_modbus.png).
6. Crie a tela **Bomba01_Integrada**, com 1200×800 pixels. Nos eventos
   `OnStartRunning` e `KeyDown(KeyCode, Shift)`, adicione um script e cole
   **somente o corpo** de [integracao_onstart.vbs](integracao_onstart.vbs) e
   [integracao_keydown.vbs](integracao_keydown.vbs), respectivamente.
7. Compile com F7 e salve tudo. Inicie o domínio; na aba Design da tela, use
   **Atualizar Domínio e Executar Viewer com a Tela Atual**.

O evento inicial cria IOTags temporárias no Driver1 e associa os indicadores
por `Links.CreateLink`. Não envia comandos na abertura. As tags reaparecem
quando a tela é aberta após reiniciar o domínio; isso não substitui uma
configuração permanente de engenharia. Evite abrir duas instâncias da tela.

## Comandos e mapa

| Tecla | Ação |
| --- | --- |
| L | Com permissivo e sem falha, primeiro libera parada; pressione novamente após a leitura atualizar para enviar partida |
| K | Solta CmdLigar; necessária nova borda para outra partida |
| P | Solicita parada |
| R / T | Solicita / solta reset; R exige partida e retorno soltos |
| N / M | Alterna permissivo / retorno **sintéticos**, apenas neste simulador |

Aliases `Driver1.*`: CmdLigar=`scl0`, CmdParar=`scl1`, PermissivoNivel=`scl2`,
RetornoMarcha=`scl3`, Ligada=`scl4`, FalhaRetorno=`scl5`, CmdReset=`scl6`,
EstadoCodigo=`hr0`. Todos usam Dispositivo=`1:`. Escritas síncronas somente
nos cinco comandos/entradas de simulação; Ligada, FalhaRetorno e EstadoCodigo
são indicadores. O [YAML canônico](../../sync/tags_canonical.yaml) continua
sendo a referência dos endereços; os aliases desta tela não o substituem.

## Limites

A configuração local do Driver1 é uma pré-condição: os VBS não impõem uma
barreira de rede contra reconfiguração do driver para outro alvo. Não use esta
tela em CLP físico. O bloqueio por qualidade lê a qualidade real; **a perda de
comunicação e a recuperação ainda não foram exercitadas neste ensaio**.
Não há watchdog de comunicação ou parada independente do canal Modbus.

O tanque PID foi testado separadamente, com planta Python; esta tela integra
somente a bomba. Histórico e alarmes persistidos do E3 continuam demonstrativos.

Vídeo local: `outputs/videos/aplicacao-2026-12-07/03_integracao_e3_ce.mp4`,
na raiz do clone, fora do Git. Não confundir com o vídeo anterior da tela local.

## Referências da API

- [Elipse: criação de IOTags em execução](https://docs.elipse.com.br/documents/en-us/e3/latest/manual/script/e3script_faq.htm)
- [Configuração por strings: scl e hr](https://docs.elipse.com.br/documents/pt-br/driver/modbus/latest/modbus_quick_config_guide_config_iotag.html)
- [Links.CreateLink](https://docs.elipse.com.br/documents/en-us/e3/latest/manual/script/e3script_ilinks_createlink.htm)
- [WriteEx síncrono](https://docs.elipse.com.br/documents/en-us/e3/v6.8.164/manual/script/e3script_iiotag_writeex.htm)
