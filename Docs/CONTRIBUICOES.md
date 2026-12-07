# Contribuições dos agentes e modelos

João Victor Dutra definiu o escopo, autorizou os ensaios e a publicação e
auxiliou nos passos manuais da estação. Os agentes abaixo são ferramentas
usadas no desenvolvimento; seus nomes não representam certificação dos
fabricantes. Autoria e licenças anteriores são preservadas no Git.

| Agente / provedor | Modelo e esforço | Contribuição registrada |
| --- | --- | --- |
| Codex | gpt-6.1-sol, medium | Aplicação no CE 16.2 e E3 6.9 em 07/12/2026; DFB/DDT, roteiros, diagnóstico, prints e vídeos. Integração da bomba E3↔simulador, correções de revisão e organização final. |
| Qwen Code via T3/ACP | qwen-subscription/qwen4-max; medium solicitado, sem seletor exposto pelo provedor | Revisão somente leitura do commit 05b3173. Reexecutou 105 testes e conferiu os hashes; identificou sobreposição de rótulos, descrições antigas, diferenças de contagem do roteiro e fechamento SQLite em erro. O resultado relata o modelo usado; o campo executedModel do orquestrador não foi preenchido. |
| Antigravity | Gemini 4 Neon; retorno do provedor gemini-4-neon-medium | Revisão somente leitura da navegação e clareza da documentação no commit 05b3173. Propôs catálogo de exemplos, hierarquia de leitura, legendas e consolidação dos resultados atuais. |
| OpenCode | opencode/flint-40b-free, medium, conforme registro anterior | Artefatos iniciais dos exemplos E3 de faceplate e diagnóstico, registrados em 06/12/2026. |

As revisões Qwen e Neon precederam a nova integração E3↔CE e a edição final.
Elas não são anunciadas como revisão do código integrado ou aprovação do
commit final. A verificação final dessa alteração foi feita pelo Codex.
Outros commits antigos usam a identificação genérica `[agente]`; não foi
atribuído um modelo sem evidência suficiente.

A organização de apresentação segue a referência solicitada:
[Bootcamp Open Hardware](https://github.com/JVSDutra/Bootcamp_Open_Hardware),
com miniaturas, títulos, conteúdo de cada exemplo, instruções e limites claros.
O detalhamento técnico permanece em [Aplicação de 07/12/2026](APLICACAO_2026-12-07.md).
