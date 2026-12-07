# Exemplo 01 — Faceplate Elipse E3: Bomba (`Bomba01`)

**Data:** 06/12/2026
**Agente:** OpenCode (`opencode/flint-40b-free`, esforço `medium`) — subagente de implementação do orquestrador T3 (thread `f83ca2eb-8547-4d03-b028-305c1dba2031`).

## Objetivo

Declarar a faceplate da **Bomba 01** no **Elipse E3** (comando de partida/parada, retorno de marcha, qualidade ruim e rejeição pelo CLP) e os scripts associados, seguindo o Exemplo 01 do plano `milpatec-core\outputs\plano-repo-scada.md`.

## Faceplate funcional aplicada em 07/12/2026

Os scripts deixaram de ser placeholders. Na cópia local do Demo E3 6.9,
foi criada a tela `Bomba01_Aplicacao`, no projeto `root_view.prj`, com
1200×760 pixels. Os eventos `OnStartRunning` e `KeyDown` foram compilados
e executados no Viewer. A faceplate cria objetos `DrawString` pelo método
correto `Screen.AddObject("DrawString", True, nome)`.

Esta versão é uma **demonstração local no E3**, operada por teclado. Os estados
são mantidos nos objetos da tela; não há associação com as tags canônicas nem
ponte de escrita ao CLP. A rejeição por permissivo e a qualidade OPC são
sintéticas. O tempo de 3 s foi verificado separadamente no simulador CE;
no Viewer a tecla F injeta diretamente a indicação de falha.

| Tecla | Função verificada no Viewer |
| --- | --- |
| L | Partida, com bloqueio por permissivo, qualidade ruim ou falha travada |
| P | Parada |
| N | Alterna permissivo; a volta da permissão não religa |
| M | Alterna retorno e confirma marcha |
| F | Injeta falha de retorno travada |
| R | Reset sem religamento; recusado com retorno ligado |
| Q | Alterna qualidade sintética 192/0 e bloqueia partida |

![Marcha no Viewer](evidencias/aplicacao-2026-12-07/03_retorno_marcha.png)
![Bloqueio por qualidade](evidencias/aplicacao-2026-12-07/06_qualidade_ruim_bloqueio.png)
![Reset sem religamento](evidencias/aplicacao-2026-12-07/09_reset_sem_religamento.png)

Os 11 prints, incluindo o script compilado e o reset recusado, estão em
`evidencias/aplicacao-2026-12-07/`. Para repetir em outra cópia do Demo:

1. Fazer backup da cópia e criar a tela no projeto de visualização.
2. No evento `OnStartRunning`, adicionar um Script e colar **somente o corpo**
   de `gerar_objetos_e3.vbs`; o editor protege as linhas `Sub` e `End Sub`.
3. No evento `KeyDown(KeyCode, Shift)`, colar o corpo de `XcBomba_scripts.vbs`.
4. Compilar os dois eventos com F7, salvar e usar “Atualizar Domínio e Executar
   Viewer com a Tela Atual”. Clicar na tela e usar as teclas acima.

Os arquivos VBS permanecem em CP1252. Nenhum `Screen.AddObject` foi executado
por um interpretador externo. O Demo original instalado foi preservado.

## Arquivos

| Arquivo | Papel |
| :--- | :--- |
| `XcBomba_scripts.vbs` | Evento KeyDown da demonstração: comando, retorno, qualidade sintética, rejeição local e reset. |
| `gerar_objetos_e3.vbs` | Evento OnStartRunning: cria indicadores e legendas dentro do E3. |
| `test_bomba_e3_artifacts.py` | Suíte `pytest`: valida encoding `CP1252` e ausência de chamadas inseguras. |

## Regras

- O **CSV** de tags é gerado pelo `Software/sync/sync_tags.py` a partir de `Software/sync/tags_canonical.yaml`; **não** é criado aqui duplicado (`tags_bomba.yaml`).
- Scripts `.vbs` usam encoding `CP1252` (convenção do `.gitattributes` do repositório).
- `Screen.AddObject` roda **dentro** do contexto do E3; nunca via `cscript.exe`.

## Como validar

```bash
python -m pytest Software/examples/01-elipse-e3-faceplate-bomba/test_bomba_e3_artifacts.py -v
```


## Evidências de Execução na Máquina Local (06/12/2026)

- **Suíte `pytest`:** **8/8 testes passaram** (`CP1252` round-trip, `Screen.AddObject`, ausência de chamadas inseguras e cobertura de comando/retorno/qualidade/rejeição).
- **Verificação ao vivo (`e3_live_mcp` + `E3DataAccess` COM):** [evidencias/e3_verificacao_local.json](evidencias/e3_verificacao_local.json) — confirma inspeção sem erros dos `.vbs` (`CP1252`) e `tags_e3.csv`, além de `Dispatch('E3DataAccess.E3DataAccessManager')` conectado com sucesso na estação com **Elipse E3** instalado (`ConnectionState: 1`).
- **Nota sobre captura de tela do `E3Studio.exe`:** ao tentar iniciar o `E3Studio.exe` a partir de terminal de agente não-interativo, o Windows retornou `"Não há suporte para o pedido"` (política de elevação/sessão interativa). Para visualizar e capturar prints da tela no desktop interativo:
  1. Abra `C:\Program Files\Elipse Software\Elipse E3\Bin\E3Studio.exe` manualmente e carregue uma cópia de `Demo\ElipseE3Demo.dom`.
  2. Importe `Software\sync\generated\tags_e3.csv` no Organizer e cole `gerar_objetos_e3.vbs` / `XcBomba_scripts.vbs` na tela/XControl.
  3. Execute o Domínio (`E3Run`) e pressione `PrintScreen` para registrar o `E3Viewer` em operação.

## Evidências anteriores da GUI (07/12/2026, antes da aplicação funcional)

O Studio foi aberto com `RunAsInvoker` na cópia `%TEMP%\E3DemoRun\ElipseE3Demo.dom`; o domínio e o Dashboard padrão do Demo rodaram no Viewer. As capturas e os limites observados estão em [`evidencias/README.md`](evidencias/README.md). **Não** mostram a faceplate da bomba: as tags não foram importadas e os scripts permanecem sem a lógica operacional descrita no objetivo.

![Elipse E3 Studio com Organizer aberto](evidencias/e3_studio_organizer_demo.png)
*Figura 1 — Elipse E3 Studio (versão de demonstração) com o Domínio `ElipseE3Demo.dom` e o Organizer expandido (Bibliotecas, Telas, Drivers/OPC, Objetos de Dados, Banco de Dados e Alarmes).*

![Elipse E3 Viewer rodando ao vivo](evidencias/e3_viewer_demo_rodando.png)
*Figura 2 — Elipse E3 Viewer (`Elipse E3 Demo Application`) em execução ao vivo exibindo Dashboard, limites de alarmes e abas de operação/intertravamentos.*
