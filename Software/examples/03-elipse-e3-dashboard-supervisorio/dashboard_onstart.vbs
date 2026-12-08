' OnStartRunning de Dashboard_SCADA (1280x760). Somente copia de simulacao.
' Driver1 deve usar exclusivamente Modbus TCP 127.0.0.1:502, unit ID 1, base 0.
' REAL 32 bits low-word-first: item hrN.f.b2 (float + swap words).
' Nenhuma escrita Modbus na abertura; apenas tags, objetos e links.
' FillStyle=11 pinta com BackgroundColor; BorderStyle 0=solida, 5=sem borda.
Sub Dashboard_SCADA_OnStartRunning()
Dim drv, tag, i, obj, lnk, nomes, itens, rw, kx, ky
Set drv = Application.GetObject("Driver1")
drv.ReadRetries = 0
drv.WriteRetries = 0
nomes = Array("CmdLigar", "CmdParar", "PermissivoNivel", "RetornoMarcha", "Ligada", "FalhaRetorno", "CmdReset", "EstadoCodigo", "ModoAuto", "AlarmeWord", "NivelPV", "NivelSP", "ValvulaMV", "Kp", "Ki", "AlarmeHH", "AlarmeH", "AlarmeL", "AlarmeLL")
itens = Array("scl0", "scl1", "scl2", "scl3", "scl4", "scl5", "scl6", "hr0", "scl20", "hr10", "hr100.f.b2", "hr102.f.b2", "hr104.f.b2", "hr106.f.b2", "hr108.f.b2", "hr10/1", "hr10/2", "hr10/3", "hr10/4")
rw = Array(1, 1, 1, 1, 0, 0, 1, 0, 1, 0, 0, 1, 1, 0, 0, 0, 0, 0, 0)
For i = 0 To UBound(nomes)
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
  tag.AllowWrite = (rw(i) = 1)
  tag.Activate
 Else
  If tag.ParamDevice <> "1:" Or tag.ParamItem <> itens(i) Then
   Err.Raise 513, "Dashboard_SCADA", "BLOQUEADO: mapeamento divergente em Driver1." & nomes(i)
  End If
  If tag.AllowRead <> True Or tag.AllowWrite <> (rw(i) = 1) Then
   Err.Raise 514, "Dashboard_SCADA", "BLOQUEADO: permissao divergente em Driver1." & nomes(i)
  End If
 End If
Next
kx = Screen.FromPixelX(1000) / 1000.0
ky = Screen.FromPixelY(1000) / 1000.0
Screen.BackgroundColor = RGB(11, 18, 32)
' Cabecalho
Set obj = Screen.AddObject("DrawRect", True, "HeaderBar")
obj.X = 0 : obj.Y = 0 : obj.Width = 1280 * kx : obj.Height = 56 * ky
obj.FillStyle = 11 : obj.BackgroundColor = RGB(15, 23, 42) : obj.BorderStyle = 5
Set obj = Screen.AddObject("DrawString", True, "Titulo")
obj.X = 20 * kx : obj.Y = 14 * ky : obj.Width = 950 * kx : obj.Height = 30 * ky
obj.BackgroundStyle = 0 : obj.BorderStyle = 5
obj.Value = "SCADA AGENT SUITE - SUPERVISORIO BOMBA 01 + TANQUE PID"
obj.TextFont.Size = 17 : obj.TextFont.Bold = True : obj.TextColor = RGB(226, 232, 240)
Set obj = Screen.AddObject("DrawRect", True, "ComBadge")
obj.X = 1064 * kx : obj.Y = 12 * ky : obj.Width = 196 * kx : obj.Height = 32 * ky
obj.FillStyle = 11 : obj.BorderStyle = 0 : obj.BorderWidth = 1 : obj.BorderColor = RGB(71, 85, 105)
Set lnk = obj.Links.CreateLink("BackgroundColor", "Driver1.EstadoCodigo.Quality", 4)
lnk.InsertRow() : lnk.Item(1).Min = 0 : lnk.Item(1).Max = 191 : lnk.Item(1).Value = RGB(127, 29, 29)
lnk.InsertRow() : lnk.Item(2).Min = 192 : lnk.Item(2).Max = 192 : lnk.Item(2).Value = RGB(20, 83, 45)
lnk.InsertRow() : lnk.Item(3).Min = 193 : lnk.Item(3).Max = 255 : lnk.Item(3).Value = RGB(127, 29, 29)
Set obj = Screen.AddObject("DrawString", True, "ComRotulo")
obj.X = 1074 * kx : obj.Y = 18 * ky : obj.Width = 90 * kx : obj.Height = 20 * ky
obj.BackgroundStyle = 0 : obj.BorderStyle = 5
obj.Value = "QUAL. hr0" : obj.TextFont.Size = 9 : obj.TextColor = RGB(148, 163, 184)
Set obj = Screen.AddObject("DrawString", True, "ComValor")
obj.X = 1170 * kx : obj.Y = 16 * ky : obj.Width = 80 * kx : obj.Height = 24 * ky
obj.BackgroundStyle = 0 : obj.BorderStyle = 5
obj.TextFont.Size = 14 : obj.TextFont.Bold = True : obj.TextColor = RGB(226, 232, 240)
obj.Links.CreateLink "Value", "Driver1.EstadoCodigo.Quality", 0
' Painel da bomba
Set obj = Screen.AddObject("DrawRect", True, "PainelBomba")
obj.X = 16 * kx : obj.Y = 72 * ky : obj.Width = 560 * kx : obj.Height = 560 * ky
obj.FillStyle = 11 : obj.BackgroundColor = RGB(17, 27, 46)
obj.BorderStyle = 0 : obj.BorderWidth = 1 : obj.BorderColor = RGB(42, 60, 90)
Set obj = Screen.AddObject("DrawString", True, "TituloBomba")
obj.X = 32 * kx : obj.Y = 84 * ky : obj.Width = 400 * kx : obj.Height = 22 * ky
obj.BackgroundStyle = 0 : obj.BorderStyle = 5
obj.Value = "BOMBA 01 - CE-01 - PARTIDA, INTERTRAVAMENTO E FALHA"
obj.TextFont.Size = 12 : obj.TextFont.Bold = True : obj.TextColor = RGB(56, 189, 248)
Set obj = Screen.AddObject("DrawString", True, "RotuloSuccao")
obj.X = 40 * kx : obj.Y = 168 * ky : obj.Width = 120 * kx : obj.Height = 16 * ky
obj.BackgroundStyle = 0 : obj.BorderStyle = 5
obj.Value = "SUCCAO" : obj.TextFont.Size = 9 : obj.TextColor = RGB(148, 163, 184)
Set obj = Screen.AddObject("DrawRect", True, "TuboSuccao")
obj.X = 40 * kx : obj.Y = 190 * ky : obj.Width = 120 * kx : obj.Height = 16 * ky
obj.FillStyle = 11 : obj.BackgroundColor = RGB(71, 85, 105) : obj.BorderStyle = 5
Set obj = Screen.AddObject("DrawRect", True, "TuboDescarga")
obj.X = 270 * kx : obj.Y = 190 * ky : obj.Width = 120 * kx : obj.Height = 16 * ky
obj.FillStyle = 11 : obj.BackgroundColor = RGB(71, 85, 105) : obj.BorderStyle = 5
Set obj = Screen.AddObject("DrawString", True, "RotuloDescarga")
obj.X = 270 * kx : obj.Y = 168 * ky : obj.Width = 120 * kx : obj.Height = 16 * ky
obj.BackgroundStyle = 0 : obj.BorderStyle = 5
obj.Value = "DESCARGA" : obj.TextFont.Size = 9 : obj.TextColor = RGB(148, 163, 184)
Set obj = Screen.AddObject("DrawTank", True, "CorpoBomba")
obj.X = 170 * kx : obj.Y = 150 * ky : obj.Width = 100 * kx : obj.Height = 100 * ky
obj.FillStyle = 11 : obj.BorderStyle = 0 : obj.BorderWidth = 2 : obj.BorderColor = RGB(148, 163, 184)
Set lnk = obj.Links.CreateLink("BackgroundColor", "Driver1.EstadoCodigo.Value", 4)
lnk.InsertRow() : lnk.Item(1).Min = 0 : lnk.Item(1).Max = 0 : lnk.Item(1).Value = RGB(100, 116, 139)
lnk.InsertRow() : lnk.Item(2).Min = 1 : lnk.Item(2).Max = 1 : lnk.Item(2).Value = RGB(245, 158, 11)
lnk.InsertRow() : lnk.Item(3).Min = 2 : lnk.Item(3).Max = 2 : lnk.Item(3).Value = RGB(34, 197, 94)
lnk.InsertRow() : lnk.Item(4).Min = 3 : lnk.Item(4).Max = 3 : lnk.Item(4).Value = RGB(239, 68, 68)
Set obj = Screen.AddObject("DrawString", True, "SimboloM")
obj.X = 170 * kx : obj.Y = 172 * ky : obj.Width = 100 * kx : obj.Height = 56 * ky
obj.BackgroundStyle = 0 : obj.BorderStyle = 5
obj.Value = "M" : obj.TextFont.Size = 30 : obj.TextFont.Bold = True
obj.TextColor = RGB(255, 255, 255) : obj.TextAlignment = 1 : obj.VertTextAlignment = 1
Set obj = Screen.AddObject("DrawString", True, "SetaFluxo")
obj.X = 392 * kx : obj.Y = 182 * ky : obj.Width = 30 * kx : obj.Height = 30 * ky
obj.BackgroundStyle = 0 : obj.BorderStyle = 5
obj.Value = ">" : obj.TextFont.Size = 20 : obj.TextFont.Bold = True
Set lnk = obj.Links.CreateLink("TextColor", "Driver1.Ligada.Value", 3)
lnk.OnValue = RGB(34, 197, 94) : lnk.OffValue = RGB(30, 41, 59)
Set obj = Screen.AddObject("DrawString", True, "RotuloEstado")
obj.X = 32 * kx : obj.Y = 262 * ky : obj.Width = 200 * kx : obj.Height = 18 * ky
obj.BackgroundStyle = 0 : obj.BorderStyle = 5
obj.Value = "ESTADO (VEM DO CLP)" : obj.TextFont.Size = 10 : obj.TextColor = RGB(148, 163, 184)
Set obj = Screen.AddObject("DrawString", True, "EstadoTexto")
obj.X = 32 * kx : obj.Y = 280 * ky : obj.Width = 320 * kx : obj.Height = 36 * ky
obj.BackgroundStyle = 0 : obj.BorderStyle = 5
obj.TextFont.Size = 22 : obj.TextFont.Bold = True : obj.TextColor = RGB(226, 232, 240)
Set lnk = obj.Links.CreateLink("Value", "Driver1.EstadoCodigo.Value", 4)
lnk.InsertRow() : lnk.Item(1).Min = 0 : lnk.Item(1).Max = 0 : lnk.Item(1).Value = "PARADA"
lnk.InsertRow() : lnk.Item(2).Min = 1 : lnk.Item(2).Max = 1 : lnk.Item(2).Value = "PARTINDO"
lnk.InsertRow() : lnk.Item(3).Min = 2 : lnk.Item(3).Max = 2 : lnk.Item(3).Value = "MARCHA"
lnk.InsertRow() : lnk.Item(4).Min = 3 : lnk.Item(4).Max = 3 : lnk.Item(4).Value = "FALHA"
' Badges de indicadores da bomba
Dim badges, bcores, bx
badges = Array("PermissivoNivel", "RetornoMarcha", "Ligada", "FalhaRetorno")
bcores = Array(RGB(34, 197, 94), RGB(34, 197, 94), RGB(34, 197, 94), RGB(239, 68, 68))
For i = 0 To 3
 bx = 32 + i * 132
 Set obj = Screen.AddObject("DrawString", True, "Badge" & badges(i))
 obj.X = bx * kx : obj.Y = 316 * ky : obj.Width = 120 * kx : obj.Height = 24 * ky
 obj.BackgroundStyle = 1 : obj.BorderStyle = 0 : obj.BorderWidth = 1 : obj.BorderColor = RGB(71, 85, 105)
 obj.Value = UCase(badges(i)) : obj.TextFont.Size = 9 : obj.TextFont.Bold = True
 obj.TextColor = RGB(255, 255, 255) : obj.TextAlignment = 1 : obj.VertTextAlignment = 1
 Set lnk = obj.Links.CreateLink("BackgroundColor", "Driver1." & badges(i) & ".Value", 3)
 lnk.OnValue = bcores(i) : lnk.OffValue = RGB(30, 41, 59)
 Set obj = Screen.AddObject("DrawString", True, "Valor" & badges(i))
 obj.X = bx * kx : obj.Y = 342 * ky : obj.Width = 120 * kx : obj.Height = 20 * ky
 obj.BackgroundStyle = 0 : obj.BorderStyle = 5
 obj.TextFont.Size = 12 : obj.TextColor = RGB(226, 232, 240) : obj.TextAlignment = 1
 obj.Links.CreateLink "Value", "Driver1." & badges(i) & ".Value", 0
Next
' Botoes da bomba (DrawString clicavel; despacho no MouseDown da tela)
Set obj = Screen.AddObject("DrawString", True, "BtnLigar")
obj.X = 32 * kx : obj.Y = 392 * ky : obj.Width = 160 * kx : obj.Height = 44 * ky
obj.BackgroundStyle = 1 : obj.BorderStyle = 0 : obj.BorderWidth = 1 : obj.BorderColor = RGB(34, 197, 94)
obj.Value = "LIGAR" : obj.TextFont.Size = 15 : obj.TextFont.Bold = True
obj.TextColor = RGB(255, 255, 255) : obj.TextAlignment = 1 : obj.VertTextAlignment = 1
obj.BackgroundColor = RGB(21, 128, 61)
Set obj = Screen.AddObject("DrawString", True, "BtnParar")
obj.X = 208 * kx : obj.Y = 392 * ky : obj.Width = 160 * kx : obj.Height = 44 * ky
obj.BackgroundStyle = 1 : obj.BorderStyle = 0 : obj.BorderWidth = 1 : obj.BorderColor = RGB(239, 68, 68)
obj.Value = "PARAR" : obj.TextFont.Size = 15 : obj.TextFont.Bold = True
obj.TextColor = RGB(255, 255, 255) : obj.TextAlignment = 1 : obj.VertTextAlignment = 1
obj.BackgroundColor = RGB(153, 27, 27)
Set obj = Screen.AddObject("DrawString", True, "BtnReset")
obj.X = 384 * kx : obj.Y = 392 * ky : obj.Width = 160 * kx : obj.Height = 44 * ky
obj.BackgroundStyle = 1 : obj.BorderStyle = 0 : obj.BorderWidth = 1 : obj.BorderColor = RGB(245, 158, 11)
obj.Value = "RESET" : obj.TextFont.Size = 15 : obj.TextFont.Bold = True
obj.TextColor = RGB(255, 255, 255) : obj.TextAlignment = 1 : obj.VertTextAlignment = 1
obj.BackgroundColor = RGB(146, 64, 14)
Set obj = Screen.AddObject("DrawString", True, "BtnPermissivo")
obj.X = 32 * kx : obj.Y = 444 * ky : obj.Width = 250 * kx : obj.Height = 26 * ky
obj.BackgroundStyle = 1 : obj.BorderStyle = 0 : obj.BorderWidth = 1 : obj.BorderColor = RGB(71, 85, 105)
obj.Value = "ALTERNAR PERMISSIVO (SIM)" : obj.TextFont.Size = 10
obj.TextColor = RGB(226, 232, 240) : obj.TextAlignment = 1 : obj.VertTextAlignment = 1
obj.BackgroundColor = RGB(30, 41, 59)
Set obj = Screen.AddObject("DrawString", True, "BtnRetorno")
obj.X = 298 * kx : obj.Y = 444 * ky : obj.Width = 246 * kx : obj.Height = 26 * ky
obj.BackgroundStyle = 1 : obj.BorderStyle = 0 : obj.BorderWidth = 1 : obj.BorderColor = RGB(71, 85, 105)
obj.Value = "ALTERNAR RETORNO (SIM)" : obj.TextFont.Size = 10
obj.TextColor = RGB(226, 232, 240) : obj.TextAlignment = 1 : obj.VertTextAlignment = 1
obj.BackgroundColor = RGB(30, 41, 59)
Set obj = Screen.AddObject("DrawString", True, "InfoEstado")
obj.X = 32 * kx : obj.Y = 496 * ky : obj.Width = 512 * kx : obj.Height = 18 * ky
obj.BackgroundStyle = 0 : obj.BorderStyle = 5
obj.Value = "ESTADO: 0=PARADA  1=PARTINDO  2=MARCHA  3=FALHA"
obj.TextFont.Size = 10 : obj.TextColor = RGB(148, 163, 184)
Set obj = Screen.AddObject("DrawString", True, "InfoComandos")
obj.X = 32 * kx : obj.Y = 522 * ky : obj.Width = 512 * kx : obj.Height = 34 * ky
obj.BackgroundStyle = 0 : obj.BorderStyle = 5 : obj.WordWrap = True
obj.Value = "LIGAR e RESET em duas etapas: o primeiro clique libera ou solicita, o segundo confirma. PARAR e prioritaria no ST."
obj.TextFont.Size = 9 : obj.TextColor = RGB(148, 163, 184)
Set obj = Screen.AddObject("DrawString", True, "InfoMapa")
obj.X = 32 * kx : obj.Y = 562 * ky : obj.Width = 512 * kx : obj.Height = 54 * ky
obj.BackgroundStyle = 0 : obj.BorderStyle = 5 : obj.WordWrap = True
obj.Value = "Mapa Modbus: coils 0-6 = CmdLigar, CmdParar, Permissivo, Retorno, Ligada, Falha, Reset; hr0 = EstadoCodigo. Permissivo e Retorno sao entradas sinteticas deste simulador."
obj.TextFont.Size = 9 : obj.TextColor = RGB(148, 163, 184)
' Painel do tanque
Set obj = Screen.AddObject("DrawRect", True, "PainelTanque")
obj.X = 592 * kx : obj.Y = 72 * ky : obj.Width = 672 * kx : obj.Height = 560 * ky
obj.FillStyle = 11 : obj.BackgroundColor = RGB(17, 27, 46)
obj.BorderStyle = 0 : obj.BorderWidth = 1 : obj.BorderColor = RGB(42, 60, 90)
Set obj = Screen.AddObject("DrawString", True, "TituloTanque")
obj.X = 608 * kx : obj.Y = 84 * ky : obj.Width = 420 * kx : obj.Height = 22 * ky
obj.BackgroundStyle = 0 : obj.BorderStyle = 5
obj.Value = "TANQUE 01 - CE-02 - NIVEL, PID E ALARMES"
obj.TextFont.Size = 12 : obj.TextFont.Bold = True : obj.TextColor = RGB(56, 189, 248)
Set obj = Screen.AddObject("DrawString", True, "ModoBadge")
obj.X = 1100 * kx : obj.Y = 84 * ky : obj.Width = 148 * kx : obj.Height = 28 * ky
obj.BackgroundStyle = 1 : obj.BorderStyle = 0 : obj.BorderWidth = 1 : obj.BorderColor = RGB(71, 85, 105)
obj.TextFont.Size = 12 : obj.TextFont.Bold = True : obj.TextColor = RGB(255, 255, 255)
obj.TextAlignment = 1 : obj.VertTextAlignment = 1
Set lnk = obj.Links.CreateLink("Value", "Driver1.ModoAuto.Value", 3)
lnk.OnValue = "AUTO" : lnk.OffValue = "MANUAL"
Set lnk = obj.Links.CreateLink("BackgroundColor", "Driver1.ModoAuto.Value", 3)
lnk.OnValue = RGB(3, 105, 161) : lnk.OffValue = RGB(51, 65, 85)
' Tanque: contorno, preenchimento PV e marcador de SP
Set obj = Screen.AddObject("DrawTank", True, "TanqueContorno")
obj.X = 620 * kx : obj.Y = 130 * ky : obj.Width = 130 * kx : obj.Height = 380 * ky
obj.FillStyle = 11 : obj.BackgroundColor = RGB(15, 23, 42)
obj.BorderStyle = 0 : obj.BorderWidth = 2 : obj.BorderColor = RGB(148, 163, 184)
Set obj = Screen.AddObject("DrawRect", True, "TanquePV")
obj.X = 625 * kx : obj.Y = 135 * ky : obj.Width = 120 * kx : obj.Height = 370 * ky
obj.FillStyle = 0 : obj.BackgroundStyle = 1
obj.BackgroundColor = RGB(15, 23, 42) : obj.ForegroundColor = RGB(56, 189, 248)
obj.BorderStyle = 5 : obj.VerticalFillStyle = 0 : obj.VerticalPercentFill = 0
obj.Links.CreateLink "VerticalPercentFill", "Driver1.NivelPV.Value", 0
Set obj = Screen.AddObject("DrawRect", True, "MarcadorSP")
obj.X = 610 * kx : obj.Y = 503 * ky : obj.Width = 150 * kx : obj.Height = 4 * ky
obj.FillStyle = 11 : obj.BackgroundColor = RGB(245, 158, 11) : obj.BorderStyle = 5
Set lnk = obj.Links.CreateLink("Y", "Driver1.NivelSP.Value", 2)
lnk.SrcLoValue = 0 : lnk.SrcHiValue = 100
lnk.DstLoValue = 503 * ky : lnk.DstHiValue = 133 * ky
Dim escalas, ey
escalas = Array("100", "90 HH", "80 H", "20 L", "10 LL", "0")
ey = Array(130, 165, 202, 424, 461, 498)
For i = 0 To 5
 Set obj = Screen.AddObject("DrawString", True, "Escala" & i)
 obj.X = 760 * kx : obj.Y = ey(i) * ky : obj.Width = 70 * kx : obj.Height = 16 * ky
 obj.BackgroundStyle = 0 : obj.BorderStyle = 5
 obj.Value = escalas(i) : obj.TextFont.Size = 9 : obj.TextColor = RGB(148, 163, 184)
Next
' Displays numericos
Set obj = Screen.AddObject("DrawString", True, "RotuloPV")
obj.X = 850 * kx : obj.Y = 140 * ky : obj.Width = 180 * kx : obj.Height = 18 * ky
obj.BackgroundStyle = 0 : obj.BorderStyle = 5
obj.Value = "PV - NIVEL %" : obj.TextFont.Size = 10 : obj.TextColor = RGB(148, 163, 184)
Set obj = Screen.AddObject("DrawString", True, "ValorPV")
obj.X = 850 * kx : obj.Y = 160 * ky : obj.Width = 180 * kx : obj.Height = 40 * ky
obj.BackgroundStyle = 0 : obj.BorderStyle = 5
obj.TextFont.Size = 26 : obj.TextFont.Bold = True : obj.TextColor = RGB(56, 189, 248)
obj.Format = "0.0" : obj.Links.CreateLink "Value", "Driver1.NivelPV.Value", 0
Set obj = Screen.AddObject("DrawString", True, "RotuloSP")
obj.X = 1050 * kx : obj.Y = 140 * ky : obj.Width = 180 * kx : obj.Height = 18 * ky
obj.BackgroundStyle = 0 : obj.BorderStyle = 5
obj.Value = "SP - SETPOINT %" : obj.TextFont.Size = 10 : obj.TextColor = RGB(148, 163, 184)
Set obj = Screen.AddObject("DrawString", True, "ValorSP")
obj.X = 1050 * kx : obj.Y = 160 * ky : obj.Width = 180 * kx : obj.Height = 40 * ky
obj.BackgroundStyle = 0 : obj.BorderStyle = 5
obj.TextFont.Size = 26 : obj.TextFont.Bold = True : obj.TextColor = RGB(245, 158, 11)
obj.Format = "0.0" : obj.Links.CreateLink "Value", "Driver1.NivelSP.Value", 0
Set obj = Screen.AddObject("DrawString", True, "RotuloMV")
obj.X = 850 * kx : obj.Y = 220 * ky : obj.Width = 180 * kx : obj.Height = 18 * ky
obj.BackgroundStyle = 0 : obj.BorderStyle = 5
obj.Value = "MV - VALVULA %" : obj.TextFont.Size = 10 : obj.TextColor = RGB(148, 163, 184)
Set obj = Screen.AddObject("DrawString", True, "ValorMV")
obj.X = 850 * kx : obj.Y = 240 * ky : obj.Width = 180 * kx : obj.Height = 36 * ky
obj.BackgroundStyle = 0 : obj.BorderStyle = 5
obj.TextFont.Size = 22 : obj.TextFont.Bold = True : obj.TextColor = RGB(34, 197, 94)
obj.Format = "0.0" : obj.Links.CreateLink "Value", "Driver1.ValvulaMV.Value", 0
Set obj = Screen.AddObject("DrawString", True, "RotuloKp")
obj.X = 1050 * kx : obj.Y = 220 * ky : obj.Width = 90 * kx : obj.Height = 18 * ky
obj.BackgroundStyle = 0 : obj.BorderStyle = 5
obj.Value = "KP" : obj.TextFont.Size = 10 : obj.TextColor = RGB(148, 163, 184)
Set obj = Screen.AddObject("DrawString", True, "ValorKp")
obj.X = 1050 * kx : obj.Y = 240 * ky : obj.Width = 90 * kx : obj.Height = 30 * ky
obj.BackgroundStyle = 0 : obj.BorderStyle = 5
obj.TextFont.Size = 16 : obj.TextColor = RGB(226, 232, 240)
obj.Format = "0.00" : obj.Links.CreateLink "Value", "Driver1.Kp.Value", 0
Set obj = Screen.AddObject("DrawString", True, "RotuloKi")
obj.X = 1150 * kx : obj.Y = 220 * ky : obj.Width = 90 * kx : obj.Height = 18 * ky
obj.BackgroundStyle = 0 : obj.BorderStyle = 5
obj.Value = "KI" : obj.TextFont.Size = 10 : obj.TextColor = RGB(148, 163, 184)
Set obj = Screen.AddObject("DrawString", True, "ValorKi")
obj.X = 1150 * kx : obj.Y = 240 * ky : obj.Width = 90 * kx : obj.Height = 30 * ky
obj.BackgroundStyle = 0 : obj.BorderStyle = 5
obj.TextFont.Size = 16 : obj.TextColor = RGB(226, 232, 240)
obj.Format = "0.00" : obj.Links.CreateLink "Value", "Driver1.Ki.Value", 0
' Badges de alarme HH/H/L/LL (bits do AlarmeWord vindo do DFB no CE)
Dim alarmes, acores, athresh
alarmes = Array("AlarmeHH", "AlarmeH", "AlarmeL", "AlarmeLL")
acores = Array(RGB(239, 68, 68), RGB(249, 115, 22), RGB(234, 179, 8), RGB(59, 130, 246))
athresh = Array(">= 90", ">= 80", "<= 20", "<= 10")
For i = 0 To 3
 bx = 850 + i * 100
 Set obj = Screen.AddObject("DrawString", True, "Badge" & alarmes(i))
 obj.X = bx * kx : obj.Y = 300 * ky : obj.Width = 90 * kx : obj.Height = 30 * ky
 obj.BackgroundStyle = 1 : obj.BorderStyle = 0 : obj.BorderWidth = 1 : obj.BorderColor = RGB(71, 85, 105)
 obj.Value = Mid(alarmes(i), 7) : obj.TextFont.Size = 15 : obj.TextFont.Bold = True
 obj.TextColor = RGB(255, 255, 255) : obj.TextAlignment = 1 : obj.VertTextAlignment = 1
 Set lnk = obj.Links.CreateLink("BackgroundColor", "Driver1." & alarmes(i) & ".Value", 3)
 lnk.OnValue = acores(i) : lnk.OffValue = RGB(30, 41, 59)
 Set obj = Screen.AddObject("DrawString", True, "Limiar" & alarmes(i))
 obj.X = bx * kx : obj.Y = 332 * ky : obj.Width = 90 * kx : obj.Height = 16 * ky
 obj.BackgroundStyle = 0 : obj.BorderStyle = 5
 obj.Value = athresh(i) : obj.TextFont.Size = 9 : obj.TextColor = RGB(148, 163, 184) : obj.TextAlignment = 1
Next
Set obj = Screen.AddObject("DrawString", True, "RotuloAlarmeWord")
obj.X = 850 * kx : obj.Y = 360 * ky : obj.Width = 120 * kx : obj.Height = 20 * ky
obj.BackgroundStyle = 0 : obj.BorderStyle = 5
obj.Value = "AlarmeWord" : obj.TextFont.Size = 10 : obj.TextColor = RGB(148, 163, 184)
Set obj = Screen.AddObject("DrawString", True, "ValorAlarmeWord")
obj.X = 970 * kx : obj.Y = 360 * ky : obj.Width = 80 * kx : obj.Height = 20 * ky
obj.BackgroundStyle = 0 : obj.BorderStyle = 5
obj.TextFont.Size = 12 : obj.TextColor = RGB(226, 232, 240)
obj.Links.CreateLink "Value", "Driver1.AlarmeWord.Value", 0
Set obj = Screen.AddObject("DrawString", True, "NotaAlarmes")
obj.X = 850 * kx : obj.Y = 384 * ky : obj.Width = 390 * kx : obj.Height = 30 * ky
obj.BackgroundStyle = 0 : obj.BorderStyle = 5 : obj.WordWrap = True
obj.Value = "Alarmes calculados pelo DFB no CE (histerese de 2 p.p.). Badges leem bits de hr10."
obj.TextFont.Size = 9 : obj.TextColor = RGB(148, 163, 184)
' Barra horizontal de MV
Set obj = Screen.AddObject("DrawRect", True, "BarraMV")
obj.X = 620 * kx : obj.Y = 522 * ky : obj.Width = 420 * kx : obj.Height = 14 * ky
obj.FillStyle = 0 : obj.BackgroundStyle = 1
obj.BackgroundColor = RGB(15, 23, 42) : obj.ForegroundColor = RGB(34, 197, 94)
obj.BorderStyle = 0 : obj.BorderWidth = 1 : obj.BorderColor = RGB(71, 85, 105)
obj.HorizontalPercentFill = 0
obj.Links.CreateLink "HorizontalPercentFill", "Driver1.ValvulaMV.Value", 0
Set obj = Screen.AddObject("DrawString", True, "RotuloBarraMV")
obj.X = 620 * kx : obj.Y = 540 * ky : obj.Width = 420 * kx : obj.Height = 16 * ky
obj.BackgroundStyle = 0 : obj.BorderStyle = 5
obj.Value = "MV % - SAIDA MANIPULADA (ESCRITA SOMENTE EM MANUAL)"
obj.TextFont.Size = 9 : obj.TextColor = RGB(148, 163, 184)
' Botoes do tanque
Set obj = Screen.AddObject("DrawString", True, "BtnModo")
obj.X = 608 * kx : obj.Y = 560 * ky : obj.Width = 190 * kx : obj.Height = 44 * ky
obj.BackgroundStyle = 1 : obj.BorderStyle = 0 : obj.BorderWidth = 1 : obj.BorderColor = RGB(56, 189, 248)
obj.Value = "AUTO / MANUAL" : obj.TextFont.Size = 13 : obj.TextFont.Bold = True
obj.TextColor = RGB(255, 255, 255) : obj.TextAlignment = 1 : obj.VertTextAlignment = 1
obj.BackgroundColor = RGB(3, 105, 161)
Set obj = Screen.AddObject("DrawString", True, "BtnSPMenos")
obj.X = 814 * kx : obj.Y = 560 * ky : obj.Width = 95 * kx : obj.Height = 44 * ky
obj.BackgroundStyle = 1 : obj.BorderStyle = 0 : obj.BorderWidth = 1 : obj.BorderColor = RGB(245, 158, 11)
obj.Value = "SP -" : obj.TextFont.Size = 14 : obj.TextFont.Bold = True
obj.TextColor = RGB(255, 255, 255) : obj.TextAlignment = 1 : obj.VertTextAlignment = 1
obj.BackgroundColor = RGB(30, 41, 59)
Set obj = Screen.AddObject("DrawString", True, "BtnSPMais")
obj.X = 925 * kx : obj.Y = 560 * ky : obj.Width = 95 * kx : obj.Height = 44 * ky
obj.BackgroundStyle = 1 : obj.BorderStyle = 0 : obj.BorderWidth = 1 : obj.BorderColor = RGB(245, 158, 11)
obj.Value = "SP +" : obj.TextFont.Size = 14 : obj.TextFont.Bold = True
obj.TextColor = RGB(255, 255, 255) : obj.TextAlignment = 1 : obj.VertTextAlignment = 1
obj.BackgroundColor = RGB(30, 41, 59)
Set obj = Screen.AddObject("DrawString", True, "BtnMVMenos")
obj.X = 1036 * kx : obj.Y = 560 * ky : obj.Width = 95 * kx : obj.Height = 44 * ky
obj.BackgroundStyle = 1 : obj.BorderStyle = 0 : obj.BorderWidth = 1 : obj.BorderColor = RGB(34, 197, 94)
obj.Value = "MV -" : obj.TextFont.Size = 14 : obj.TextFont.Bold = True
obj.TextColor = RGB(255, 255, 255) : obj.TextAlignment = 1 : obj.VertTextAlignment = 1
obj.BackgroundColor = RGB(30, 41, 59)
Set obj = Screen.AddObject("DrawString", True, "BtnMVMais")
obj.X = 1147 * kx : obj.Y = 560 * ky : obj.Width = 95 * kx : obj.Height = 44 * ky
obj.BackgroundStyle = 1 : obj.BorderStyle = 0 : obj.BorderWidth = 1 : obj.BorderColor = RGB(34, 197, 94)
obj.Value = "MV +" : obj.TextFont.Size = 14 : obj.TextFont.Bold = True
obj.TextColor = RGB(255, 255, 255) : obj.TextAlignment = 1 : obj.VertTextAlignment = 1
obj.BackgroundColor = RGB(30, 41, 59)
Set obj = Screen.AddObject("DrawString", True, "NotaManual")
obj.X = 608 * kx : obj.Y = 610 * ky : obj.Width = 640 * kx : obj.Height = 16 * ky
obj.BackgroundStyle = 0 : obj.BorderStyle = 5
obj.Value = "SP: passo de 5%. MV: passo de 5%, bloqueada em AUTO. Transicao sem salto usa a ultima MV."
obj.TextFont.Size = 9 : obj.TextColor = RGB(148, 163, 184)
' Rodape: mensagens e legenda
Set obj = Screen.AddObject("DrawRect", True, "BarraMensagem")
obj.X = 16 * kx : obj.Y = 648 * ky : obj.Width = 1248 * kx : obj.Height = 44 * ky
obj.FillStyle = 11 : obj.BackgroundColor = RGB(15, 23, 42)
obj.BorderStyle = 0 : obj.BorderWidth = 1 : obj.BorderColor = RGB(42, 60, 90)
Set obj = Screen.AddObject("DrawString", True, "Mensagem")
obj.X = 28 * kx : obj.Y = 658 * ky : obj.Width = 1224 * kx : obj.Height = 26 * ky
obj.BackgroundStyle = 0 : obj.BorderStyle = 5
obj.Value = "Aguardando leituras. Nenhum comando escrito na abertura."
obj.TextFont.Size = 13 : obj.TextColor = RGB(245, 158, 11)
Set obj = Screen.AddObject("DrawString", True, "Legenda1")
obj.X = 16 * kx : obj.Y = 704 * ky : obj.Width = 1248 * kx : obj.Height = 18 * ky
obj.BackgroundStyle = 0 : obj.BorderStyle = 5
obj.Value = "Escritas somente no simulador 127.0.0.1:502 - REAL low-word-first (hrN.f.b2) - ReadRetries=0 WriteRetries=0 - Estados e nivel vem do CLP simulado."
obj.TextFont.Size = 9 : obj.TextColor = RGB(148, 163, 184)
Set obj = Screen.AddObject("DrawString", True, "Legenda2")
obj.X = 16 * kx : obj.Y = 724 * ky : obj.Width = 1248 * kx : obj.Height = 18 * ky
obj.BackgroundStyle = 0 : obj.BorderStyle = 5
obj.Value = "Aliases Driver1: 15 tags canonicas + 4 bits de alarme (hr10/1..4). O YAML canonico continua a referencia dos enderecos."
obj.TextFont.Size = 9 : obj.TextColor = RGB(148, 163, 184)
End Sub
