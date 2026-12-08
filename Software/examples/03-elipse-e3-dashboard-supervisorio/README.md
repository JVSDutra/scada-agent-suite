# E3-03 — Dashboard supervisório: Bomba 01 + Tanque PID

Dashboard visual próprio no **Elipse E3 6.9** (tema escuro industrial,
1280×760), preparado para integração via **Modbus TCP `127.0.0.1:502`** ao simulador do
**Control Expert 16.2**, cobrindo os dois exemplos de CLP: a bomba CE-01
(partida, intertravamento e falha) e o tanque CE-02 (nível, PID e alarmes).

> Estado em 07/12/2026: artefatos e testes offline validados (M1). A aplicação
> ao vivo no E3, os prints e o vídeo são registrados na seção de resultados
> após a execução da M2.

Revisão em **08/12/2026**: nome da tela corrigido para `Dashboard_SCADA`,
liberação de comandos mantidos antes das guardas de partida/reset, modo por
DigitalLink e validação de aliases reutilizados. Scripts corrigidos ainda
precisam ser reaplicados e exercitados no E3; não substituem a cópia do Studio.

## O que a tela mostra

| Região | Conteúdo | Fonte dos dados |
| --- | --- | --- |
| Cabeçalho | Título e badge `QUAL. hr0` da bomba | `EstadoCodigo.Quality` (192 = boa; não resume a qualidade do tanque) |
| Painel Bomba | Sinótico com corpo da bomba colorido por estado, tubos de succão/descarga e seta de fluxo | `EstadoCodigo` (table link) e `Ligada` (digital link) |
| Painel Bomba | Estado textual PARADA / PARTINDO / MARCHA / FALHA | `EstadoCodigo` (table link) |
| Painel Bomba | Badges Permissivo, Retorno, Ligada, Falha com valor | coils 2–5 (digital + simple links) |
| Painel Tanque | Barra de nível com preenchimento PV, marcador de SP e escala com limiares | `NivelPV` → `VerticalPercentFill`; `NivelSP` → `Y` (analog link) |
| Painel Tanque | Displays PV, SP, MV, Kp, Ki e barra horizontal de MV | holdings REAL (simple links, formato `0.0`/`0.00`) |
| Painel Tanque | Badges HH / H / L / LL e valor de `AlarmeWord` | bits de `hr10` (digital links) |
| Rodapé | Barra de mensagens de comando e legenda OT | scripts da tela |

Todos os indicadores são **links para tags do driver**: a tela não calcula
estados do processo localmente. Os badges de alarme leem os bits que o DFB
`TANQUE_PID` calcula no CE (histerese de 2 p.p.), não thresholds locais.

## Botões clicáveis

Os botões são objetos `DrawString` com fundo opaco (`BackgroundStyle=1`) e
borda sólida, criados em execução. O evento
**`MouseDown(Button, ShiftState, MouseX, MouseY)` da tela** compara as
coordenadas do clique diretamente com `obj.X/obj.Y/Width/Height` — ambos no
mesmo espaço de coordenadas da tela (himetric), sem conversão de unidades — e
despacha por hit-test contra a geometria dos próprios objetos, sem duplicar
constantes de layout. Um evento **`KeyDown`** com o mesmo bloco de despacho
(oficialmente idêntico, verificado por teste) oferece fallback de teclado:

| Tecla | Botão equivalente |
| --- | --- |
| L / P / R | LIGAR / PARAR / RESET |
| N / M | ALTERNAR PERMISSIVO / RETORNO (sintéticos) |
| A | AUTO / MANUAL |
| S / D | SP − / SP + |
| V / B | MV − / MV + |

| Botão | Ação | Guardas |
| --- | --- | --- |
| LIGAR | Solta partida mantida primeiro; depois libera parada e solicita nova partida | permissivo e ausência de falha para partir; qualidade 192 |
| PARAR | `CmdParar=1` (prioritária no ST) | qualidade 192 |
| RESET | Pulso em duas etapas (solicita e solta) | recusado com partida ou retorno ligados |
| ALTERNAR PERMISSIVO / RETORNO | Entradas **sintéticas** de simulação | somente neste simulador |
| AUTO / MANUAL | Alterna `ModoAuto`; transição sem salto usa a última MV | qualidade 192 |
| SP − / SP + | `NivelSP` ±5%, limitado a 0–100% | qualidade 192 |
| MV − / MV + | `ValvulaMV` ±5%, limitado a 0–100% | **rejeitado em Automático** (`ModoAuto<>0`) |

Toda escrita é `WriteEx` síncrona, sem retry, e restrita à allowlist:
`CmdLigar`, `CmdParar`, `CmdReset`, `PermissivoNivel`, `RetornoMarcha`,
`ModoAuto`, `NivelSP`, `ValvulaMV`. Nenhuma escrita na abertura da tela.

## Contrato Modbus (unit ID 1, base 0)

Aliases temporários criados em `Driver1` pelo `OnStartRunning`, scan 200 ms:

| Alias | Item | Tag canônica |
| --- | --- | --- |
| CmdLigar … CmdReset | `scl0` … `scl6` | `Bomba01_*` (coils 0–6) |
| EstadoCodigo | `hr0` | `Bomba01_EstadoCodigo` |
| ModoAuto | `scl20` | `Tanque01_ModoAuto` |
| AlarmeWord | `hr10` | `Tanque01_AlarmeWord` |
| NivelPV / NivelSP / ValvulaMV / Kp / Ki | `hr100.f.b2` / `hr102.f.b2` / `hr104.f.b2` / `hr106.f.b2` / `hr108.f.b2` | REAL 32 bits **low-word-first** |
| AlarmeHH / AlarmeH / AlarmeL / AlarmeLL | `hr10/1` … `hr10/4` | bits 0–3 de `AlarmeWord` (somente leitura) |

`.f` = float 32 bits do driver Elipse; `.b2` = swap words (o CE publica o word
menos significativo primeiro). `/1`…`/4` extraem bits do holding 10 (bit 1 =
menos significativo). Os quatro aliases de bit são **apresentação**: o
[YAML canônico](../../sync/tags_canonical.yaml) com 15 tags continua a referência
e não é alterado por este exemplo. `AllowWrite` segue a direção do contrato
(RW) com uma restrição adicional: Kp/Ki ficam somente para leitura neste
dashboard. Ajustá-los exige engenharia e validação de valores finitos no CE.
Aliases já existentes precisam ter dispositivo, item e permissões esperados;
uma divergência interrompe a abertura antes de criar links. Corrigir a cópia
de engenharia ou usar um driver novo; o script não reconfigura aliases antigos.

## Segurança OT

- Escritas estritamente em `127.0.0.1:502`; `ReadRetries=0`, `WriteRetries=0`.
- Bloqueio por qualidade real 192 **global e por tag**: cada ação exige
  qualidade 192 nas tags que lê como guarda e na tag que escreve.
- `ValvulaMV` (`%MW104`) só é escrita em **Manual**; em Auto o DFB é o único
  escritor e a tela apenas lê.
- Reset sem religamento automático; falha travada bloqueia partida.
- Scripts `.vbs` em **CP1252**; `Screen.AddObject` roda dentro do E3, nunca via
  interpretador externo. Demo original instalado não é tocado.

## Reprodução

1. Prepare bomba e tanque no simulador CE conforme
   [CE-01](../../../Firmware/examples/01-bomba-partida-intertravamento/README.md) e
   [CE-02](../../../Firmware/examples/02-tanque-nivel-pid-alarme/README.md)
   (mesmo projeto, MAST 100 ms, RUN em `127.0.0.1:502`).
2. Siga a preparação do driver em
   [INTEGRACAO_CE.md](../01-elipse-e3-faceplate-bomba/INTEGRACAO_CE.md): cópia
   descartável do Demo, `Driver1` com `Modbus.dll`, TCP `127.0.0.1:502`, base 0,
   sem retry de conexão.
3. Na cópia, crie a tela **`Dashboard_SCADA`** no `root_view.prj` com **1280×760**.
4. No evento `OnStartRunning`, adicione um Script e cole **somente o corpo** de
   [dashboard_onstart.vbs](dashboard_onstart.vbs). No evento
   `MouseDown(Button, ShiftState, MouseX, MouseY)`, cole o corpo de
   [dashboard_mousedown.vbs](dashboard_mousedown.vbs). No evento
   `KeyDown(KeyCode, Shift)`, cole o corpo de
   [dashboard_keydown.vbs](dashboard_keydown.vbs).
5. Compile com F7 e salve tudo. Configure **Tela ou Quadro inicial** do Viewer
   para `Dashboard_SCADA`. Execute **Verificação de Domínio** e resolva os
   conflitos antes de atualizar o domínio e executar o Viewer.
6. Clique nos botões e confira os valores por um cliente Modbus independente
   antes de registrar o ensaio como aprovado.

O Demo já contém um DataServer chamado `Dashboard01`. Usar esse nome para a
tela causou conflito na Verificação de Domínio e impediu a navegação do Viewer
em 07/12/2026. O nome foi corrigido nos artefatos; ainda precisa ser aplicado à
cópia salva no Studio e validado no Viewer. Consulte as
[lições de operação](../../../Docs/LICOES_CE_E3.md).

As tags e objetos reaparecem ao abrir a tela após reiniciar o domínio; isso não
substitui configuração permanente de engenharia. Evite duas instâncias da tela.

## Testes offline

```powershell
.\.venv64\Scripts\python.exe -m pytest -q -p no:cacheprovider Software/examples/03-elipse-e3-dashboard-supervisorio
```

A suíte valida CP1252 estrita, ausência de chamadas inseguras, itens Modbus
contra o YAML canônico (incluindo `.f.b2` e os bits de alarme), `AllowWrite` por
direção, allowlist de escrita, guardas de qualidade global e por tag,
manual/reset, ausência de escrita na abertura, estilos E3 (`FillStyle=11`,
`BorderStyle` 0/5, `BackgroundStyle`, `TableLink.Item(n)`) e a identidade do
bloco de despacho entre MouseDown e KeyDown. Não executa o Viewer nem o driver.

## Limites

- A restrição a `127.0.0.1:502` é **pré-condição de configuração do Driver1**,
  não uma barreira de rede imposta pelos scripts: os VBS não impedem
  reconfiguração do driver para outro alvo. Não use esta tela em CLP físico.
- Botões são regiões clicáveis despachadas pelo `MouseDown` da tela, com
  fallback de teclado; não há realce nativo de pressionado.
- A perda e recuperação de comunicação ainda não foram exercitadas; não há
  watchdog independente do canal Modbus.
- Histórico e alarmes persistidos do E3 continuam demonstrativos; os badges
  refletem o `AlarmeWord` do CLP simulado.
- Não usar em CLP físico. Nenhum resultado homologa hardware ou produção.

[Voltar aos exemplos](../../../README.md) · [Contribuições](../../../Docs/CONTRIBUICOES.md)
