# Arquitetura Multiagente (`draft-scada-agent-suite`)

Este repositório organiza a operação entre **3 papéis especializados** (definidos em `Software/agents/`) que colaboram sem conflito de escrita:

```text
   [tags_canonical.yaml] ──(sync_tags.py)──▶ .XSY (Control Expert) + .CSV/.VBS (Elipse E3)
            │                                            │
            ▼                                            ▼
   1. clp-engineer                              2. scada-e3-engineer
   - Gera/edita ST, DDT, DFB                    - Gera/revisa .vbs (CP1252), CSV, AddObject
   - Opera Control Expert (MCP)                 - Opera E3Server/E3Studio (e3-live MCP)
   - Testa no Simulador PLC                     - Diagnostica alarmes e histórico SQL
            │                                            │
            └──────────────▶ 3. ot-security-reviewer ◀───┘
                             - Checa colisões %MW e drift (--check)
                             - Exige backup datado prévio
                             - Valida perfil (offline/simulador/bancada) e HITL/MOC
```

## Regras de Coordenação
- **Um agente por instância de software:** nunca disparar dois agentes simultaneamente sobre a mesma instância COM do Control Expert ou do E3Server/E3Studio.
- **Separar o que é offline do que é ao vivo:** geração de ST, `.vbs`, CSV e validação `sync_tags.py --check` rodam offline; apenas a etapa final de build/simulador/leitura usa os servidores MCP.
- **Compatibilidade:** os mesmos papéis e skills funcionam no **Codex, Antigravity, Claude Code e Qwen Code** após rodar `Software/install.ps1`.
