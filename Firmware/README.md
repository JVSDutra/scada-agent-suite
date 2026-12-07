# Firmware Control Expert

Exemplos textuais para EcoStruxure Control Expert (CE), Modicon M340/M580 e
simulação. Referência em 06/12/2026. Endereços e nomes vêm de
[`tags_canonical.yaml`](../Software/sync/tags_canonical.yaml); topologia e offsets
estão em [`Hardware/README.md`](../Hardware/README.md).

## Padrões ST, DDT e DFB

- **ST:** lógica IEC 61131-3. `bomba_control.st` contém o corpo da seção ST e uma
  tabela de declarações em comentário. Criar essas variáveis no editor CE antes
  de inserir o corpo. Não é um `.XEF` nem um arquivo de importação de projeto.
- **DDT:** estrutura de dados, sem lógica. `tanque_ddt.xdd` é um rascunho de
  intercâmbio **a validar em bancada**; a validade XML não garante aceitação no
  CE. Exportar um DDT da versão instalada para confirmar o schema, importar em
  cópia offline e compilar. O DDT é não localizado; não sobrepor sua estrutura
  aos REALs canônicos, pois alinhamento e padding dependem do CE/CPU.
- **DFB:** bloco com interface e estado próprio por instância. `tanque_dfb.st`
  especifica interface, internas, corpo e exemplo de chamada. Criar o DFB no
  editor CE e inserir cada parte na área correspondente. O invólucro IEC
  `FUNCTION_BLOCK` é uma especificação textual, não uma importação `.XDB` pronta.
- Internas sem endereço absoluto; I/O de integração com os nomes canônicos.
  Uma única seção escreve cada saída. Invocar temporizadores e DFBs uma vez por
  scan, sem condicionar a chamada. Não usar estado retentivo para religamento.
- `%M0` corresponde à coil offset 0; `%MW0` ao holding offset 0. Cada REAL ocupa
  duas words, low-word-first. O tanque usa `%MW100/102/104/106/108`, além do
  bitmask INT em `%MW10`. Não tratar REAL como um único registrador.
- `symbols.xsy` será gerado pelo sync a partir do YAML; não existe uma cópia
  manual nestes exemplos. Revisar o diff gerado antes da importação no CE.

## Operação ao vivo com control-expert-mcp v0.9.1

O servidor utiliza Python x64 e COM/UDE via PSBroker. Confirmar versão instalada,
disponibilidade do Control Expert e catálogo real de ferramentas da sessão;
este diretório não instala o servidor nem presume nomes de chamadas MCP.

1. Começar em perfil `offline`, `CE_MCP_ENABLE_ONLINE=0`. Inspecionar o projeto,
   CPU, versão CE, tarefa e tabela de variáveis usando as ferramentas de leitura.
2. Antes de editar projeto CE existente, obter backup datado
   `AAAA-MM-DD_HHMMSS` fora do Git. Trabalhar em cópia; sobrescrever o original
   exige confirmação. Serializar todas as chamadas COM/UDE na mesma thread.
3. Criar/importar declarações e lógica offline; gerar os símbolos pelo sync,
   compilar no CE e registrar diagnósticos. Corrigir erros antes do download.
4. Com aprovação explícita para o alvo/projeto/sessão, preparar o Simulador CE
   em `127.0.0.1:502`, transferir a cópia e colocar em RUN. Os testes Python não
   fazem download, RUN/STOP, force ou alterações online. Não habilitar acesso a
   CLP físico para executar estes exemplos.
5. Confirmar perfil `simulador`, tarefa MAST de 100 ms e exclusividade dos
   escritores. Executar `--ce-sim` apenas na cópia descartável da bomba; ele
   escreve comandos e entradas de processo simuladas na allowlist. Nunca
   interpretar essas escritas como permissão para escrever em sensores reais.
6. Timeout/erro de comunicação encerra a operação sem retry automático.
   Inspecionar estado antes de nova execução; a limpeza é melhor esforço e
   não garante parada quando a comunicação falha. Bancada física exige nova
   aprovação vinculada ao alvo. Produção permanece bloqueada.

## Testes: dois níveis distintos

Instalar dependências em ambiente Python já autorizado:

```powershell
python -m pip install -r Firmware/requirements-test.txt
python -m pytest -q -p no:cacheprovider Firmware
python -m pytest -q -p no:cacheprovider Firmware/examples/01-bomba-partida-intertravamento --ce-sim
```

Executar da raiz do repositório. `conftest.py` registra `--ce-sim` e inicializa
a bomba por teste; o alvo e porta são fixos, sem opção para planta.

| Nível | O que executa | O que comprova |
| --- | --- | --- |
| CI comportamental (padrão) | Modelos Python + datastore de slave PyModbus 3.16.3 em memória, sem bind TCP | Regras, cenários, dinâmica, offsets e codificação previstos pelos modelos |
| Simulador CE real (`--ce-sim`, bomba) | Cliente PyModbus TCP → `127.0.0.1:502` → ST já compilado/carregado | Comportamento observado da bomba no runtime CE e seu mapeamento |

O slave em memória não interpreta ST e não substitui compilação, importação XDD,
teste de reinício ou validação de scan no CE. O tanque permanece comportamental
mesmo numa execução global com `--ce-sim`; para evitar ambiguidade, usar o caminho
do exemplo 01 nesse modo. Um slave TCP genérico não executa a lógica sozinho.
O modo CE falha se o servidor estiver indisponível; nunca cai silenciosamente no
modelo. Nenhuma conexão CE é feita no modo padrão.

Os modelos ficam em `sim_support.py`; manter alterações das regras acompanhadas
de revisão do ST e de novos cenários. Os testes não homologam proteção elétrica,
sensor inválido, comunicação OT, desempenho de CPU ou requisitos de segurança.

Referência da API do datastore utilizado:
[PyModbus — SimData/SimDevice](https://pymodbus.readthedocs.io/en/stable/source/simulator/datamodel.html).

## Exemplos

- [01 — Bomba: partida e intertravamento](examples/01-bomba-partida-intertravamento/README.md)
- [02 — Tanque: PID e alarmes](examples/02-tanque-nivel-pid-alarme/README.md)
