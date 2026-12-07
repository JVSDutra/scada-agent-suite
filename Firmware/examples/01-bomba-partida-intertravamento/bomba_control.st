(* Corpo de seção ST CE. Criar as variáveis na tabela do projeto:
   Bomba01_CmdLigar EBOOL %M0; Bomba01_CmdParar EBOOL %M1;
   Bomba01_PermissivoNivel EBOOL %M2; Bomba01_RetornoMarcha EBOOL %M3;
   Bomba01_Ligada EBOOL %M4 := FALSE; Bomba01_FalhaRetorno EBOOL %M5 := FALSE;
   Bomba01_CmdReset EBOOL %M6; Bomba01_EstadoCodigo INT %MW0 := 0.
   Internas NÃO localizadas, NÃO retentivas:
   Bomba01_StartAnterior BOOL := TRUE; Bomba01_ResetAnterior BOOL := TRUE;
   Bomba01_BordaStart BOOL; Bomba01_BordaReset BOOL;
   Bomba01_TimerRetorno TON.
   MAST periódica 100 ms. Na partida a frio/quente, reinicializar estados
   conforme README; comandos mantidos em TRUE não podem gerar partida.
*)

IF %S0 OR %S1 THEN
    Bomba01_Ligada := FALSE;
    Bomba01_StartAnterior := TRUE;
    Bomba01_ResetAnterior := TRUE;
END_IF;

Bomba01_BordaStart := Bomba01_CmdLigar AND NOT Bomba01_StartAnterior;
Bomba01_BordaReset := Bomba01_CmdReset AND NOT Bomba01_ResetAnterior;
Bomba01_StartAnterior := Bomba01_CmdLigar;
Bomba01_ResetAnterior := Bomba01_CmdReset;

(* Reset requer comando de partida solto e retorno fisico desligado.
   Nunca aceita reset e partida no mesmo scan. A falha fica travada. *)
IF Bomba01_BordaReset AND NOT Bomba01_CmdLigar
   AND NOT Bomba01_RetornoMarcha THEN
    Bomba01_FalhaRetorno := FALSE;
    Bomba01_Ligada := FALSE;
END_IF;

(* Parada e permissivo sempre dominam a partida. *)
IF Bomba01_CmdParar OR NOT Bomba01_PermissivoNivel
   OR Bomba01_FalhaRetorno THEN
    Bomba01_Ligada := FALSE;
ELSIF Bomba01_BordaStart AND NOT Bomba01_CmdReset THEN
    Bomba01_Ligada := TRUE;
END_IF;

(* Mesma supervisao para ausencia inicial e perda de retorno em marcha.
   Divergencia continua por 3 s trava a falha e desliga a saida. *)
Bomba01_TimerRetorno(IN := Bomba01_Ligada AND NOT Bomba01_RetornoMarcha,
                     PT := T#3s);
IF Bomba01_TimerRetorno.Q THEN
    Bomba01_FalhaRetorno := TRUE;
    Bomba01_Ligada := FALSE;
END_IF;

IF Bomba01_FalhaRetorno THEN
    Bomba01_EstadoCodigo := 3;
ELSIF NOT Bomba01_Ligada THEN
    Bomba01_EstadoCodigo := 0;
ELSIF Bomba01_RetornoMarcha THEN
    Bomba01_EstadoCodigo := 2;
ELSE
    Bomba01_EstadoCodigo := 1;
END_IF;
