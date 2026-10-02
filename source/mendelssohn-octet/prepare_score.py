"""Import the verified opening of Mutopia's Octet finale, not a general LilyPond parser.
Fails on unfamiliar syntax or incomplete bars. Keeps the original source alongside it.
"""
from pathlib import Path
import re, json, xml.etree.ElementTree as E
import verovio
R=Path(__file__).parent/'assets'
PARTS=[('violin1','Violin I','G',2,'violin-1','#ffd477'),('violin2','Violin II','G',2,'violin-2','#ffad65'),('violin3','Violin III','G',2,'violin-1','#ff829f'),('violin4','Violin IV','G',2,'violin-2','#e889f2'),('viola1','Viola I','C',3,'viola','#afa0ff'),('viola2','Viola II','C',3,'viola','#77b9ff'),('cello1','Cello I','F',4,'cello','#66eadb'),('cello2','Cello II','F',4,'cello','#b1eb86')]
BARS=51
score=E.Element('score-partwise',version='4.0')
def el(parent,tag,txt=None,**attrs):
 e=E.SubElement(parent,tag,attrs)
 if txt is not None:e.text=str(txt)
 return e
ident=el(score,'identification');el(ident,'creator','Felix Mendelssohn',type='composer');el(ident,'rights','Alexander Klein / Mutopia Project, CC BY-SA 4.0. Excerpt converted and re-engraved.')
plist=el(score,'part-list')
events=[];rests=[];bar_events=[]
for pi,(file,name,clef,line,portrait,color) in enumerate(PARTS):
 pdef=el(plist,'score-part',id=f'P{pi+1}');el(pdef,'part-name','');instr=el(pdef,'score-instrument',id=f'I{pi+1}');el(instr,'instrument-name',name)
 part=el(score,'part',id=f'P{pi+1}')
 src=(R/'lilypond'/'MendelssohnOctet-lys'/f'{file}_4.ly').read_text()
 src=re.sub(r'%[^\n]*','',src)
 relative=re.search(r'\\relative c([\x27,]*)\s*{',src)
 prev=7*(3+relative[1].count("'")-relative[1].count(','));dur=4
 src=src[relative.end():]
 src=re.sub(r'\\key\s+[a-g]+\s+\\minor|\\time\s+\d+/\d+|\\clef\s+(?:"[^"]+"|\w+)','',src)
 measures=[]
 for raw in src.split('|'):
  raw=raw.strip()
  multi=re.fullmatch(r'R1\*(\d+)',raw)
  if multi:measures.extend(['R1']*int(multi[1]))
  else:measures.append(raw)
  if len(measures)>=BARS:break
 def pitch(s,ref):
  m=re.fullmatch(r'([a-g])(es|is)?([\x27,]*)([!?]?)',s);assert m,s
  step='cdefgab'.index(m[1]);cand=ref+(step-ref%7+3)%7-3
  cand+=7*(m[3].count("'")-m[3].count(','));octave=cand//7
  alter={'es':-1,'is':1,None:0}[m[2]]
  return cand,{'step':m[1].upper(),'alter':alter,'octave':octave,'pitch':12*(octave+1)+[0,2,4,5,7,9,11][step]+alter,'forced':bool(m[4])}
 pending_tie=set()
 for mi,raw in enumerate(measures[:BARS]):
  m=el(part,'measure',number=str(mi+1))
  if mi==0:
   a=el(m,'attributes');el(a,'divisions',8);el(el(a,'key'),'fifths',-3)
   time=el(a,'time',symbol='cut');el(time,'beats',2);el(time,'beat-type',2)
   c=el(a,'clef');el(c,'sign',clef);el(c,'line',line)
  token=re.compile(r'(<[^>]+>|[a-grR](?:es|is)?[\x27,]*[!?]?)(\d+)?(\.)?(?::(\d+))?((?:\\(?:ff|fp|f|p)|~|[()])*)')
  pos=0;beat=0;ei=0;parsed=[]
  while pos<len(raw):
   if raw[pos].isspace():pos+=1;continue
   hit=token.match(raw,pos);assert hit,(file,mi+1,raw[pos:]);pos=hit.end()
   value,den,dot,trem,suffix=hit.groups();dur=int(den) if den else dur
   length=4/dur*(1.5 if dot else 1)
   dynamic=re.search(r'\\(ff|fp|f|p)',suffix)
   if dynamic:
    dr=el(m,'direction',placement='below');el(el(el(dr,'direction-type'),'dynamics'),dynamic[1])
   pitches=[]
   if value[0] not in 'rR':
    toks=value[1:-1].split() if value[0]=='<' else [value]
    ref=prev
    for tok in toks:
     ref,p=pitch(tok,ref);pitches.append(p)
     if len(pitches)==1:prev=ref
   for ci,p in enumerate(pitches or [None]):
    ei+=1;eid=f'n{pi+1}m{mi+1}i{ei}';n=el(m,'note',id=eid)
    if ci:el(n,'chord')
    if p:
     pp=el(n,'pitch');el(pp,'step',p['step']);el(pp,'alter',p['alter']);el(pp,'octave',p['octave'])
    else:el(n,'rest',**({'measure':'yes'} if value=='R' else {}))
    el(n,'duration',round(length*8));el(n,'voice',1)
    el(n,'type',{1:'whole',2:'half',4:'quarter',8:'eighth',16:'16th'}[dur])
    if dot:el(n,'dot')
    tie_stop=bool(p and p['pitch'] in pending_tie)
    if p:
     if tie_stop:el(n,'tie',type='stop');pending_tie.remove(p['pitch'])
     if '~' in suffix:el(n,'tie',type='start');pending_tie.add(p['pitch'])
     if p['forced']:el(n,'accidental',{-1:'flat',0:'natural',1:'sharp'}[p['alter']])
     if tie_stop or '~' in suffix or trem:
      no=el(n,'notations')
      if tie_stop:el(no,'tied',type='stop')
      if '~' in suffix:el(no,'tied',type='start')
      if trem:el(el(no,'ornaments'),'tremolo',1,type='single')
     ev={'id':eid,'part':pi,'measure':mi+1,'beat':mi*4+beat,'duration':length,'pitch':p['pitch'],'tie_stop':tie_stop,'tie_start':'~' in suffix,'tremolo':bool(trem),'chord':ci>0}
     if trem:ev['repeat_unit_beats']=4/int(trem)
     events.append(ev)
    else:rests.append({'id':eid,'part':pi,'beat':mi*4+beat,'duration':length,'whole':value=='R'})
    parsed.append((n,beat,length,ci,p))
   beat+=length
  assert abs(beat-4)<.001,(file,mi+1,beat,raw)
  # Explicit beams in half-bar groups, interrupted by rests.
  group=[]
  def beam_group(group):
   if len(group)>1:
    for j,n in enumerate(group):el(n,'beam','begin' if j==0 else 'end' if j==len(group)-1 else 'continue',number='1')
  prev_half=None
  for n,b,l,ci,p in parsed:
   if ci:continue
   half=int(b//2)
   if prev_half!=half or l!=.5 or p is None:beam_group(group);group=[]
   if l==.5 and p:group.append(n)
   prev_half=half
  beam_group(group)
  bar_events.append({'part':pi,'measure':mi+1,'beats':beat})
 assert not pending_tie,(file,pending_tie)
(R/'source-score.musicxml').write_bytes(E.tostring(score,encoding='utf-8',xml_declaration=True))
(R/'source-events.json').write_text(json.dumps(events,indent=2));(R/'rests.json').write_text(json.dumps(rests,indent=2))
config={'title':'Eight voices, one idea','composer':'FELIX MENDELSSOHN','work':'Octet in E-flat major, Op. 20','movement':'IV. PRESTO','performer':'Amadeus Chamber Orchestra of Polish Radio','score':'excerpt.musicxml','audio':'performance.ogg','bars':BARS,'beats_per_bar':4,'parts':[{'name':p[1],'clef':p[2],'portrait':p[4],'color':p[5]} for p in PARTS]}
(R/'piece.json').write_text(json.dumps(config,indent=2))
from expand_repetitions import prepare_visual_score
prepare_visual_score(R)
print(len(PARTS),'parts;',BARS,'complete bars each;',len(events),'pitched notes;',len(rests),'rests')
for pi,p in enumerate(PARTS):
 ev=[e for e in events if e['part']==pi];print(p[1],len(ev),min(e['pitch'] for e in ev),max(e['pitch'] for e in ev),'entry',ev[0]['beat'])
