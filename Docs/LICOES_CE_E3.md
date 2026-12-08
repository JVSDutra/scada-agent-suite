# Operação do Control Expert e Elipse E3

Consolidado em **08/12/2026** a partir dos ensaios de 07/12/2026, dos arquivos
do projeto e das threads de aplicação e retomada. Os resultados de simulação
continuam no [relatório de aplicação](APLICACAO_2026-12-07.md).

## Preparar uma execução reproduzível

1. Trabalhar em cópia datada, fora do Git, preservando o projeto original.
2. Conferir alvo, versão, perfil e estado atual antes de qualquer comando.
   O simulador deste projeto usa exclusivamente `127.0.0.1:502`, unit ID 1.
3. Rodar os testes offline e `sync_tags.py --check`. Eles não compilam ST nem
   executam o Viewer. Build, transferência e observação do runtime são etapas
   próprias, com evidências separadas.
4. No CE, selecionar explicitamente o alvo simulador **antes do build**.
   Usar a seleção COM tipada do adaptador `ce_simulator_session.py`. Conferir
   build sem erros, aplicação transferida, RUN/EQUAL e MAST periódica de 100 ms.
5. Validar valores por um observador Modbus independente. Não concluir sucesso
   pela aparência da tela, pela presença de objetos ou por um comando aceito.

## O que funcionou no Control Expert

- Importação textual a partir de XEF exportado pelo CE, preservando a ordem
  dos elementos; DDT com `DDTSource` e pinos do DFB com `PositionPin`.
- `gerar_importacao_ce.py` monta o DFB e a chamada na MAST de 100 ms.
  `tanque_dfb.st` é uma especificação IEC: não importar o arquivo inteiro como
  seção ou como XDB. Usar o gerador ou separar interface e corpo no editor.
- `%M`/`%MW` e endereços Modbus usam base zero. REAL ocupa duas words,
  low-word-first; manter o YAML como fonte única, sem editar os gerados à mão.
- Bomba: parada dominante, bordas de comando, timeout de retorno e reset sem
  partida. PID: rastreamento manual/auto, anti-windup e histerese tiveram
  ensaios registrados. Os roteiros e limites estão nos READMEs CE-01/CE-02.

## O que funcionou e o que bloqueou no E3

- Driver Modbus 4.0.18, E3 6.9 e REAL `hrN.f.b2` foram usados na integração
  registrada da bomba. O dashboard completo ainda não foi validado no Viewer.
- CSV transporta propriedades e associações; scripts precisam ser inseridos
  no evento correto. Colar apenas o corpo dos VBS CP1252, preservando o
  cabeçalho de evento criado pelo Studio. `Screen.AddObject` só existe no E3.
- Usar `Dashboard_SCADA`: `Dashboard01` já é um DataServer do Demo. Depois de
  renomear a tela, alinhar **Tela ou Quadro inicial** do Viewer, compilar F7,
  salvar tudo e executar a Verificação de Domínio antes de iniciar o Viewer.
- O grid BCGP recusou teclado sintético. Verificar visualmente cada edição;
  não repetir cliques às cegas. Na retomada, preferir Renomear no Organizer.
- A automação deve enxergar o desktop interativo correto, com nível de
  integridade compatível com o Studio. As threads registraram falhas por
  desktop isolado e UIPI; coordenadas e PIDs antigos não identificam o estado
  atual. Redescobrir janela, foco e dimensões antes de agir.
- Operações de GUI dependentes de foco são sequenciais. Sucesso na ferramenta
  de teclado não comprova que o Studio recebeu ou salvou a entrada.

## Guardas e verificações pendentes

`WriteEx(..., status, 1)` solicita escrita síncrona, conforme a
[documentação Elipse](https://docs.elipse.com.br/documents/pt-br/e3/latest/manual/script/e3script_iioblock_writeex.htm).
Não reenviar automaticamente após timeout: o resultado pode ser desconhecido.
No MCP Python, `retries=0` é explícito; no Driver1, conferir configuração de
retries e endereço. A trava Python não configura o driver do E3.

O sufixo `/1` seleciona o bit menos significativo, conforme a
[configuração por strings do driver](https://docs.elipse.com.br/documents/en-us/driver/modbus/latest/modbus_config_tagsio_string_parametrization.html).
Isso sustenta o mapa `hr10/1`…`/4`; falta provar os badges no Viewer com
PV=15/85/95/5 e AlarmeWord=4/2/3/12, respectivamente, respeitando as histereses.

As direções R/RW no YAML são contrato da aplicação, não controle de acesso do
protocolo Modbus. `%M2`–`%M5` representam entradas/saídas sintéticas. O mapa
físico precisa de I/O, proteção de rede e validação próprias. A bomba não
supervisiona retorno presente enquanto desligada; não usar este exemplo para
detectar contator colado. O PID pressupõe dados finitos e sensor válido, e
`dt=0.1 s` depende da MAST de 100 ms sem overrun. Não inventar uma MV segura
para hardware sem definir o processo e validar no CE.

Para fechar a M2: aplicar os scripts corrigidos numa cópia, confirmar aliases e
permissões, testar comandos e alarmes, perda/recuperação de comunicação,
registrar leituras independentes, prints e vídeo. Encerrar com bomba parada e
tanque manual/MV=0. Histórico real, reinícios e hardware continuam pendentes.

## Fontes de contexto

- [Aplicação CE/E3](t3-thread://v2/e065d1f5-be9f-4366-813c-63b4b60c2cba/thread:mcp:9e2ae615-335b-40a3-8008-4e1b118ffd92:dd6247c7-8145-4552-b9ca-d6b363764c79:0).
- [Dashboard e M1](t3-thread://v2/e065d1f5-be9f-4366-813c-63b4b60c2cba/mcp:launch:77bda2dbf808b0a5dcc8af05930e3a8e8d768663c72a77cd27af0d0172e729ed).
- [Retomada e conflito de nome](t3-thread://v2/e065d1f5-be9f-4366-813c-63b4b60c2cba/mcp:launch:9bec9f21363ba934049f471570c5569a4f3fc08c985b7188d478dcbcc5700220).
