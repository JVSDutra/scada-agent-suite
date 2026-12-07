(* Especificacao IEC do DFB TANQUE_PID; nao e arquivo de importacao .XDB.
   No editor CE criar interface/internas abaixo e copiar o corpo ST.
   Instancia unica em MAST periodica 100 ms, sem chamada condicional.
   Kp >= 0; Ki [1/s] relativo a Kp; Kd [s] ganho derivativo paralelo.
   Dados finitos e qualidade de sensor validada a montante. *)
FUNCTION_BLOCK TANQUE_PID
VAR_INPUT
    PV : REAL;
    SP : REAL;
    Auto : BOOL;
    Manual : REAL;
    Kp : REAL := 2.0;
    Ki : REAL := 0.1;
    Kd : REAL := 0.0;
END_VAR
VAR_OUTPUT
    MV : REAL := 0.0;
    AlarmeWord : INT := 0;
END_VAR
VAR
    Integral : REAL := 0.0;
    PVAnterior : REAL := 0.0;
    Inicializado : BOOL := FALSE;
    EraAuto : BOOL := FALSE;
    Erro : REAL;
    P : REAL;
    D : REAL;
    Incremento : REAL;
    Bruta : REAL;
    HH : BOOL := FALSE;
    H : BOOL := FALSE;
    L : BOOL := FALSE;
    LL : BOOL := FALSE;
END_VAR

Erro := LIMIT(0.0, SP, 100.0) - PV;
P := MAX(0.0, Kp) * Erro;
D := 0.0;
IF Inicializado THEN
    D := -MAX(0.0, Kd) * (PV - PVAnterior) / 0.1;
END_IF;

IF NOT Auto THEN
    MV := LIMIT(0.0, Manual, 100.0);
    Integral := MV - P - D;
ELSIF NOT EraAuto THEN
    (* Primeiro scan auto mantem a ultima MV, mesmo com SP novo. *)
    Integral := MV - P - D;
ELSE
    Incremento := MAX(0.0, Kp) * MAX(0.0, Ki) * Erro * 0.1;
    Bruta := P + Integral + D;
    (* Integracao condicional: aceita apenas sentido que sai da saturacao. *)
    IF ((Bruta >= 0.0) AND (Bruta <= 100.0))
       OR ((Bruta > 100.0) AND (Incremento < 0.0))
       OR ((Bruta < 0.0) AND (Incremento > 0.0)) THEN
        Integral := Integral + Incremento;
    END_IF;
    MV := LIMIT(0.0, P + Integral + D, 100.0);
END_IF;
EraAuto := Auto;
PVAnterior := PV;
Inicializado := TRUE;

(* Histerese de 2 pontos percentuais; alarmes independentes, nao travados. *)
IF PV >= 90.0 THEN HH := TRUE;
ELSIF PV <= 88.0 THEN HH := FALSE; END_IF;
IF PV >= 80.0 THEN H := TRUE;
ELSIF PV <= 78.0 THEN H := FALSE; END_IF;
IF PV <= 20.0 THEN L := TRUE;
ELSIF PV >= 22.0 THEN L := FALSE; END_IF;
IF PV <= 10.0 THEN LL := TRUE;
ELSIF PV >= 12.0 THEN LL := FALSE; END_IF;

AlarmeWord := 0;
IF HH THEN AlarmeWord := AlarmeWord + 1; END_IF;
IF H THEN AlarmeWord := AlarmeWord + 2; END_IF;
IF L THEN AlarmeWord := AlarmeWord + 4; END_IF;
IF LL THEN AlarmeWord := AlarmeWord + 8; END_IF;
END_FUNCTION_BLOCK

(* Corpo da secao chamadora, separado do DFB:
   Declarar CtrlTanque01 : TANQUE_PID (nao localizado, nao retentivo).
   As variaveis Tanque01_* sao geradas pelo sync, sem symbols.xsy manual.
   No CE ligar MV a uma interna e copiar apos a chamada, para que Manual
   leia a MV do scan anterior ou o comando escrito pelo supervisório.
   Declarar Tanque01_MVInterna : REAL; Tanque01_AlarmeInterno : INT.

CtrlTanque01(PV := Tanque01_NivelPV, SP := Tanque01_NivelSP,
             Auto := Tanque01_ModoAuto, Manual := Tanque01_ValvulaMV,
             Kp := Tanque01_Kp, Ki := Tanque01_Ki, Kd := 0.0,
             MV => Tanque01_MVInterna, AlarmeWord => Tanque01_AlarmeInterno);
Tanque01_ValvulaMV := Tanque01_MVInterna;
Tanque01_AlarmeWord := Tanque01_AlarmeInterno;
*)
