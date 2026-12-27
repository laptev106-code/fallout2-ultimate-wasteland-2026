"""Guard the installed game mod's script (SSL source absent).
No process or DLL edits. One branch inside gl_invenfilter.int; preserved addresses.
"""
from common import *
def patch_filter(b):
    if sha(b)!='d13fad6b840928d9b009f50a404ea458da8e9a07fc95524f02aa184d7b4933a5':
        raise ValueError('Different InventoryFilter; do not apply.')
    # Big-endian Fallout INT primitives; reuse the original modal test and VM ABI.
    push=lambda n:struct.pack('>HI',0xc001,n)
    jump=lambda n:push(n)+bytes.fromhex('8004')
    assert b[0x55d6:0x55de]==push(0x55ec)+bytes.fromhex('800d')
    assert b[0x55de:0x55ee]==push(0)+push(72)+bytes.fromhex('8005801a')
    assert b[0x560e:0x561e]==push(0)+push(75)+bytes.fromhex('8005801a')
    modal=b[0x564a:0x565c]
    assert modal==bytes.fromhex('81af')+push(0x100000)+bytes.fromhex('8040')+push(0)+bytes.fromhex('8033')
    # Only reached on key down AND (mode & INTFACELOOT).
    # If (mode & COUNTERWIN) != 0, skip press call and continue ordinary release check.
    guard=push(0x55ee)+modal+bytes.fromhex('802f')+b[0x55d6:0x55de]+jump(0x55de)
    result=b[:0x55d6]+jump(len(b))+b[0x55de:]+guard
    assert len(result)==len(b)+42
    return result
if __name__=='__main__':
    out=patch_filter(ipt('gl_invenfilter'))
    (O/'scripts'/'gl_invenfilter.int').write_bytes(out)
    print(len(out),sha(out))
