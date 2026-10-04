"""Read the preserved published reference MIDI for source regression, never playback."""
import struct
from pathlib import Path
def midi(data):
 assert data[:4]==b'MThd';n=struct.unpack('>I',data[4:8])[0];fmt,nt,ppq=struct.unpack('>HHH',data[8:14]);pos=8+n;tracks=[]
 for _ in range(nt):
  assert data[pos:pos+4]==b'MTrk';size=struct.unpack('>I',data[pos+4:pos+8])[0];buf=data[pos+8:pos+8+size];pos+=8+size;i=0;tick=0;running=None;active={};notes=[];name=''
  def var():
   nonlocal i
   v=0
   while True:
    b=buf[i];i+=1;v=(v<<7)|(b&127)
    if b<128:return v
  while i<len(buf):
   tick+=var();status=buf[i]
   if status>=128:i+=1
   else:status=running
   if status==255:
    typ=buf[i];i+=1;ln=var();v=buf[i:i+ln];i+=ln
    if typ==3:name=v.decode(errors='replace')
    continue
   if status in (240,247):ln=var();i+=ln;continue
   running=status;kind=status>>4;channel=status&15;ln=1 if kind in (12,13) else 2;v=buf[i:i+ln];i+=ln
   if kind==9 and v[1]>0:active[(channel,v[0])]=tick
   elif kind==8 or (kind==9 and v[1]==0):
    key=(channel,v[0]);start=active.pop(key,None)
    if start is not None:notes.append((start/ppq,(tick-start)/ppq,v[0]))
  tracks.append({'name':name,'notes':sorted(notes)})
 return tracks
