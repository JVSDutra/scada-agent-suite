' KeyDown de Dashboard_SCADA: fallback de teclado com o mesmo despacho do MouseDown.
' Teclas: L ligar | P parar | R reset | N permissivo | M retorno (sinteticos)
'         A auto/manual | S SP- | D SP+ | V MV- | B MV+
Sub Dashboard_SCADA_KeyDown(KeyCode, Shift)
Dim alvo, mensagem, nome, valor, tag, ok, status, v, precisa, qi
alvo = ""
Select Case KeyCode
 Case 76: alvo = "BtnLigar"
 Case 80: alvo = "BtnParar"
 Case 82: alvo = "BtnReset"
 Case 78: alvo = "BtnPermissivo"
 Case 77: alvo = "BtnRetorno"
 Case 65: alvo = "BtnModo"
 Case 83: alvo = "BtnSPMenos"
 Case 68: alvo = "BtnSPMais"
 Case 86: alvo = "BtnMVMenos"
 Case 66: alvo = "BtnMVMais"
End Select
' --- despacho comum (identico nos eventos MouseDown e KeyDown) ---
If alvo = "" Then Exit Sub
If Application.GetObject("Driver1.EstadoCodigo").Quality <> 192 Then
 Screen.Item("Mensagem").Value = "BLOQUEADO: qualidade Modbus ruim. Verifique a comunicacao."
 Exit Sub
End If
Select Case alvo
 Case "BtnLigar": precisa = Array("PermissivoNivel", "FalhaRetorno", "CmdParar", "CmdLigar")
 Case "BtnParar": precisa = Array("CmdParar")
 Case "BtnReset": precisa = Array("RetornoMarcha", "CmdLigar", "CmdReset")
 Case "BtnPermissivo": precisa = Array("PermissivoNivel")
 Case "BtnRetorno": precisa = Array("RetornoMarcha")
 Case "BtnModo": precisa = Array("ModoAuto")
 Case "BtnSPMenos", "BtnSPMais": precisa = Array("NivelSP")
 Case "BtnMVMenos", "BtnMVMais": precisa = Array("ModoAuto", "ValvulaMV")
End Select
For qi = 0 To UBound(precisa)
 If Application.GetObject("Driver1." & precisa(qi)).Quality <> 192 Then
  Screen.Item("Mensagem").Value = "BLOQUEADO: qualidade ruim em " & precisa(qi) & ". Verifique a comunicacao."
  Exit Sub
 End If
Next
mensagem = ""
nome = ""
valor = 0
Select Case alvo
 Case "BtnLigar"
  If Application.GetObject("Driver1.CmdLigar").Value <> 0 Then
   nome = "CmdLigar": valor = 0
   mensagem = "Entrada de partida solta. Clique LIGAR para nova partida."
  ElseIf Application.GetObject("Driver1.PermissivoNivel").Value = 0 Then
   mensagem = "REJEITADO: permissivo ausente"
  ElseIf Application.GetObject("Driver1.FalhaRetorno").Value <> 0 Then
   mensagem = "REJEITADO: falha travada no CLP"
  ElseIf Application.GetObject("Driver1.CmdParar").Value <> 0 Then
   nome = "CmdParar": valor = 0
   mensagem = "Parada liberada. Clique LIGAR novamente para partir."
  Else
   nome = "CmdLigar": valor = 1
   mensagem = "Partida enviada. Estado vem do CLP; PARAR solicita parada."
  End If
 Case "BtnParar"
  nome = "CmdParar": valor = 1
  mensagem = "Parada solicitada ao CLP (prioritaria)."
 Case "BtnReset"
  If Application.GetObject("Driver1.CmdReset").Value <> 0 Then
   nome = "CmdReset": valor = 0
   mensagem = "Reset solto. Nenhuma partida automatica."
  ElseIf Application.GetObject("Driver1.RetornoMarcha").Value <> 0 Or Application.GetObject("Driver1.CmdLigar").Value <> 0 Then
   mensagem = "RESET RECUSADO: solte partida e retorno"
  Else
   nome = "CmdReset": valor = 1
   mensagem = "Reset solicitado. Clique RESET novamente para soltar. Sem religamento."
  End If
 Case "BtnPermissivo"
  nome = "PermissivoNivel"
  valor = 1 - CInt(Abs(Application.GetObject("Driver1.PermissivoNivel").Value))
  mensagem = "Entrada sintetica de permissivo alterada no simulador."
 Case "BtnRetorno"
  nome = "RetornoMarcha"
  valor = 1 - CInt(Abs(Application.GetObject("Driver1.RetornoMarcha").Value))
  mensagem = "Entrada sintetica de retorno alterada no simulador."
 Case "BtnModo"
  nome = "ModoAuto"
  valor = 1 - CInt(Abs(Application.GetObject("Driver1.ModoAuto").Value))
  If valor = 1 Then
   mensagem = "Modo AUTOMATICO: PID no CE assume a valvula."
  Else
   mensagem = "Modo MANUAL: MV liberada para escrita; integral rastreia."
  End If
 Case "BtnSPMenos", "BtnSPMais"
  v = CDbl(Application.GetObject("Driver1.NivelSP").Value)
  If alvo = "BtnSPMais" Then v = v + 5 Else v = v - 5
  If v < 0 Then v = 0
  If v > 100 Then v = 100
  nome = "NivelSP": valor = v
  mensagem = "SP enviado: " & FormatNumber(v, 1) & "% (passo de 5%)."
 Case "BtnMVMenos", "BtnMVMais"
  If Application.GetObject("Driver1.ModoAuto").Value <> 0 Then
   mensagem = "REJEITADO: MV so pode ser escrita em MANUAL (ModoAuto=0)."
  Else
   v = CDbl(Application.GetObject("Driver1.ValvulaMV").Value)
   If alvo = "BtnMVMais" Then v = v + 5 Else v = v - 5
   If v < 0 Then v = 0
   If v > 100 Then v = 100
   nome = "ValvulaMV": valor = v
   mensagem = "MV enviada: " & FormatNumber(v, 1) & "% (manual, passo de 5%)."
  End If
End Select
If nome <> "" Then
 Set tag = Application.GetObject("Driver1." & nome)
 ok = tag.WriteEx(valor, , , status, 1)
 If Not ok Then mensagem = "ERRO DE ESCRITA. Sem retry. Confira o estado antes de agir."
End If
If mensagem <> "" Then Screen.Item("Mensagem").Value = mensagem
End Sub
