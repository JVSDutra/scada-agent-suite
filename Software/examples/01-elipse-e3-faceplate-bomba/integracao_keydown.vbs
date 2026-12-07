' KeyDown: escrita sincrona, sem retry, allowlist fixa para o simulador.
Sub Bomba01_Integrada_KeyDown(KeyCode, Shift)
Dim nome, valor, mensagem, ok, status, tag
nome = ""
mensagem = ""
If Application.GetObject("Driver1.EstadoCodigo").Quality <> 192 Then
 Screen.Item("Mensagem").Value = "BLOQUEADO: qualidade Modbus ruim. Verifique a comunicacao."
 Exit Sub
End If
Select Case KeyCode
 Case 76
  If Application.GetObject("Driver1.PermissivoNivel").Value = 0 Then
   mensagem = "REJEITADO: permissivo ausente"
  ElseIf Application.GetObject("Driver1.FalhaRetorno").Value <> 0 Then
   mensagem = "REJEITADO: falha travada no CLP"
  ElseIf Application.GetObject("Driver1.CmdParar").Value <> 0 Then
   nome = "CmdParar": valor = 0
   mensagem = "Parada liberada. Pressione L novamente para partir."
  Else
   nome = "CmdLigar": valor = 1
   mensagem = "Partida enviada. K solta a entrada; estado vem do CLP."
  End If
 Case 75
  nome = "CmdLigar": valor = 0
  mensagem = "Entrada de partida solta"
 Case 80
  nome = "CmdParar": valor = 1
  mensagem = "Parada solicitada ao CLP"
 Case 82
  If Application.GetObject("Driver1.RetornoMarcha").Value <> 0 Or Application.GetObject("Driver1.CmdLigar").Value <> 0 Then
   mensagem = "RESET RECUSADO: solte partida e retorno"
  Else
   nome = "CmdReset": valor = 1
   mensagem = "Reset solicitado. T solta reset. Nenhuma partida automatica."
  End If
 Case 84
  nome = "CmdReset": valor = 0
  mensagem = "Entrada de reset solta"
 Case 78
  nome = "PermissivoNivel"
  valor = 1 - CInt(Abs(Application.GetObject("Driver1.PermissivoNivel").Value))
  mensagem = "Entrada sintetica de nivel alterada no simulador"
 Case 77
  nome = "RetornoMarcha"
  valor = 1 - CInt(Abs(Application.GetObject("Driver1.RetornoMarcha").Value))
  mensagem = "Entrada sintetica de retorno alterada no simulador"
End Select
If nome <> "" Then
 Set tag = Application.GetObject("Driver1." & nome)
 ok = tag.WriteEx(valor, , , status, 1)
 If Not ok Then mensagem = "ERRO DE ESCRITA. Sem retry. Confira o estado antes de agir."
End If
If mensagem <> "" Then Screen.Item("Mensagem").Value = mensagem
End Sub
