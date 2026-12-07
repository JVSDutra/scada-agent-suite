' OnStartRunning de Bomba01_Aplicacao. Somente copia de simulacao.
' Driver1 deve usar exclusivamente Modbus TCP 127.0.0.1:502.
Sub Bomba01_Integrada_OnStartRunning()
Dim drv, tag, nomes, itens, i, obj, rotulos, fonte
Set drv = Application.GetObject("Driver1")
drv.ReadRetries = 0
drv.WriteRetries = 0
nomes = Array("CmdLigar", "CmdParar", "PermissivoNivel", "RetornoMarcha", "Ligada", "FalhaRetorno", "CmdReset", "EstadoCodigo")
itens = Array("scl0", "scl1", "scl2", "scl3", "scl4", "scl5", "scl6", "hr0")
For i = 0 To 7
 Set tag = Nothing
 On Error Resume Next
 Set tag = Application.GetObject("Driver1." & nomes(i))
 Err.Clear
 On Error GoTo 0
 If tag Is Nothing Then
  Set tag = drv.AddObject("IOTag", False, nomes(i))
  tag.ParamDevice = "1:"
  tag.ParamItem = itens(i)
  tag.Scan = 200
  tag.AllowRead = True
  tag.AllowWrite = (i = 0 Or i = 1 Or i = 2 Or i = 3 Or i = 6)
  tag.Activate
 End If
Next
rotulos = Array("BOMBA 01 | E3 - SIMULADOR CE", "L ligar | K soltar partida | P parar | R reset | T soltar reset | N nivel | M retorno", "0 parada / 1 partindo / 2 marcha / 3 falha. Qualidade boa = 192.", "ESCRITAS SOMENTE NO SIMULADOR LOCAL. N e M sao entradas sinteticas.")
For i = 0 To 3
 Set obj = Screen.AddObject("DrawString", True, "Info" & i)
 obj.X = 800
 obj.Y = 500 + i * 1300
 obj.Width = 30000
 obj.Height = 1100
 obj.TextFont.Size = 14
 obj.Value = rotulos(i)
Next
For i = 0 To 8
 Set obj = Screen.AddObject("DrawString", True, "Rotulo" & i)
 obj.X = 1000
 obj.Y = 6500 + i * 1250
 obj.Width = 10000
 obj.Height = 1100
 obj.TextFont.Size = 16
 If i < 8 Then
  obj.Value = nomes(i)
  fonte = "Driver1." & nomes(i) & ".Value"
 Else
  obj.Value = "Qualidade Modbus"
  fonte = "Driver1.EstadoCodigo.Quality"
 End If
 Set obj = Screen.AddObject("DrawString", True, "Valor" & i)
 obj.X = 12000
 obj.Y = 6500 + i * 1250
 obj.Width = 7000
 obj.Height = 1100
 obj.TextFont.Size = 16
 obj.Links.CreateLink "Value", fonte, 0
Next
Set obj = Screen.AddObject("DrawString", True, "Mensagem")
obj.X = 1000
obj.Y = 18500
obj.Width = 30000
obj.Height = 1400
obj.TextFont.Size = 14
obj.Value = "Aguardando leituras. Nenhum comando escrito na abertura."
End Sub
