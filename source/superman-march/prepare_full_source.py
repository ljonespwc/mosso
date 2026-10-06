"""Candidate MusicXML from exact, source-addressed events. No synthesis."""
from pathlib import Path
from fractions import Fraction as F
from copy import deepcopy
import argparse,gzip,json,xml.etree.ElementTree as E
HERE=Path(__file__).resolve().parent
DIV=1680
TYPES={F(1):'whole',F(1,2):'half',F(1,4):'quarter',F(1,8):'eighth',F(1,16):'16th',F(1,32):'32nd',F(1,64):'64th',F(1,128):'128th'}

def add(p,t,v=None,**attrs):
 n=E.SubElement(p,t,{k.replace('_','-'):str(v)for k,v in attrs.items()})
 if v is not None:n.text=str(v)
 return n

def units(value):
 d=F(value)*4*DIV
 if d.denominator!=1:raise ValueError(('inexact divisions',value,d))
 return d.numerator

def clefs(p):
 id=p['id']
 if id in['hp','pno']:return[('G',2),('F',4)]
 if id in['sdr','cym','trgl']:return[('percussion',2)]
 if id=='vla':return[('C',3)]
 if id.startswith(('bsn','tbn'))or id in['btbn','tuba','timp','vc','db']:return[('F',4)]
 return[('G',2)]

def ties(data):
 issues=[]
 for p in data['parts']:
  notes=[]
  for m in p['measures']:
   scale=F(4)/F(*m['meter'])
   for vi,v in enumerate(m['voices']):
    for ni,n in enumerate(v):
     n['id']=f"sm-{p['id']}-b{m['number']}-v{vi+1}-n{ni+1}"
     n['_global']=4*(m['number']-1)+F(n['start'])*scale;n['_end']=n['_global']+F(n['duration'])*scale
     if not n.get('rest')and not n.get('grace'):notes.append(n)
  def pitch(n):return ('U',)if p.get('unpitched')else(n.get('step'),n.get('octave'),n.get('alter'))
  byonset={}
  for n in notes:byonset.setdefault((n['_global'],pitch(n)),[]).append(n)
  for n in notes:
   if n.get('tie'):
    match=byonset.get((n['_end'],pitch(n)),[])
    if not match:issues.append(dict(part=p['id'],id=n['id'],sourceBar=n.get('brailleBar'),pitch=pitch(n)))
    else:
     n['_tieStart']=True
     for nn in match:nn['_tieStop']=True
 return issues

def export(data, output):
 issues=ties(data);root=E.Element('score-partwise',version='4.0')
 add(add(root,'work'),'work-title',data['title']);ident=add(root,'identification');add(ident,'creator',data['composer'],type='composer')
 add(ident,'rights','©1978 Warner-Tamerlane Publishing Corp. Local source-transcription review only.')
 add(ident,'source','Printed John Williams Signature Edition 04490228/04490227; BrailleOrch BOR304 transcription, corrected against print.')
 misc=add(ident,'miscellaneous')
 for k,v in [('printed-source-sha256',data['sourceSha256']),('source-performer-count',33),('instrument-lanes',35),('scope','124 complete written bars; source-addressed local review candidate'),('octave-notation','Braille effective octaves retained as ledger-equivalent pitches. Original printed8va metadata remains in structured-source notes.'),('duration-basis','Written local4/4 or12/8; four common pulses per measure via pulse_adapter.')]:add(misc,'miscellaneous-field',v,name=k)
 plist=add(root,'part-list')
 for p in data['parts']:
  sp=add(plist,'score-part',id='P-'+p['id']);add(sp,'part-name',p['name']);add(sp,'part-abbreviation',p['id'])
 for p in data['parts']:
  part=add(root,'part',id='P-'+p['id']);meter=None;key=None
  for m in p['measures']:
   measure=add(part,'measure',number=m['number']);newkey=m['key']if m.get('key')is not None else(key if key is not None else p.get('fifths',0))
   if m['number']==1 or m['meter']!=meter or newkey!=key:
    attr=add(measure,'attributes')
    if m['number']==1:add(attr,'divisions',DIV)
    if newkey!=key:add(add(attr,'key'),'fifths',newkey)
    if m['meter']!=meter:
     t=add(attr,'time');add(t,'beats',m['meter'][0]);add(t,'beat-type',m['meter'][1])
    if m['number']==1:
     if p['staves']>1:add(attr,'staves',p['staves'])
     for i,(sign,line)in enumerate(clefs(p),1):
      c=add(attr,'clef',**({'number':i}if p['staves']>1 else{}));add(c,'sign',sign)
      if sign!='percussion':add(c,'line',line)
     if p.get('transpose_chromatic'):
      tr=p['transpose_chromatic'];oct=int(tr/12);chrom=tr-oct*12;t=add(attr,'transpose');add(t,'chromatic',chrom)
      if oct:add(t,'octave-change',oct)
    meter=m['meter'];key=newkey
   voices=m['voices']
   if p['id']=='hp' and m['number']in(34,104):voices=list(reversed(voices))
   for vi,voice in enumerate(voices,1):
    if vi>1:add(add(measure,'backup'),'duration',units(F(*m['meter'])))
    for n in voice:
     if not n.get('chordIndex'):
      for kind in['dynamics','wedges']:
       for mark in n.get(kind,[]):
        direction=add(measure,'direction',placement='below');dt=add(direction,'direction-type')
        if kind=='dynamics':add(add(dt,'dynamics'),mark[0])
        else:
         add(dt,'wedge',type=mark[0],number=int(mark[1])+(2*(vi-1)if p['id']!='hp'else 0))
         if len(mark)>2 and mark[2]=='end':add(direction,'offset',units(n['duration']))
        add(direction,'voice',vi)
        if p['staves']>1:add(direction,'staff',n.get('staff',1))
     if n.get('implicit'):
      add(add(measure,'forward'),'duration',units(n['duration']));continue
     node=add(measure,'note',id=n['id'])
     address={k:n[k] for k in ['source','sourcePart','brailleBar','sourceBrailleLine','sourceColumn','rawColumn','sourcePdfPage','sourceSystem','sourceMeasureColumn','sourceNote','printedOctave','printedOctaveShift'] if k in n}
     node.set('data-source-part',n.get('sourcePart','P-'+p['id']))
     node.set('data-source-notes',json.dumps([address],separators=(',',':')))
     if n.get('grace'):add(node,'grace',slash='yes')
     if n.get('chordIndex',0)>0:add(node,'chord')
     if n.get('rest'):add(node,'rest',**({'measure':'yes'}if n.get('wholeMeasure')else{}))
     elif p.get('unpitched'):
      pitch=add(node,'unpitched');add(pitch,'display-step','B');add(pitch,'display-octave',4)
     else:
      pitch=add(node,'pitch');add(pitch,'step','CDEFGAB'[n['step']]);add(pitch,'alter',n.get('alter',0));add(pitch,'octave',n['octave'])
     if not n.get('grace'):add(node,'duration',units(n['duration']))
     if n.get('_tieStop'):add(node,'tie',type='stop')
     if n.get('_tieStart'):add(node,'tie',type='start')
     add(node,'voice',vi)
     typ=(F(1,8)if n.get('ambiguousType')==3 else F(1,2**(4+n.get('ambiguousType',0))))if n.get('grace')else F(n['type'])
     if not n.get('wholeMeasure'):
      if typ not in TYPES:raise ValueError(('note type',n['id'],typ))
      add(node,'type',TYPES[typ])
      for _ in range(n.get('dots',0)):add(node,'dot')
     factor=F(n.get('factor','1'))
     if factor!=1 and not n.get('wholeMeasure'):
      tm=add(node,'time-modification');add(tm,'actual-notes',factor.denominator);add(tm,'normal-notes',factor.numerator)
     if p['staves']>1:add(node,'staff',n.get('staff',1))
     marks=n.get('articulations',[]);slurs=n.get('slurs',[]);gliss=n.get('glissandi',[])
     trem=n.get('tremolo');manualtrem=n.get('tremolos',[])
     if manualtrem:trem={'strokes':manualtrem[0][-1],'type':manualtrem[0][0]}
     chord_member=n.get('chordIndex',0)>0
     if chord_member:marks=[];slurs=[];gliss=[];trem=None
     if marks or slurs or gliss or trem or n.get('fermata')or n.get('_tieStart')or n.get('_tieStop')or n.get('laissezVibrer')or n.get('tupletBegin')or n.get('tupletEnd'):
      nt=add(node,'notations')
      if n.get('_tieStop'):add(nt,'tied',type='stop')
      if n.get('_tieStart'):add(nt,'tied',type='start')
      for mark in slurs:add(nt,'slur',type=mark[0],number=int(mark[1])+(2*(vi-1) if p['id']!='hp' else 0))
      for mark in gliss:add(nt,'glissando',type=mark[0],number=mark[1],line_type='wavy')
      if marks:
       at=add(nt,'articulations')
       for a in dict.fromkeys(x[0]for x in marks):add(at,a)
      if trem:add(add(nt,'ornaments'),'tremolo',trem['strokes'],type=trem['type'])
      if n.get('fermata'):add(nt,'fermata')
      if n.get('laissezVibrer'):add(nt,'tied',type='let-ring')
      if not chord_member:
       for i,_ in enumerate(n.get('tupletBegin',[]),1):add(nt,'tuplet',type='start',number=i)
       for i in range(n.get('tupletEnd',0)):add(nt,'tuplet',type='stop',number=i+1)
   if m['number']==124:add(add(measure,'barline',location='right'),'bar-style','light-heavy')
 E.indent(root)
 if issues:raise ValueError(('Unresolved source ties',issues))
 Path(output).write_bytes(E.tostring(root,encoding='utf-8',xml_declaration=True))
 return root
if __name__=='__main__':
 parser=argparse.ArgumentParser();parser.add_argument('--output',type=Path,required=True);args=parser.parse_args()
 export(json.loads(gzip.decompress((HERE/'structured-score.json.gz').read_bytes())),args.output)
