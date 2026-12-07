"""Sessão local do control-expert-mcp 0.9.1 com seleção explícita de simulador.

Executar com o Python do MCP CE instalado: python -m ce_simulator_session.
Não altera configurações de clientes ou o pacote instalado. A ferramenta extra
seleciona apenas o alvo simulador para o build, antes da conexão/transferência.
As demais ferramentas e gates continuam sendo os do pacote original.
"""
from control_expert_mcp import constants
from control_expert_mcp import server


@server.mcp.tool()
def select_simulator_build() -> dict:
    """Seleciona o simulador pela chamada COM METHOD definida na TLB instalada."""
    def action():
        app = server.ce._ensure_app()
        project = server.ce._project(write=True)
        app.SetSelectTarget(constants.TARGET_SIMULATOR, project)
        selected = int(app.SelectTarget)
        if selected != constants.TARGET_SIMULATOR:
            raise RuntimeError("O alvo de compilação não é o simulador")
        return {"select_target": selected, "expected": constants.TARGET_SIMULATOR}

    return server.ce._run(action)


if __name__ == "__main__":
    server.main()
