# SCADA Agent Suite — Control Expert e Elipse E3

O SCADA Agent Suite reúne ferramentas MCP, papéis e skills para agentes de IA
trabalharem com lógica de CLP no **Schneider Control Expert** e interfaces
supervisórias no **Elipse E3**, no Windows. Um contrato de tags em YAML mantém
os arquivos de intercâmbio CLP↔SCADA sincronizados. Os exemplos incluem código,
testes e evidências de simulação, sem equipamentos físicos.

```mermaid
flowchart LR
    A[Agente + skills] --> CE[MCP Control Expert]
    A --> E3[MCP E3: diagnóstico e tags]
    Y[Contrato YAML] --> S[Sync: XSY / CSV / VBS]
    S --> CE
    S --> V[E3 Studio / Viewer]
    CE --> PLC[Simulador CE]
    V <-->|Modbus TCP local| PLC
```

## Exemplos e resultados

Registros de **07/12/2026**, com Control Expert 16.2 e Elipse E3 6.9. Abra o
**título do exemplo** para ver preparação, resultados e prints por função.

| Resultado | Exemplo | O que foi verificado |
| --- | --- | --- |
| <img src="Firmware/examples/01-bomba-partida-intertravamento/evidencias/aplicacao-2026-12-07/32_em_marcha.png" alt="Tabela da bomba no Control Expert" width="180"> | [**CE-01 — Bomba: partida, intertravamento e falha de retorno**](Firmware/examples/01-bomba-partida-intertravamento/README.md) | ST no simulador CE: 5 testes e 15 fases, incluindo falha de 3 s e reset sem religamento. |
| <img src="Firmware/examples/02-tanque-nivel-pid-alarme/evidencias/aplicacao-2026-12-07/curva_pid_ce_real.png" alt="Nível convergindo para o setpoint de 60%" width="180"> | [**CE-02 — Tanque: nível, PID e alarmes**](Firmware/examples/02-tanque-nivel-pid-alarme/README.md) | DFB no simulador CE e planta Python: convergência em 180 s, saturação, manual/auto e histerese. |
| <img src="Software/examples/01-elipse-e3-faceplate-bomba/evidencias/integracao-2026-12-07/10_marcha_antes_perda_permissivo.png" alt="E3 lendo marcha do CLP simulado com qualidade 192" width="180"> | [**E3-01 — Faceplate da bomba: comandos e estados**](Software/examples/01-elipse-e3-faceplate-bomba/README.md) | E3↔simulador via Modbus TCP: partida, parada, permissivo, falha e reset, com leituras independentes. Inclui demonstração local sem CLP. |
| <img src="Software/examples/02-elipse-e3-diagnostico-readonly/evidencias/aplicacao-2026-12-07/diagnostico_readonly.png" alt="Histórico de exemplo e leitura Modbus ao vivo" width="180"> | [**E3-02 — Diagnóstico: alarmes, histórico e leitura Modbus**](Software/examples/02-elipse-e3-diagnostico-readonly/README.md) | Histórico SQLite demonstrativo e leitura Modbus do simulador. Banco existente aberto somente para leitura. |

**E3-03 em desenvolvimento:** [Dashboard da bomba e tanque PID](Software/examples/03-elipse-e3-dashboard-supervisorio/README.md).
Os scripts e testes offline estão disponíveis; a execução completa no Viewer,
prints e vídeo do dashboard continuam pendentes.

Os testes offline usam modelos Python e não compilam ST. Os ensaios CE executam
código no simulador. A integração registrada é a da bomba; o PID tem ensaio
próprio, com planta Python. O histórico E3 é uma fixture, não uma coleta real do
Demo. Nenhum resultado homologa hardware ou produção.

## Como começar

1. Para conferir resultados, escolha um exemplo na tabela acima.
2. Para rodar os testes offline, use Python 3.12 x64 no Windows. Não é necessário
   instalar Control Expert ou E3 para esta etapa:

   ```powershell
   git clone https://github.com/JVSDutra/scada-agent-suite.git
   cd scada-agent-suite
   py -3.12 -m venv .venv64
   .\.venv64\Scripts\python.exe -m pip install -r Firmware/requirements-test.txt -r Software/mcp/requirements.txt
   .\.venv64\Scripts\python.exe -m pytest -q -p no:cacheprovider Firmware Software/mcp Software/sync Software/examples
   .\.venv64\Scripts\python.exe Software/sync/sync_tags.py --check
   ```

3. Para aplicar nos softwares, siga o README do exemplo e o
   [guia de instalação e uso](Docs/INSTALACAO_E_USO.md). Trabalhe em cópia.
   A bomba usa `--ce-sim`; o tanque tem um roteiro CE próprio. A
   [integração E3↔CE](Software/examples/01-elipse-e3-faceplate-bomba/INTEGRACAO_CE.md)
   requer o driver Modbus da Elipse, mas dispensa CLP físico.
4. Para configurar agentes e MCP, confira primeiro o instalador com
   `powershell -File .\Software\install.ps1 -WhatIf`. A instalação nos clientes
   é opcional para quem deseja apenas estudar e executar testes offline.

## Documentação e arquivos

| Guia | Onde encontrar |
| --- | --- |
| [Lições CE/E3](Docs/LICOES_CE_E3.md) | Fluxo de operação, erros conhecidos e verificações |
| [Hardware](Hardware/README.md) | Topologia e mapa Modbus `%M` / `%MW` |
| [Firmware](Firmware/README.md) | ST, DDT/DFB e ensaios no Control Expert |
| [Software](Software/README.md) | E3, MCP, agentes, skills e sync das 15 tags canônicas |
| [Documentação](Docs/README.md) | Instalação, segurança, arquitetura e próximos marcos |
| [Aplicação de 07/12/2026](Docs/APLICACAO_2026-12-07.md) | Testes, tentativas, evidências e limites da execução |
| [Manifesto SHA-256](Docs/aplicacao-2026-12-07-manifesto.json) | Integridade das evidências e vídeos locais |

STU, STA, DOM, PRJ, DLL, bancos e vídeos ficam fora do Git. Cada exemplo informa
como preparar a cópia local. O [contrato canônico de tags](Software/sync/tags_canonical.yaml)
é a fonte dos arquivos de intercâmbio gerados pelo sync.

## Limites e contribuições

Produção física fica bloqueada por padrão. Os roteiros Python de simulação
restringem as escritas a `127.0.0.1:502`. A configuração do driver E3 precisa
apontar para esse mesmo alvo. Leia os [perfis e controles OT](Docs/SEGURANCA_OT.md)
antes de operar os softwares.

A execução de 07/12/2026 registrou **106 testes**. A revisão atual, incluindo
o dashboard, está descrita em [Revisão de 08/12/2026](Docs/REVISAO_2026-12-08.md).
O [escopo e roadmap](Docs/O_QUE_FAZ_NAO_FAZ_ROADMAP.md) detalha o que permanece
pendente. Configuração de um cliente não comprova todos os fluxos de um modelo.

[Contribuições dos agentes e modelos](Docs/CONTRIBUICOES.md), incluindo revisão
técnica pelo Qwen e revisão de navegação pelo Gemini 4 Neon.
