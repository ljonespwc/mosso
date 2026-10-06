"""Temporary notation normalization for BMC trials. Raw BRF remains immutable."""
import re
HALVE=dict(zip('yz&=(!)nopqrst?:$]\\[w','nopqrst?:$]\\[wdefghij'))

def normalize(s):
    s=re.sub(r"([._]>)'?", '', s)
    s=re.sub(r'[";._@,^](?=[mvux])', '', s)
    s=re.sub(r"([%<*])'(?=[._;\"^,@])", r'\1', s)
    s=s.replace('@a','').replace('<c','').replace('*c','')
    s=s.replace("4v4'",'')
    # Put accidentals before their octave signs, in BMC's supported order.
    s=re.sub(r'"([%<*]+)([.^_;@,\"]?)',lambda m:m[1]+(m[2]or'"'),s)
    s=s.replace('""','"')
    # These articulations remain in immutable raw source. Trial only.
    s=s.replace(';b','').replace('^2','').replace(';c','')
    # Alternations write the full value for both endpoints. The trial halves
    # values to identify the two pitches. Export must restore original notation.
    pat=r"([yz&=(!)nopqrst])(['c@]*)\.1([yz&=(!)nopqrst])"
    s=re.sub(pat,lambda m:HALVE[m[1]]+m[2]+HALVE[m[3]],s)
    s=re.sub(r'8(?=[xvmu])','',s)
    return s
