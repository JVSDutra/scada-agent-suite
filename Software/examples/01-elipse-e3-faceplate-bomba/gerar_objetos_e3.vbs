' =====================================================================
' gerar_objetos_e3.vbs - Gerador de Objetos Faceplate (E3Studio / E3Viewer)
' Exemplo 01 - Bomba 01: criacao de objetos via Screen.AddObject
' Regra: roda dentro do contexto do E3 (E3Studio/E3Viewer); executores
'        externos nao devem ser usados para isso.
' Encoding: CP1252 (convenção do .gitattributes do draft-scada-agent-suite)
' =====================================================================
Option Explicit

Public Sub CriarObjetoFaceplate(ByVal nome, ByVal tagPath, ByVal rotulo)
    Dim obj
    Set obj = Screen.AddObject(nome, "Faceplate", tagPath)
    obj.Rotulo = rotulo
    obj.Interacao = "Comando"
    obj.Qualidade = "Boa"
End Sub

Public Sub GerarObjetosBomba01()
    Call CriarObjetoFaceplate("XcBomba_CmdLigar", "Bomba01.CmdLigar", "Ligar")
    Call CriarObjetoFaceplate("XcBomba_CmdParar", "Bomba01.CmdParar", "Parar")
    Call CriarObjetoFaceplate("XcBomba_FalhaRetorno", "Bomba01.FalhaRetorno", "Falha")
End Sub
