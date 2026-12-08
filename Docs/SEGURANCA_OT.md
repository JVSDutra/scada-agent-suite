# Segurança OT por Camada (`scada-agent-suite`)

> **Alerta fundamental:** o protocolo **Modbus TCP não possui autenticação nem criptografia**. Uma flag `read-only` em um servidor MCP é apenas uma trava no cliente — **não é fronteira de segurança** na rede industrial.

## Controles Obrigatórios por Camada

| Camada | Controle Obrigatório |
| :--- | :--- |
| **1. Rede (IEC 62443 / Purdue)** | Nunca conectar estação com agente diretamente à rede de controle em produção. Usar DMZ, firewall/allowlist de IPs/portas e validar sempre em **Simulador PLC** (`127.0.0.1:502`) ou bancada isolada. |
| **2. Protocolo** | Preferir **OPC UA** com `SignAndEncrypt`, certificados mútuos e autenticação de usuário (OFS / E3 OPC UA Server) em vez de Modbus TCP aberto. |
| **3. Banco de Dados (E3)** | Conectar agentes apenas com **usuário SQL somente leitura** sobre views/réplicas de histórico (`E3Storage`). O `e3_live_mcp.py` aceita **apenas consultas predefinidas** (nunca SQL arbitrário). |
| **4. Estação e Agente** | Perfis separados (`offline`, `simulador`, `bancada`). Manter `CE_MCP_ENABLE_ONLINE=0` e `E3_MCP_ENABLE_WRITE=0`. Aprovação vinculada a alvo, projeto, operação e sessão (invalidada em reconexão/troca de alvo). |
| **5. Operações Bloqueadas** | `RUN`/`STOP`, *force*, alteração online, download em CLP físico, reconhecimento de alarmes e automação de UI (`pywinauto`) fora de plano aprovado + **MOC** (*Management of Change*). |
| **6. Escrita em Tags E3** | Mesmo uma tag interna do E3 pode disparar scripts/equipamentos. Toda escrita permitida em bancada deve passar por **allowlist, checagem de tipo, faixa (min/max) e limite de frequência**, sem retry automático após timeout. |
| **7. Dados & Prompt Injection** | Sanitizar nomes de tags, descrições, comentários `.XEF`/`.vbs` e mensagens de alarme antes de injetar no contexto do LLM. Tratar como dado não confiável. |
| **8. Supply Chain & Backup** | Pinar versões e commits de MCPs/skills de terceiros (`control-expert-mcp` v0.9.1). Manter backup consistente (`.STA`, `.dom`/`.prj`/`.lib`, SQL) **fora do Git** com teste periódico de restauração. |

No MCP E3, contrato canônico ausente ou vazio impede a inicialização. Leituras
COM também exigem tag no contrato. Escritas têm intervalo mínimo de **200 ms
por tag**, medido com relógio monotônico e reservado antes do envio, inclusive
em falha/timeout. Excesso retorna `WRITE_RATE_LIMITED`, sem enfileirar retry.
O cliente Modbus usa timeout de 2 s e `retries=0`. Essas guardas pertencem ao
MCP Python; não são impostas aos scripts ou ao driver do E3.
