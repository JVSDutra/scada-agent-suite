' Evento KeyDown de Bomba01_Aplicacao: demonstracao local, sem escrita no CLP.
' Rejeicao por permissivo, Qualidade, Retorno, CmdLigar, CmdParar e reset.
Sub Bomba01_Aplicacao_KeyDown(KeyCode, Shift)
Dim estado, permissivo, retorno, qualidade, falha, mensagem
estado = CStr(Screen.Item("Estado").Value)
permissivo = CInt(Screen.Item("Permissivo").Value)
retorno = CInt(Screen.Item("Retorno").Value)
qualidade = CInt(Screen.Item("Qualidade").Value)
falha = CInt(Screen.Item("Falha").Value)
mensagem = ""
Select Case KeyCode
 Case 76
  If qualidade <> 192 Then
   mensagem = "REJEITADO: qualidade ruim; comando bloqueado"
  ElseIf permissivo = 0 Then
   mensagem = "REJEICAO: permissivo de nivel ausente"
  ElseIf falha = 1 Then
   mensagem = "REJEITADO: falha travada; reset necessario"
  Else
   estado = "PARTINDO"
   If retorno = 1 Then estado = "EM MARCHA"
   mensagem = "CmdLigar aceito (simulacao local)"
  End If
 Case 80
  estado = "PARADA"
  mensagem = "CmdParar prioritario aplicado"
 Case 78
  permissivo = 1 - permissivo
  If permissivo = 0 Then estado = "PARADA"
  mensagem = "Permissivo alterado; retorno da permissao nao religa"
 Case 77
  retorno = 1 - retorno
  If estado = "PARTINDO" And retorno = 1 Then estado = "EM MARCHA"
  mensagem = "RetornoMarcha sintetico alterado"
 Case 70
  falha = 1
  retorno = 0
  estado = "FALHA"
  mensagem = "FalhaRetorno injetada; temporizacao de 3 s validada no CE"
 Case 82
  If retorno = 0 Then
   falha = 0
   estado = "PARADA"
   mensagem = "RESET aceito sem religamento automatico"
  Else
   mensagem = "RESET recusado: retorno ainda ligado"
  End If
 Case 81
  If qualidade = 192 Then
   qualidade = 0
  Else
   qualidade = 192
  End If
  mensagem = "Qualidade OPC sintetica alternada: 192 boa / 0 ruim"
End Select
Screen.Item("Estado").Value = estado
Screen.Item("Permissivo").Value = permissivo
Screen.Item("Retorno").Value = retorno
Screen.Item("Qualidade").Value = qualidade
Screen.Item("Falha").Value = falha
Screen.Item("Mensagem").Value = mensagem
Screen.Item("Estado").TextColor = RGB(0,100,150)
If estado = "EM MARCHA" Then Screen.Item("Estado").TextColor = RGB(0,130,50)
If falha = 1 Or qualidade <> 192 Then Screen.Item("Estado").TextColor = RGB(190,30,30)
End Sub