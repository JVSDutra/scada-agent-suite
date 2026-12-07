# Registros históricos do E3 — antes da aplicação funcional

O conteúdo abaixo descreve uma etapa anterior. As observações de scripts sem
lógica são históricas, superadas pela aplicação local e pela integração
Modbus de 07/12/2026. Para o estado atual, abra o [README do exemplo](../README.md).

---

# Evidências e operação do Elipse E3

**Data da execução:** 07/12/2026
**Domínio aberto:** `C:\Users\joaov\AppData\Local\Temp\E3DemoRun\ElipseE3Demo.dom` (cópia do Demo, fora do repositório)

## Capturas

- [`e3_studio_organizer_demo.png`](e3_studio_organizer_demo.png) — E3Studio maximizado, Organizer da cópia do domínio Demo.
- [`e3_viewer_demo_rodando.png`](e3_viewer_demo_rodando.png) — Dashboard padrão do Elipse E3 Demo no Viewer, com gráficos e valores dinâmicos visíveis.

As capturas registram a GUI real, não estão pretas ou vazias. Elas mostram o Demo padrão, não a faceplate da Bomba 01.

## Abrir o Studio com a integridade do agente

O executável instalado do E3Studio solicita elevação. Nesta sessão, o operador conseguiu iniciá-lo com a camada de compatibilidade `RunAsInvoker`, sem aprovar elevação. O Studio abriu a cópia do domínio no desktop interativo com integridade média, compatível com a do helper de Computer Use do T3. O helper então conseguiu ler e operar o Organizer e os controles do Studio.

Para repetir:

1. Use uma cópia gravável do Demo, fora de `Program Files` e fora do Git. Neste teste: `%TEMP%\E3DemoRun\ElipseE3Demo.dom`.
2. Inicie `E3Studio.exe` no desktop interativo com `RunAsInvoker`, a partir de um processo não elevado do mesmo usuário/sessão do T3. Não inicie o comando a partir de um terminal elevado: `RunAsInvoker` conserva o token do processo chamador e não reduz um processo já elevado.
3. Abra a cópia pelo E3Studio e confira o caminho completo no título da janela antes de executar o domínio.
4. Se o helper ainda não puder operar a GUI, verifique a integridade e a sessão do processo alvo e do helper. Igualar a integridade do Studio não garante a do Viewer.

> `RunAsInvoker` não eleva o helper, não contorna o UAC e não concede privilégios administrativos ao Studio. O executável roda com o token do processo que o iniciou; ações que exigem elevação podem falhar. Não use esta técnica para operar domínio de produção.

Exemplo de invocação temporária em PowerShell **não elevado** (inicie o Studio e depois abra a cópia pelo Organizer):

```powershell
$studio = Join-Path $env:ProgramFiles 'Elipse Software\Elipse E3\Bin32\E3Studio.exe'
$env:__COMPAT_LAYER = 'RunAsInvoker'
Start-Process -FilePath $studio
Remove-Item Env:\__COMPAT_LAYER
```

O exemplo de comando acima documenta o mecanismo conhecido do Windows; nesta sessão foi confirmado o resultado de abrir o Studio com `RunAsInvoker`, mas a linha de comando exata usada pelo operador não foi registrada. O caminho `Bin32` corresponde ao processo observado (`E3Studio.exe` em `Program Files\Elipse Software\Elipse E3\Bin32`).

## Resultado e limites verificados

- O Studio abriu o domínio temporário e mostrou os objetos padrão do Demo (`hpFrames`, `Viewer` e outros). O domínio foi executado e o Viewer exibiu o Dashboard Demo com gráficos/valores dinâmicos.
- O Viewer permaneceu em integridade maior que o helper. A captura de tela funcionou, mas a automação do helper não conseguiu navegar seus controles. Portanto, o `RunAsInvoker` do Studio não deve ser tratado como solução para controlar o Viewer.
- O Organizer não continha `XcBomba` nem uma tela da Bomba 01. `tags_e3.csv` não foi importado e nenhum script do exemplo foi executado.
- `XcBomba_scripts.vbs` ainda tem procedimentos de comando, retorno, qualidade ruim, reset e rejeição sem lógica efetiva; `PermissivoOk()` retorna sempre `True`.
- `gerar_objetos_e3.vbs` não foi executado. A classe `Faceplate`/assinatura de `Screen.AddObject` não foi validada no domínio.

Assim, estas imagens são evidência do Studio/Viewer do Demo em execução, não evidência de funcionalidades da faceplate da bomba.
