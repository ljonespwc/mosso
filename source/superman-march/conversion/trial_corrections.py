"""Explicit source-backed repairs; final export carries printed-source ledger."""
import re

def correct(part, bar, s):
    if part=='vln1' and bar==13:s=s.replace("<;s'<\"-", "<;s'<.-",1)
    if part=='vln2' and bar==13:s=s.replace("<;p'<\"/", "<;p'<;/",1)
    if part=='vln1' and bar==37:
        assert s.endswith('n+')
        s=s[:-2]+"n'+"
    if bar==57 and part in ['vln1','vln2','fl1','fl2','picc','ob1','ob2','cl1','cl2']:
        # Printed opening beam contains twelve sixteenths. Braille beamed
        # shorthand writes later sixteenths as eighth symbols; spell them out.
        stop=s.index('.8')
        head=s[:stop]
        s=head.translate(str.maketrans('defghij','yz&=(!)'))+s[stop:]
    if part=='vln1' and bar==88:
        assert 'def=z&=(' in s
        s=s.replace('def=z&=(', 'def=yz&=(')
    if part in ['vla1','vla2'] and bar==81:
        s=s.replace("u'\"", "u'").replace("7div' a#c>", '')
        s=s.replace(' ', '')
    if part=='vla2' and bar==28:
        s=s.replace("1v' a#c>", '')
    if part=='vla2' and bar==55:s=s.replace("<'?", "<?")
    if part=='glk' and bar==12:
        assert s.endswith('xvx')
        s=s[:-2]+"u'"
    if part=='glk' and bar==45:
        assert s.startswith("u'vu")
        s=s.replace("u'vu", "u'vx",1)
    if part=='glk' and bar==64:s='m '+s
    if part=='db2' and bar==37:s=s.replace('^]77','^]x77')
    if part=='tpt2' and bar==5:
        assert s.endswith('@')
        s=s[:-1]
    if part=='tbn2' and bar==120:s=s.replace('9lunga','')
    if part=='sdr' and bar==58:
        assert s.startswith("v'u'")
        s=s[2:]
    if part=='sdr' and bar==63:s=s.replace('.8?d',".8?'d",1)
    if part=='sdr' and bar==103:s=s.replace("?'7ddd","?'77ddd")
    if part=='hp' and bar==100:s=s.replace('\".', '.')
    # Independent PDF audit: missing final dotted-quarter pulse in BRF19.
    if bar==19:
        suffix={'picc':'.fxx','fl1':';fxx','fl2':'.fxx','ob1':'.fxx','ob2':'.exx','cl1':'.gxx','cl2':'.fxx','trgl':'.jxx','pno':';fxx'}
        if part in suffix and not(part=='pno' and s.endswith('exx')):s+=suffix[part]
    return s.strip()
