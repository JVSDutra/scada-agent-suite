# Exemplo 01 — Faceplate Elipse E3: Bomba (`Bomba01`)

**Data:** 06/12/2026
**Agente:** OpenCode (`opencode/flint-40b-free`, esforço `medium`) — subagente de implementação do orquestrador T3 (thread `f83ca2eb-8547-4d03-b028-305c1dba2031`).

## Objetivo

Declarar a faceplate da **Bomba 01** no **Elipse E3** (comando de partida/parada, retorno de marcha, qualidade ruim e rejeição pelo CLP) e os scripts associados, seguindo o Exemplo 01 do plano `milpatec-core\outputs\plano-repo-scada.md`.

## Arquivos

| Arquivo | Papel |
| :--- | :--- |
| `XcBomba_scripts.vbs` | Exportação de scripts do E3Studio: comando, retorno, qualidade ruim e rejeição pelo CLP. |
| `gerar_objetos_e3.vbs` | Gerador de objetos faceplate via `Screen.AddObject` (dentro do E3Studio/E3Viewer). |
| `test_bomba_e3_artifacts.py` | Suíte `pytest`: valida encoding `CP1252` e ausência de chamadas inseguras. |

## Regras

- O **CSV** de tags é gerado pelo `Software/sync/sync_tags.py` a partir de `Software/sync/tags_canonical.yaml`; **não** é criado aqui duplicado (`tags_bomba.yaml`).
- Scripts `.vbs` usam encoding `CP1252` (convenção do `.gitattributes` do repositório).
- `Screen.AddObject` roda **dentro** do contexto do E3; nunca via `cscript.exe`.

## Como validar

```bash
python -m pytest Software/examples/01-elipse-e3-faceplate-bomba/test_bomba_e3_artifacts.py -v
```
