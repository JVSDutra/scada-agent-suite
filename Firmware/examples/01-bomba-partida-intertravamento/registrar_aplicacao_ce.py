"""Roteiro ao vivo do exemplo da bomba, restrito ao simulador local.

A tabela CE deve estar aberta se --captura-ps1 for usado. Captura a área de
trabalho: confira os PNGs antes de compartilhá-los ou versioná-los.
"""
from pathlib import Path
import json,csv,sys,time,subprocess
repo=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(repo/'Firmware'))
from sim_support import CESimulator
import argparse
parser=argparse.ArgumentParser(description='Registra 15 fases reais no simulador CE local; deixa a bomba parada.')
parser.add_argument('--saida',type=Path,required=True)
parser.add_argument('--captura-ps1',type=Path)
args=parser.parse_args()
out=args.saida.resolve()
out.mkdir(parents=True,exist_ok=True)
io=CESimulator(); rows=[]; start=time.monotonic()
names=['CmdLigar','CmdParar','PermissivoNivel','RetornoMarcha','Ligada','FalhaRetorno','CmdReset']
def step(name,expected,changes=None,delay=0.3):
 for address,value in (changes or {}).items():io.coil(address,value)
 time.sleep(delay)
 row={'fase':name,'segundos':round(time.monotonic()-start,2)}
 row.update({n:int(io.coil(i)) for i,n in enumerate(names)})
 row['EstadoCodigo']=io.word(0)
 assert row['EstadoCodigo']==expected,(name,row)
 rows.append(row); print(json.dumps(row),flush=True)
 if args.captura_ps1: subprocess.run(['powershell','-NoProfile','-ExecutionPolicy','Bypass','-File',str(args.captura_ps1.resolve()),'-Path',str(out/(name+'.png'))],check=True,capture_output=True)
try:
 io.coil(0,False);io.coil(1,True);io.coil(2,True);io.coil(3,False);io.coil(6,False);io.scan()
 io.coil(6,True);io.scan();io.coil(6,False);io.coil(1,False)
 step('30_reposo',0)
 step('31_partindo',1,{0:True})
 step('32_em_marcha',2,{3:True})
 step('33_parada_prioritaria',0,{1:True})
 step('34_start_mantido_nao_religa',0,{1:False})
 step('35_permissivo_ausente',0,{0:False,2:False})
 step('36_partida_rejeitada',0,{0:True})
 step('37_permissivo_retorna_nao_religa',0,{2:True})
 io.coil(0,False);io.scan()
 step('38_nova_borda',2,{0:True})
 step('39_perda_retorno',1,{3:False},delay=0.4)
 step('40_timeout_falha_travada',3,delay=3.2)
 step('41_retorno_tardio_nao_limpa',3,{3:True})
 step('42_reset_recusado',3,{6:True})
 io.coil(6,False);io.scan();io.coil(0,False);io.coil(3,False);io.scan()
 step('43_reset_sem_religamento',0,{6:True})
 step('44_parada_final',0,{6:False,1:True})
finally:
 try:io.coil(0,False);io.coil(1,True);io.scan()
 finally:io.close()
 (out/'bomba_fases_reais.json').write_text(json.dumps(rows,indent=2),encoding='utf-8')
 if rows:
  with (out/'bomba_fases_reais.csv').open('w',newline='',encoding='utf-8') as f:
   w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
