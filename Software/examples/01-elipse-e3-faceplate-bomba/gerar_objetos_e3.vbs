' Evento OnStartRunning de Bomba01_Aplicacao (Panel.Screen), CP1252.
' Cole somente o corpo no evento: o E3 protege Sub/End Sub do editor.
Sub Bomba01_Aplicacao_OnStartRunning()
' Demo local E3: comandos sinteticos, sem ligacao ao CLP.
Dim nomes, valores, i, obj
nomes = Array("Titulo", "Instrucoes", "Estado", "Permissivo", "Retorno", "Qualidade", "Falha", "Mensagem", "Aviso")
valores = Array("BOMBA 01 | DEMONSTRACAO E3", "Teclas: L ligar | P parar | N permissivo | M retorno | F falha | R reset | Q qualidade", "PARADA", "1", "0", "192", "0", "Pronta para comando", "SIMULACAO LOCAL DO FACEPLATE. Sem escrita no CLP.")
For i = 0 To UBound(nomes)
 Set obj = Screen.AddObject("DrawString", True, nomes(i))
 obj.X = 1000
 If i >= 3 And i <= 6 Then obj.X = 11000
 obj.Y = 800 + i * 1700
 obj.Width = 29500
 obj.Height = 1200
 obj.Value = valores(i)
 obj.TextFont.Size = 16
 obj.TextColor = RGB(25,45,60)
Next
Screen.Item("Estado").TextColor = RGB(0,100,150)
For i = 3 To 6
 Set obj = Screen.AddObject("DrawString", True, "Rotulo" & i)
 obj.X = 1000
 obj.Y = 800 + i * 1700
 obj.Width = 9000
 obj.Height = 1200
 obj.Value = nomes(i) & ":"
 obj.TextFont.Size = 16
 obj.TextColor = RGB(70,70,70)
Next
End Sub