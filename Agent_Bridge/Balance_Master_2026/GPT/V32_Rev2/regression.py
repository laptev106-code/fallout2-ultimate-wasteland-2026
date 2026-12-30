"""Run from master root with py -3.13 -B. No writes or game launch."""
from rev2 import *
import hashlib, json
from rev2 import ROOT
w=by[143]
for s,h,ko_hits in [
 (130,[52,46,33,12,0],[66,59,45,27,15]),
 (160,[57,51,38,18,5],[71,65,54,40,30]),
 (190,[60,55,43,24,14],[74,70,62,53,43]),
 (250,[64,60,50,35,26],[78,75,69,64,55]),
 (300,[66,63,56,43,35],[80,78,75,72,64])]:
 a=snap(w,s)
 ix=[15,23,29,39,49]
 assert a[0,0,ix].tolist()==h and a[2,0,ix].tolist()==ko_hits
assert snap(w,190)[:,0,29].tolist()==[43,46,62]
assert snap(w,130)[:,0,0].tolist()==[18,55,86]
assert snap(w,130)[0,:,49].tolist()==[0,0,5,15,5,35]
assert snap(w,130,blind=True,light=40)[0,0,29]==0
assert snap(w,300,10)[0,0,49]==38
for pid,end in [(350,40),(355,32),(394,21)]:
 assert snap(by[pid],190)[0,0,end-4:end].tolist()==[13,9,5,1]
for item in W:
 assert not snap(item,300,10,legal=False).any()
 assert snap(item,300,10,arm=20).max()<=75
for pid in (143,287):
 for start in range(1,301,25):
  a=final(by[pid],range(start,start+25),range(1,11),[0,15,30,60])
  assert not (np.diff(a[:,:,:,:,0,15:],axis=-1)>0).any()
print('PASS: anchors, states, limits, monotonic scope d16+, S1..300 PE1..10 AC0/15/30/60')
pins=ROOT/'installed.json'
if pins.exists():
 p=json.loads(pins.read_text())
 digest=lambda data:hashlib.sha256(data).hexdigest()
 assert digest((e/'mods/combat_ballistics.dat').read_bytes())==p['dat']
 assert digest(V['scripts/gl_combat_ballistics.int'])==p['int']
 for ext in ['ssl','int']:
  assert digest(Path('standalone_mods/combat_ballistics/scripts/gl_combat_ballistics.'+ext).read_bytes())==p[ext]
 for file in [e.parent/'checksums.json',Path('launcher_nextgen/checksums.json')]:
  assert json.loads(file.read_bytes())['Fallout2_Gameplay/mods/combat_ballistics.dat']['sha256']==p['dat']
 print('PASS: VFS winner, source, INT, DAT, checksums')
