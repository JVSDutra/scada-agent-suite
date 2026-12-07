' =====================================================================
' XcBomba_scripts.vbs - Exportacao de Scripts (E3Studio)
' Exemplo 01 - Bomba 01: partida, intertravamento e falha
' Tags canonicas: Software/sync/tags_canonical.yaml (grupo bomba01)
' Encoding: CP1252 (convenicao do .gitattributes do draft-scada-agent-suite)
' =====================================================================
Option Explicit

Public Function EstadoDescricao(ByVal estadoCodigo)
    Select Case estadoCodigo
        Case 0
            EstadoDescricao = "Parada"
        Case 1
            EstadoDescricao = "Partindo"
        Case 2
            EstadoDescricao = "Em Marcha"
        Case 3
            EstadoDescricao = "Falha"
        Case Else
            EstadoDescricao = "Desconhecido"
    End Select
End Function

Public Function PermissivoOk()
    ' Bomba01.PermissivoNivel (%M2): permissivo de nivel minimo
    PermissivoOk = True
End Function

Public Sub ProcessarComandoLigar()
    If Not PermissivoOk() Then
        ' Rejeicao do CLP: permissivo de nivel abaixo do minimo
        ProcessarRejeicao "Permissivo de nivel insatisfeito"
        Exit Sub
    End If
    ' Comando de partida registrado: Bomba01.CmdLigar (%M0)
End Sub

Public Sub ProcessarComandoParar()
    ' Comando de parada priorizada: Bomba01.CmdParar (%M1)
End Sub

Public Sub ProcessarRetornoMarcha(ByVal retorno)
    ' Retorno de marcha (contator/fluxostato): Bomba01.RetornoMarcha (%M3)
End Sub

Public Sub ProcessarQualidadeRuim(ByVal falhaRetorno)
    ' Falha de retorno (divergencia comando vs retorno): Bomba01.FalhaRetorno (%M5)
End Sub

Public Sub ProcessarReset()
    ' Reset explicito de falha: Bomba01.CmdReset (%M6)
End Sub

Public Sub ProcessarRejeicao(ByVal motivo)
    ' Rejeicao registrada: CLP nao autorizou a partida (permissivo)
End Sub
