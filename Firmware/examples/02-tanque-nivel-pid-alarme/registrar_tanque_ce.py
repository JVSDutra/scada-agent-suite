"""Ensaio real de PID no CE; a planta de nivel e sintetica, executada em Python."""
from pathlib import Path
import struct,json,csv,time,subprocess,sys
from pymodbus.client import ModbusTcpClient
import argparse
parser=argparse.ArgumentParser(description='Testa o DFB carregado no simulador CE local e registra planta sintetica.')
parser.add_argument('--saida',type=Path,required=True)
parser.add_argument('--captura-ps1',type=Path)
parser.add_argument('--duracao',type=float,default=180)
args=parser.parse_args()
if args.duracao < 180 or args.duracao > 600: parser.error('--duracao deve estar entre 180 e 600 s')
out=args.saida.resolve();out.mkdir(parents=True,exist_ok=True)
client=ModbusTcpClient('127.0.0.1',port=502,timeout=2,retries=0)
if not client.connect():
 client.close()
 raise ConnectionError('Simulador indisponivel')
rows=[];checks=[];start=time.monotonic()
def checked(r):
 if r.isError():raise RuntimeError(str(r))
 return r
def real(addr,value=None):
 if value is not None:
  if addr not in (100,102,104,106,108):raise ValueError('Fora da allowlist de simulacao')
  low,high=struct.unpack('<HH',struct.pack('<f',value));checked(client.write_registers(addr,[low,high],device_id=1));return value
 w=checked(client.read_holding_registers(addr,count=2,device_id=1)).registers
 return struct.unpack('<f',struct.pack('<HH',*w))[0]
def auto(value):checked(client.write_coil(20,value,device_id=1))
def record(name,shot=True):
 row={'fase':name,'segundos':round(time.monotonic()-start,3),'PV':real(100),'SP':real(102),'MV':real(104),'Auto':int(checked(client.read_coils(20,count=1,device_id=1)).bits[0]),'AlarmeWord':checked(client.read_holding_registers(10,count=1,device_id=1)).registers[0]}
 rows.append(row)
 if shot:
  print(json.dumps(row),flush=True)
  if args.captura_ps1: subprocess.run(['powershell','-NoProfile','-ExecutionPolicy','Bypass','-File',str(args.captura_ps1.resolve()),'-Path',str(out/(name+'.png'))],capture_output=True,check=True)
 return row
def expect(name,condition):
 checks.append({'verificacao':name,'passou':bool(condition)})
 if not condition:raise AssertionError(name)
try:
 # Manual e transicao sem salto em erro zero.
 auto(False);real(100,50);real(102,50);real(106,2);real(108,.1);real(104,35);time.sleep(.5)
 r=record('60_manual_35');expect('manual segue MV35',abs(r['MV']-35)<.01)
 auto(True);time.sleep(.3);r=record('61_auto_sem_salto');expect('manual-auto erro zero sem salto',abs(r['MV']-35)<.01)
 # Saturacao superior e recuperacao via tracking manual conhecido.
 real(100,0);real(102,100);time.sleep(4);r=record('62_saturacao_superior');expect('MV limitada superiormente',abs(r['MV']-100)<.01)
 real(100,50);real(102,50);time.sleep(.4);r=record('82_recuperacao_superior');expect('anti-windup superior recupera MV35',abs(r['MV']-35)<.1)
 auto(False);real(100,50);real(102,50);real(104,50);time.sleep(.4);auto(True);real(100,100);real(102,0);time.sleep(4);r=record('63_saturacao_inferior');expect('MV limitada inferiormente',abs(r['MV'])<.01)
 real(100,50);real(102,50);time.sleep(.4);r=record('83_recuperacao_inferior');expect('anti-windup inferior recupera MV50',abs(r['MV']-50)<.1)
 # Histereses completas em manual, sem reconhecimento de alarmes.
 auto(False);real(104,0)
 for index,(pv,expected) in enumerate([(50,0),(90,3),(89,3),(88,2),(79,2),(78,0),(10,12),(11,12),(12,4),(21,4),(22,0)]):
  real(100,pv);time.sleep(.3);r=record(f'{64+index:02d}_alarme_pv_{pv}');expect(f'alarme PV{pv} word{expected}',r['AlarmeWord']==expected)
 # Planta de bancada em Python; PID executado pelo DFB no CE.
 auto(False);real(100,20);real(102,60);real(104,40);time.sleep(.4);auto(True)
 pv=20.;previous=time.monotonic();end=previous+args.duracao;next_report=previous
 while time.monotonic()<end:
  now=time.monotonic();dt=now-previous;previous=now
  mv=real(104);pv=min(100,max(0,pv+dt*(.12*mv-.08*pv)));real(100,pv)
  r=record('planta_ce',False)
  if now>=next_report:
   print('PLANTA',json.dumps(r),flush=True);next_report=now+20
  time.sleep(.1)
 r=record('80_convergencia_pid_ce');expect('PV converge para SP60',abs(r['PV']-60)<.5);expect('MV converge para40',abs(r['MV']-40)<.5);expect('sem alarmes no equilibrio',r['AlarmeWord']==0)
 auto(False);real(104,0);time.sleep(.3);record('81_manual_saida_zero')
finally:
 try:auto(False);real(104,0)
 finally:client.close()
 (out/'tanque_ce_verificacoes.json').write_text(json.dumps(checks,indent=2),encoding='utf-8')
 (out/'tanque_ce_amostras.json').write_text(json.dumps(rows,indent=2),encoding='utf-8')
 if rows:
  with (out/'tanque_ce_amostras.csv').open('w',newline='',encoding='utf-8') as f:
   w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
print('PASSOU',len(checks),'verificacoes reais no DFB CE',flush=True)
