"""Track annotation offsets through each local Braille normalization step."""
import re,difflib
from normalize_trial import HALVE
from trial_corrections import correct
class Mapped:
 def __init__(self,s):self.text=s;self.positions=list(range(len(s)))
 def rewrite(self,start,end,new):
  old=self.text[start:end];pos=self.positions[start:end]
  if len(old)==len(new):mapping=pos
  else:
   mapping=[]
   for op,a,b,c,d in difflib.SequenceMatcher(a=old,b=new,autojunk=False).get_opcodes():
    if op=='equal':mapping.extend(pos[a:b])
    elif op=='replace':mapping.extend([pos[min(a+i,b-1)]if b>a else None for i in range(d-c)])
    elif op=='insert':mapping.extend([None]*(d-c))
  self.text=self.text[:start]+new+self.text[end:];self.positions=self.positions[:start]+mapping+self.positions[end:]
 def sub(self,pattern,replacement):
  matches=list(re.finditer(pattern,self.text))
  for m in reversed(matches):self.rewrite(m.start(),m.end(),replacement(m)if callable(replacement)else m.expand(replacement))
  return self
 def replace(self,old,new):return self.sub(re.escape(old),lambda m:new)

def tracked(raw,part,bar):
 original=raw.translate(str.maketrans('`{|}~','@[\\]^')).replace('"\n','').replace('\n','')
 m=Mapped(original)
 m.sub(r'>7[^>]*7','')
 for text in ['>senza mute>','>straight mute>','>tbn4 btbn43 soli>']:m.replace(text,'')
 m.sub(r">div' a#[a-j]>",'').sub(r'>9[a-z]+','').sub(r'>[a-z]+[0-9]+>','').sub(r">(?:[a-z]+|[34])'?",'')
 m.replace(';8','').replace('<l','').sub(r'\^[bl1]+','')
 m.sub(r"([._]>)'?",'').sub(r'[";._@,^](?=[mvux])','').sub(r"([%<*])'(?=[._;\"^,@])",r'\1')
 for text in ['@a','<c','*c',"4v4'"]:m.replace(text,'')
 m.sub(r'"([%<*]+)([.^_;@,\"]?)',lambda x:x[1]+(x[2]or'"')).replace('""','"')
 for text in [';b','^2',';c']:m.replace(text,'')
 # Explicitly preserve both note anchors across removal of the alternation
 # marker and conversion of the printed full values to actual half durations.
 pat=r"([yz&=(!)nopqrst])(['c@]*)\.1([yz&=(!)nopqrst])"
 for x in reversed(list(re.finditer(pat,m.text))):
  new=HALVE[x[1]]+x[2]+HALVE[x[3]]
  mapping=[m.positions[x.start(1)]]+m.positions[x.start(2):x.end(2)]+[m.positions[x.start(3)]]
  m.text=m.text[:x.start()]+new+m.text[x.end():]
  m.positions=m.positions[:x.start()]+mapping+m.positions[x.end():]
 m.sub(r'8(?=[xvmu])','')
 # Keep edit anchors local; inserted printed-source notes have no BRF anchor.
 corrected=correct(part,bar,m.text.strip())
 leading=len(m.text)-len(m.text.lstrip());m.rewrite(0,leading,'')
 trailing=len(m.text.rstrip());m.rewrite(trailing,len(m.text),'')
 if corrected!=m.text:
  for op,a,b,c,d in reversed(difflib.SequenceMatcher(a=m.text,b=corrected,autojunk=False).get_opcodes()):
   if op!='equal':m.rewrite(a,b,corrected[c:d])
 m.sub(r'^[%<*]+(?=\s|#)','');m.sub(r'^\s+','');m.sub(r'^#(?:d4|ab8)','')
 m.replace("<k'",'').replace('<k','')
 m.sub(r'^\s+','').sub(r'\s+$','')
 return original,m
