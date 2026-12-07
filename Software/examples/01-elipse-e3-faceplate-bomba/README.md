# E3-01 — Faceplate da bomba: comandos e estados

Duas formas de experimentar a interface no E3 6.9, sem CLP físico:

| Versão | Como usar | Resultado |
| --- | --- | --- |
| **Integrada ao simulador CE** | [Preparação e comandos](INTEGRACAO_CE.md) | E3 envia comandos Modbus e mostra estados calculados pelo ST; qualidade real 192, falha temporizada e reset verificados |
| **Local por teclado** | Passos abaixo | Demonstra a interface com dados mantidos na tela e qualidade sintética; dispensa driver |

## Resultado integrado em 07/12/2026

![Marcha lida do simulador no E3](evidencias/integracao-2026-12-07/10_marcha_antes_perda_permissivo.png)
*Ligada=1 e estado=2 são calculados no CLP simulado; o E3 apenas lê e apresenta.*

A [tabela por função](INTEGRACAO_CE.md) reúne os prints, o registro Modbus
independente e o procedimento de reprodução. A perda de comunicação e sua
recuperação ainda não foram ensaiadas nesta versão integrada.

## Demonstração local, sem CLP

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



## Arquivos da versão integrada

| Arquivo | Papel |
| --- | --- |
| [integracao_onstart.vbs](integracao_onstart.vbs) | Cria as IOTags temporárias e associa os indicadores a Driver1 |
| [integracao_keydown.vbs](integracao_keydown.vbs) | Envia comandos síncronos sem retry; não calcula saídas do CLP |
| [INTEGRACAO_CE.md](INTEGRACAO_CE.md) | Driver, mapa, teclas, pré-condições e limites |

## Validar os artefatos offline

```powershell
.\.venv64\Scripts\python.exe -m pytest -q Software/examples/01-elipse-e3-faceplate-bomba
```

Esses testes inspecionam artefatos; não executam o Viewer ou o driver. Os prints
anteriores do Dashboard padrão estão em [registros históricos](evidencias/README.md)
e não comprovam a faceplate. A integração usa a cópia do Demo e mantém o
original instalado intacto.

[Voltar aos quatro exemplos](../../../README.md) · [Contribuições](../../../Docs/CONTRIBUICOES.md)
