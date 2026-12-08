' sync_tags.py gerado - canonicalSha256: 1157d29c2a7c215023fc60bfa4d19f6c49e4d95b8a23761b860a51bc3e5d2591
' Projeto: scada-agent-suite
' NAO EDITAR MANUALMENTE - regenerar via sync_tags.py
Option Explicit

' Template de metadados; nao e importador autonomo de IOTags.
' Requer a sub CreateTag(path, iecType, unit, scale, direction, description)
' definida no script do projeto E3; nao fornecida por este template.
' Configurar ParamDevice/ParamItem separadamente conforme o driver.
Sub ImportCanonicalTags()
  Dim tags(14, 5)
  tags(0,0) = "Bomba01.CmdLigar" : tags(0,1) = "BOOL" : tags(0,2) = "" : tags(0,3) = 1.0 : tags(0,4) = "RW" : tags(0,5) = "Comando de partida da Bomba 01 (pulso/estado)"
  tags(1,0) = "Bomba01.CmdParar" : tags(1,1) = "BOOL" : tags(1,2) = "" : tags(1,3) = 1.0 : tags(1,4) = "RW" : tags(1,5) = "Comando de parada prioritaria da Bomba 01"
  tags(2,0) = "Bomba01.CmdReset" : tags(2,1) = "BOOL" : tags(2,2) = "" : tags(2,3) = 1.0 : tags(2,4) = "RW" : tags(2,5) = "Reset explicito de falha (sem religamento automatico)"
  tags(3,0) = "Bomba01.EstadoCodigo" : tags(3,1) = "INT" : tags(3,2) = "" : tags(3,3) = 1.0 : tags(3,4) = "R" : tags(3,5) = "0=Parada, 1=Partindo, 2=Em Marcha, 3=Falha"
  tags(4,0) = "Bomba01.FalhaRetorno" : tags(4,1) = "BOOL" : tags(4,2) = "" : tags(4,3) = 1.0 : tags(4,4) = "R" : tags(4,5) = "Falha travada por divergencia comando vs retorno"
  tags(5,0) = "Bomba01.Ligada" : tags(5,1) = "BOOL" : tags(5,2) = "" : tags(5,3) = 1.0 : tags(5,4) = "R" : tags(5,5) = "Saida de acionamento da Bomba 01"
  tags(6,0) = "Bomba01.PermissivoNivel" : tags(6,1) = "BOOL" : tags(6,2) = "" : tags(6,3) = 1.0 : tags(6,4) = "R" : tags(6,5) = "Permissivo de nivel minimo no tanque de succao"
  tags(7,0) = "Bomba01.RetornoMarcha" : tags(7,1) = "BOOL" : tags(7,2) = "" : tags(7,3) = 1.0 : tags(7,4) = "R" : tags(7,5) = "Confirmacao fisica de marcha (contator/fluxostato)"
  tags(8,0) = "Tanque01.AlarmeWord" : tags(8,1) = "INT" : tags(8,2) = "" : tags(8,3) = 1.0 : tags(8,4) = "R" : tags(8,5) = "Bitmask de alarmes: bit0=HH, bit1=H, bit2=L, bit3=LL"
  tags(9,0) = "Tanque01.Ki" : tags(9,1) = "REAL" : tags(9,2) = "1/s" : tags(9,3) = 1.0 : tags(9,4) = "RW" : tags(9,5) = "Ganho integral do PID"
  tags(10,0) = "Tanque01.Kp" : tags(10,1) = "REAL" : tags(10,2) = "" : tags(10,3) = 1.0 : tags(10,4) = "RW" : tags(10,5) = "Ganho proporcional do PID"
  tags(11,0) = "Tanque01.ModoAuto" : tags(11,1) = "BOOL" : tags(11,2) = "" : tags(11,3) = 1.0 : tags(11,4) = "RW" : tags(11,5) = "TRUE=Automatico (PID), FALSE=Manual"
  tags(12,0) = "Tanque01.NivelPV" : tags(12,1) = "REAL" : tags(12,2) = "%" : tags(12,3) = 1.0 : tags(12,4) = "R" : tags(12,5) = "Variavel de processo - Nivel do Tanque 01 (0-100%)"
  tags(13,0) = "Tanque01.NivelSP" : tags(13,1) = "REAL" : tags(13,2) = "%" : tags(13,3) = 1.0 : tags(13,4) = "RW" : tags(13,5) = "Setpoint de nivel do Tanque 01 (0-100%)"
  tags(14,0) = "Tanque01.ValvulaMV" : tags(14,1) = "REAL" : tags(14,2) = "%" : tags(14,3) = 1.0 : tags(14,4) = "RW" : tags(14,5) = "Saida manipulada da valvula de controle (0-100%)"
  Dim i
  For i = 0 To 14
    CreateTag tags(i,0), tags(i,1), tags(i,2), tags(i,3), tags(i,4), tags(i,5)
  Next
End Sub
