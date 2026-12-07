# Estado técnico do scada-agent-suite

## Última passagem

- **Agente:** Codex (gpt-6.1-sol, medium). **Data:** 07/12/2026.
- **Feito:** retomada dos quatro exemplos no CE 16.2/E3 6.9; bomba e DFB completo
  do tanque executados no simulador local; tela funcional aplicada à cópia do
  Demo E3; diagnóstico Modbus implementado e consulta SQLite protegida.
- **Verificado:** 105 testes base, 5 testes da bomba no CE, 15 fases reais da
  bomba, 18 verificações do ensaio PID de 180 s e 17 verificações no replay
  com recuperação de saturações. Sync sem drift nas 15 tags.
- **Arquivos:** roteiros e gerador em `Firmware/examples/`, scripts E3 e
  diagnóstico em `Software/examples/`, adaptador CE em `Software/mcp/`,
  evidências por exemplo e relatório [APLICACAO_2026-12-07](Docs/APLICACAO_2026-12-07.md).
- **Estado final:** bomba desligada, parada solicitada; tanque manual/MV=0;
  projeto CE em RUN/EQUAL antes de desconectar a engenharia. Demo original
  preservado; cópias e backups no WORK indicado no relatório.
- **Vídeos:** `outputs/videos/aplicacao-2026-12-07/`, fora do Git, 3 min CE e
  2 min E3. Nenhum push ou upload.
- **Limites/próximo passo:** a faceplate E3 é local e não escreve no CE;
  integrar tags e qualidade reais se solicitado. Hardware, reinícios,
  falha de sensor e overrun permanecem sem validação. Para a rodada Qwen,
  usar uma sessão independente e ler o relatório e os READMEs dos exemplos.
