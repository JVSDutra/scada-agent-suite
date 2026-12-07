# Hardware e Topologia de Referência (Control Expert + Elipse E3)

Este diretório documenta a arquitetura física/lógica de referência e o mapa de endereçamento Modbus TCP entre **EcoStruxure Control Expert** (CLPs Modicon M340/M580 ou Simulador) e **Elipse E3** (`E3Server` / `E3Studio`).

> **Regra MilpaTec:** nenhum arquivo CAD pesado (`.SLDPRT`, `.STEP`, `.STL`) deve ser versionado aqui; utilize o Google Drive (`MilpaTec > Projetos`) caso haja desenhos mecânicos.

---

## 1. Topologia de Rede e Perfis de Segurança OT

```text
[Estação de Engenharia / Agentes]
  ├── control-expert-mcp (v0.9.1, Python x64, CE_MCP_ENABLE_ONLINE=0)
  │     └── COM/UDE (PSBroker) ──▶ Control Expert (Offline / Simulador)
  ├── e3_live_mcp.py (Python x86 p/ E3DataAccess ou x64 p/ SQLite/Mock)
  │     └── E3DataAccess (COM) ──▶ E3Server (Read-Only por padrão)
  └── ModbusMCP / pymodbus
        └── Modbus TCP (127.0.0.1:502 no Simulador; NUNCA direto em planta sem DMZ/HITL)
```

Perfis operacionais obrigatórios:
- **`offline`:** manipulação de arquivos `.XEF`/`.XSY`/`.vbs`/CSV apenas.
- **`simulador`:** testes contra Simulador Control Expert (`127.0.0.1:502`) ou escravo `pymodbus`/`ModbusMCP`.
- **`bancada`:** CLP/E3 de bancada isolada, com aprovação vinculada à sessão/alvo. Produção física é **bloqueada por padrão**.

---

## 2. Convenção de Mapeamento Modicon (`%M` / `%MW`) ↔ Modbus TCP

| Endereço Control Expert | Tipo / Largura | Registrador Modbus (1-based) | Offset 0-based (`pymodbus`) | Observação |
| :--- | :--- | :--- | :--- | :--- |
| `%M0` .. `%M99` | `BOOL` (1 bit) | Coil `00001` .. `00100` | `0` .. `99` | Comandos e estados booleanos |
| `%MW0` .. `%MW99` | `INT` / `WORD` (1 word) | Holding `40001` .. `40100` | `0` .. `99` | Inteiros 16 bits, códigos de estado/alarme |
| `%MW100` .. `%MW199` | `REAL` / `DINT` (2 words) | Holding `40101` .. `40200` | `100` .. `199` | Ocupa 2 words consecutivas (ex.: `%MW100` usa `100` e `101`; *word order* low-word-first no Modicon) |

### Alocação dos Exemplos do Repositório
- **Exemplo 01 — Bomba (Partida e Intertravamento):** `%M0`..`%M7` e `%MW0`..`%MW3`
- **Exemplo 02 — Tanque (Nível PID e Alarmes):** `%M20`..`%M25` e `%MW100`..`%MW115` (REALs de 2 words)
