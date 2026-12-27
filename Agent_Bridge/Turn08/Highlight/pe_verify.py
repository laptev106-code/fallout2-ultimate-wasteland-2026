"""Static PE evidence on both installed sFall DLLs. No game execution or writes outside Turn08/Highlight."""
from build import *
import pefile
assert __debug__
digest='6961040d672712f0df07ac52ae74f1bdea00c6e1eca952c8031a480e01f0bc22'
evidence={
  0x1161bd:('c781cc00000000000000c781d400000000000000','reset argument pointer and local return cursor'),
  0x116255:('83c6ff78258bfec1e707908b038d0c40a120271b108b04888bcb03c750e819ffffff83c78083ee0179e15f5e','reverse hook dispatch'),
  0x11648f:('b913000000e8a7feffff','dispatch key hook 19'),
  0x1164a6:('c781c800000003000000','three callback arguments'),
  0x1164ed:('85c07e073d080100007c0583f8ff75028906','DX ret0 from 1 to 263 or -1'),
  0xcda9:('83f8ff742b','caller checks -1 before delivery'),
  0x1165c9:('b91f000000e86dfdffff','mode-change hook 31'),
  0x1165e1:('c781c800000002000000894104a150a31d10c7410801c0000089410cc74110','two args; previous mode at index 1'),
}
for root in (G,H):
 data=pin(root/'ddraw.dll',digest)
 dll=pefile.PE(data=data,fast_load=True)
 for rva,(hexdata,note) in evidence.items():
  expected=bytes.fromhex(hexdata)
  assert dll.get_data(rva,len(expected))==expected,(hex(rva),note)
 print(root,'8/8 pinned sFall PE checks',digest)
qref=pin(H/'mods/rpu_russian_uncensored.dat/scripts/gl_qol_interface.int','58a76e38daa12f3a9d96189250489ee0b94a156dd7e0b6b24d6f3e54547c84e7')
src=pin(P/'tools/gl_qol_interface.ssl','39b41e773e960be632092451f956bd3ec4c913ef3fe6ab23aab06ee78b5ba6b3')
sourcefile=S/'tools/qol_reference.ssl';outfile=S/'tools/qol_reference.int'
output(sourcefile,src)
qsrc=outfile.read_bytes() if outfile.exists() else compile_as(sourcefile,outfile)
print('SSL-recompiled native QoL reference',len(qsrc),sha(qsrc),'equals HD',qsrc==qref)
live=ea.extract_dat2_file(ea.read_dat2_directory(G/'mods/qa_phase4_input.dat')[r'scripts\gl_qol_interface.int'])
assert sha(live)=='382e4cff9c73b13adc0dd53a1ef0a59e315b4400579ff503fe1c9116e6537399'
assert 'reset_loot_state' in tab(live) and 'reset_loot_state' not in tab(qsrc)
assert not any(op=='SET_SFALL_RETURN' for op,v,nxt in decode((S/'tools/gl_highlighting.int').read_bytes()).values())
print('Gameplay QoL unchanged; never deploy the SSL-recompiled reference over it.')
