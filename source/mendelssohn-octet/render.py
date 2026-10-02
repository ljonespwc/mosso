"""Data-driven ensemble film compositor. Real recording; engraved, continuously scrolling score.
Portrait renders are reused. Notation is rasterized in tiles; only visible tiles stay in memory.
"""
from pathlib import Path
from functools import lru_cache
import xml.etree.ElementTree as E,copy,json,io,re,math,subprocess,sys,os,bisect,hashlib
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageEnhance,ImageChops
import cairosvg
from motion import attack_envelope,particle_paths
R=Path(__file__).parent/'assets';OUT=Path(__file__).parent
C=json.load(open(R/'piece.json'));PARTS=C['parts'];N_PARTS=len(PARTS)
S=float(os.environ.get('RENDER_SCALE','1.333333333'));W,H=1920,1080;WW,HH=round(W*S),round(H*S)
TOP,BOTTOM=183,992;LANE=(BOTTOM-TOP)/N_PARTS;CY=[TOP+LANE*(p+.5) for p in range(N_PARTS)]
K=min(.88,LANE/166);LEFT,RIGHT,NOW=390,1862,737;SPEED=240.;PAD=180;LEAD=.8
COLORS=[p['color'] for p in PARTS];RGB=[tuple(bytes.fromhex(c[1:])) for c in COLORS]
NS='http://www.w3.org/2000/svg';N={'s':NS};E.register_namespace('',NS);E.register_namespace('xlink','http://www.w3.org/1999/xlink')
root=E.parse(R/'continuous.svg').getroot();mei=E.parse(R/'continuous.mei').getroot()
ids={el.get('{http://www.w3.org/XML/1998/namespace}id'):el for el in mei.iter()}
es=json.load(open(R/'timed-notes.json'));rests=json.load(open(R/'rests.json'));anchors=json.load(open(R/'alignment.json'))
bb=np.array([a['beat'] for a in anchors]);tt=np.array([a['time'] for a in anchors]);FINISH=float(tt[-1]);DURATION=FINISH+LEAD+.7
SW=math.ceil(PAD+SPEED*FINISH+400);TW=1920
byid={e['id']:e for e in es};note_groups={g.get('id'):g for g in root.findall('.//s:g[@class="note"]',N)}
def xyof(use):return tuple(map(float,re.search(r'translate\(([-\d.]+), ([-\d.]+)\)',use.get('transform')).groups()))
def timeof(beat):return float(np.interp(beat,bb,tt))
def target(t):return (PAD+t*SPEED)*10/K
for e in es:
 g=note_groups[e['id']];x,y=xyof(g.find('s:g[@class="notehead"]/s:use',N));e['oldx']=x+113;e['oldy']=y;e['worldx']=target(e['start']);e['dx']=e['worldx']-e['oldx']
xa=sorted(set(e['oldx'] for e in es));dxa=np.array([np.mean([e['dx'] for e in es if e['oldx']==x]) for x in xa]);xa=np.array(xa)
knots=[];deltas=[]
for i,x in enumerate(xa):
 gap=min(x-xa[i-1] if i else 1000,xa[i+1]-x if i+1<len(xa) else 1000);pad=min(150,gap*.35)
 knots.extend([x-pad,x+pad]);deltas.extend([dxa[i],dxa[i]])
def warp(x):return float(x+np.interp(x,knots,deltas))
def near_shift(x):return float(dxa[np.argmin(abs(xa-x))])
num=r'[-+]?(?:\d*\.\d+|\d+)(?:[eE][-+]?\d+)?'
def warped_path(s):
 parts=re.findall('[A-Za-z]|'+num,s);count=0;out=[]
 for v in parts:
  if v.isalpha():
   assert v in 'MLCZ','Unexpected path command '+v
   out.append(v);count=0
  else:out.append(f'{warp(float(v)):.3f}' if count%2==0 else v);count+=1
 return ' '.join(out)
def transform_geom(g):
 for p in g.iter():
  if p.tag=='{'+NS+'}path':p.set('d',warped_path(p.get('d')))
  elif p.tag=='{'+NS+'}polygon':
   nums=list(map(float,re.findall(num,p.get('points'))));p.set('points',' '.join(f'{warp(nums[i]):.3f},{nums[i+1]}' for i in range(0,len(nums),2)))
 return g
first=root.find('.//s:g[@class="measure"]',N);centers=[]
for st in first.findall('s:g[@class="staff"]',N):centers.append((float(re.search(r'M[\d.]+ ([\d.]+)',st.find('s:path',N).get('d')).group(1))+360)/10)
assert len(centers)==N_PARTS
for e in es:e['y']=CY[e['part']]+K*(e['oldy']/10-centers[e['part']])
def svg_container(width=SW,height=H):
 out=E.Element('{'+NS+'}svg',{'viewBox':f'0 0 {width} {height}','id':root.get('id')})
 out.append(copy.deepcopy(root.find('s:defs',N)));out.append(copy.deepcopy(root.find('s:style',N)))
 inn=E.SubElement(out,'{'+NS+'}g',{'fill':'#d8e0dc','color':'#d8e0dc','font-family':'Times, serif'})
 return out,inn
out,inn=svg_container();lanes=[E.SubElement(inn,'{'+NS+'}g',{'transform':f'translate(0,{CY[p]-K*centers[p]}) scale({K/10})'}) for p in range(N_PARTS)]
restmap={r['id']:r for r in rests}
for e in es:
 g=copy.deepcopy(note_groups[e['id']]);g.set('transform',f'translate({e["dx"]},0)');lanes[e['part']].append(g)
for p in range(N_PARTS):
 for st in root.findall('.//s:g[@class="staff"]',N)[p::N_PARTS]:
  for r in st.findall('.//s:g',N):
   cl=r.get('class','')
   if cl in ['rest','mRest']:
    ev=restmap[r.get('id')];ng=copy.deepcopy(r);x,y=xyof(ng.find('.//s:use',N));beat=ev['beat']+(ev['duration']/2 if ev['whole'] else 0)
    ng.set('transform',f'translate({target(timeof(beat))-x-100},0)');ng.set('fill','#a1afb6');ng.set('color','#a1afb6');lanes[p].append(ng)
   elif cl.startswith('ledgerLines'):
    for path in r.findall('s:path',N):
     vals=list(map(float,re.findall(num,path.get('d'))));cx=(vals[0]+vals[2])/2;ng=copy.deepcopy(path);ng.set('transform',f'translate({near_shift(cx)},0)');lanes[p].append(ng)
   elif cl=='bTrem':
    ev=byid[r.find('s:g[@class="note"]',N).get('id')]
    for use in r.findall('s:use',N):
     ng=E.Element('{'+NS+'}g',{'transform':f'translate({ev["dx"]},0)'});ng.append(copy.deepcopy(use));lanes[p].append(ng)
   elif cl=='chord':
    firstnote=r.find('s:g[@class="note"]',N);ev=byid[firstnote.get('id')]
    for child in r:
     if child.get('class')!='note':
      ng=copy.deepcopy(child);ng.set('transform',f'translate({ev["dx"]},0)');lanes[p].append(ng)
   elif cl=='beam':
    polygons=r.findall('s:polygon',N)
    if not polygons:continue
    original=list(map(float,re.findall(num,polygons[0].get('points'))));warped=[warp(v) if i%2==0 else v for i,v in enumerate(original)]
    for poly in polygons:lanes[p].append(transform_geom(copy.deepcopy(poly)))
    x1,y1,x2,y2=original[:4];nx1,ny1,nx2,ny2=warped[:4]
    for ng in r.findall('s:g[@class="note"]',N):
     ev=byid[ng.get('id')];cloned=lanes[p].find('s:g[@id="'+ev['id']+'"]',N);stem=cloned.find('s:g[@class="stem"]/s:path',N)
     if stem is None:continue
     sx,sy,ex,ey=list(map(float,re.findall(num,stem.get('d'))))
     oldbeam=y1+(y2-y1)*(ex-x1)/(x2-x1);newbeam=ny1+(ny2-ny1)*(ex+ev['dx']-nx1)/(nx2-nx1)
     stem.set('d',f'M{sx} {sy} L{ex} {newbeam+ey-oldbeam}')
for ev in es:
 g=copy.deepcopy(lanes[ev['part']].find('s:g[@id="'+ev['id']+'"]',N));g.attrib.pop('transform',None);note_groups[ev['id']]=g
barx=[]
for mi,m in enumerate(root.findall('.//s:g[@class="measure"]',N)):
 barx.append(PAD+SPEED*timeof(mi*C['beats_per_bar'])-18)
 for g in m:
  cl=g.get('class');mid=ids.get(g.get('id'))
  if cl in ['staff','barLine','mNum autogenerated'] or mid is None:continue
  p=int(mid.get('staff','0'))-1
  if p<0:
   match=re.match(r'#n(\d+)',mid.get('startid',''))
   if match:p=int(match.group(1))-1
  assert p>=0,(cl,g.attrib)
  ng=copy.deepcopy(g)
  if cl in ['slur','tie']:ng=transform_geom(ng);ng.set('fill','#a9b5b8');ng.set('color','#a9b5b8')
  elif cl=='dynam':
   u=ng.find('s:use',N);ax,ay=xyof(u)
   # MEI tstamp uses half-note beats in cut time; infer position from engraving instead.
   tx=warp(ax)
   ng.set('transform',f'translate({tx},{(centers[p]+64)*10}) scale(.62) translate({-ax},{-ay})');ng.set('fill','#899da3');ng.set('color','#899da3')
  else:raise ValueError('Unexpected annotation '+cl)
  lanes[p].append(ng)
for x in barx+[PAD+SPEED*FINISH-18]:
 for p in range(N_PARTS):E.SubElement(inn,'{'+NS+'}path',{'d':f'M{x} {CY[p]-36*K} L{x} {CY[p]+36*K}','stroke':'#607681','stroke-width':'.8'})
(R/'scrolling-score.svg').write_bytes(E.tostring(out))
F='/System/Library/Fonts/Supplemental/'
serif=lambda size:ImageFont.truetype(F+'Baskerville.ttc',round(size*S))
sans=lambda size:ImageFont.truetype('/System/Library/Fonts/HelveticaNeue.ttc',round(size*S))
bold=lambda size:ImageFont.truetype(F+'Arial Bold.ttf',round(size*S))
def text(d,xy,s,font,fill):d.text((round(xy[0]*S),round(xy[1]*S)),s,font=font,fill=fill)
def line(d,xy,fill,width=1):d.line(tuple(round(v*S) for v in xy),fill=fill,width=max(1,round(width*S)))
def letters(d,xy,s,font,fill,spacing=2):
 x,y=xy
 for c in s:text(d,(x,y),c,font,fill);x+=d.textlength(c,font=font)/S+spacing
# Tiles are reusable across frames; cache identity includes source, timing, layout, resolution.
key=hashlib.sha256(E.tostring(out)+str((S,TW,'no-measure-labels')).encode()).hexdigest()[:12];tile_dir=R/('tiles-'+key);tile_dir.mkdir(exist_ok=True)
for i in range(math.ceil(SW/TW)):
 path=tile_dir/f'{i}.png'
 if path.exists():continue
 out.set('viewBox',f'{i*TW} 0 {TW} {H}')
 tile=Image.open(io.BytesIO(cairosvg.svg2png(bytestring=E.tostring(out),output_width=round(TW*S),output_height=HH))).convert('RGBA')
 tile.save(path)
 print('Engraved tile',i+1,flush=True)
@lru_cache(maxsize=3)
def gettile(i):return Image.open(tile_dir/f'{i}.png').convert('RGBA')
def render_note(ev,head_only=False):
 old=note_groups[ev['id']];ax,ay=ev['oldx'],ev['oldy'];x0=math.floor(ax/10)-56;y0=math.floor(ay/10)-130
 rr=E.Element('{'+NS+'}svg',{'viewBox':f'{x0*10} {y0*10} 1250 2600','color':'white','fill':'white','id':root.get('id')})
 rr.append(copy.deepcopy(root.find('s:defs',N)));rr.append(copy.deepcopy(root.find('s:style',N)));rr.append(copy.deepcopy(old.find('s:g[@class="notehead"]',N) if head_only else old))
 mask=Image.open(io.BytesIO(cairosvg.svg2png(bytestring=E.tostring(rr),output_width=round(125*K*S),output_height=round(260*K*S)))).getchannel('A')
 return mask,((x0-ax/10)*K*S,(y0-ay/10)*K*S)
cache={}
for ev in es:
 mask,off=render_note(ev);head,_=render_note(ev,True);glow=head.filter(ImageFilter.GaussianBlur(5*S));soft=mask.filter(ImageFilter.GaussianBlur(1.3*S))
 baseglow=ImageChops.add(glow.point(lambda x:min(170,round(x*2.9))),soft.point(lambda x:round(x*.6)))
 rgba=Image.new('RGBA',mask.size,COLORS[ev['part']]);rgba.putalpha(ImageChops.lighter(mask,baseglow))
 core=Image.new('RGBA',mask.size,tuple(round(x*.22+255*.78) for x in RGB[ev['part']]));core.putalpha(head.point(lambda x:round(x*.7)));rgba.alpha_composite(core)
 pulse=Image.new('RGBA',mask.size,COLORS[ev['part']]);pulse.putalpha(glow.point(lambda x:min(240,round(x*4))))
 cache[ev['id']]=(rgba,pulse,off)
print('Prepared',len(es),'illuminated note shapes',flush=True)
def backdrop():
 yy,xx=np.mgrid[0:HH,0:WW];u=xx/S;v=yy/S;amb=np.exp(-((u-150)/480)**2-((v-510)/780)**2)
 a=np.zeros((HH,WW,3),np.uint8)
 for i,b in enumerate([8,14,21]):a[:,:,i]=b+amb*[10,10,11][i]
 im=Image.fromarray(a).convert('RGBA');d=ImageDraw.Draw(im)
 letters(d,(57,27),C['composer'],sans(12),'#92a5ad',2.7)
 text(d,(55,52),C['title'],bold(43),'#f1f5fa')
 text(d,(57,112),C['work'],sans(16),'#90a1a8')
 letters(d,(1580,51),C['movement'],sans(13),'#b2bcb7',2.1)
 text(d,(1580,84),f'{N_PARTS} parts · one performance',sans(18),'#b9ceda')
 line(d,(55,144,1862,144),'#283b46')
 for p,y in enumerate(CY):
  if p:line(d,(55,y-LANE/2,1862,y-LANE/2),'#1b2b36',.65)
  text(d,(134,y-18),PARTS[p]['name'],bold(19),'#d4e2ed')
  letters(d,(136,y+15),{'G':'TREBLE','C':'ALTO','F':'BASS'}[PARTS[p]['clef']],sans(8.5),'#6e8794',1.6)
  line(d,(123,y-15,123,y+28),COLORS[p],1.7)
  for j in range(-2,3):line(d,(278,y+j*18*K,RIGHT,y+j*18*K),'#304652',.75)
 line(d,(NOW,TOP+7,NOW,BOTTOM-6),'#466c80',1)
 letters(d,(NOW-12,TOP-32),'NOW',bold(9),'#b1eafa',1.5)
 line(d,(55,1007,1862,1007),'#283b46')
 text(d,(55,1025),C['performer'],sans(14),'#94a4ab')
 text(d,(55,1047),'Recording: CC BY 3.0  ·  Score: Alexander Klein / Mutopia, CC BY-SA 4.0  ·  Adapted excerpt',sans(10),'#6a818e')
 rr,inn2=svg_container(W,H)
 for p,st in enumerate(first.findall('s:g[@class="staff"]',N)):
  # Remove the first system's engraving offset; fixed clef and signature stay left.
  clef=st.find('s:g[@class="clef"]',N);cx,_=xyof(clef.find('s:use',N))
  gg=E.SubElement(inn2,'{'+NS+'}g',{'transform':f'translate({279-K*cx/10},{CY[p]-K*centers[p]}) scale({K/10})','fill':'#899da8','color':'#899da8'})
  for g in st:
   if g.get('class') in ['clef','keySig','meterSig']:gg.append(copy.deepcopy(g))
 fixed=Image.open(io.BytesIO(cairosvg.svg2png(bytestring=E.tostring(rr),output_width=WW,output_height=HH))).convert('RGBA');im.alpha_composite(fixed)
 return im
back=backdrop();portraits=[]
for p in PARTS:
 im=Image.open(R/(p['portrait']+'.png')).convert('RGBA');im=im.crop(im.getbbox());im.thumbnail((round(58*S),round(LANE*.89*S)),Image.Resampling.LANCZOS)
 portraits.append([ImageEnhance.Brightness(im).enhance(.59+.53*j/16) for j in range(17)])
CW=round((RIGHT-LEFT)*S);CH=round((BOTTOM-TOP+28)*S);SCORETOP=TOP-28
xs=np.arange(CW)/S+LEFT;fades=np.clip((xs-LEFT)/42,0,1)*np.clip((RIGHT-xs)/85,0,1)
past=.23+.53/(1+np.exp(np.clip((NOW-xs)/40,-30,30)))
readmask=Image.fromarray(np.tile(np.uint8(past*fades*255),(CH,1)));edge=Image.fromarray(np.tile(np.uint8(fades*255),(CH,1)))
def pasted(dst,src,xy,amount=1):
 x,y=xy;ix,iy=math.floor(x),math.floor(y);fx,fy=x-ix,y-iy
 if fx>.01 or fy>.01:src=src.transform(src.size,Image.Transform.AFFINE,(1,0,-fx,0,1,-fy),Image.Resampling.BICUBIC)
 if amount<.999:src=src.copy();src.putalpha(src.getchannel('A').point(lambda a:round(a*max(0,amount))))
 dst.alpha_composite(src,(ix,iy))
# Time index prevents per-frame work from growing with the length of a playlist track.
ordered=sorted(es,key=lambda e:e['start']);starts=[e['start'] for e in ordered];maxdur=max(e['end']-e['start'] for e in es)
entries=[min(e['start'] for e in es if e['part']==p) for p in range(N_PARTS)]
def frame(t,film_t=None):
 im=back.copy();active=[0.]*N_PARTS;hit=[0.]*N_PARTS
 recent=ordered[bisect.bisect_left(starts,t-maxdur-.4):bisect.bisect_right(starts,t)]
 for e in recent:
  if t<e['end']+.18:active[e['part']]=max(active[e['part']],min(1,(t-e['start'])/.045)*min(1,max(0,(e['end']+.18-t)/.18)))
  if e['attack']:hit[e['part']]=max(hit[e['part']],attack_envelope(t-e['start']))
 for p in range(N_PARTS):
  light=active[p];portrait=portraits[p][round(light*16)];pasted(im,portrait,(82*S-portrait.width/2,CY[p]*S-portrait.height/2))
  d=ImageDraw.Draw(im);line(d,(136,CY[p]+37,171+26*light,CY[p]+37),tuple(round(a*(.3+.7*light)) for a in RGB[p]),1.5)
  if hit[p]>.015:
   color=tuple(round(c*(.22+.78*hit[p])) for c in RGB[p])
   line(d,(NOW,CY[p]-22*K,NOW,CY[p]+22*K),color,1.5+hit[p]*1.6)
 scroll=PAD+SPEED*t-(NOW-LEFT);i0=max(0,int(math.floor(scroll/TW)));i1=min(math.ceil(SW/TW)-1,int(math.floor((scroll+RIGHT-LEFT)/TW)))
 # Integer tile crops followed by one linear horizontal blend preserve subpixel motion
 # without resampling two full-height tiles on every frame.
 scroll_px=scroll*S;floor_px=math.floor(scroll_px);frac=scroll_px-floor_px
 viewport=Image.new('RGBA',(CW+1,CH))
 for i in range(i0,i1+1):
  tile=gettile(i);tx=round(i*TW*S)-floor_px;lo=max(0,-tx);hi=min(tile.width,CW+1-tx)
  if hi>lo:viewport.paste(tile.crop((lo,round(SCORETOP*S),hi,round(SCORETOP*S)+CH)),(tx+lo,0))
 score=Image.blend(viewport.crop((0,0,CW,CH)),viewport.crop((1,0,CW+1,CH)),frac)
 score.putalpha(ImageChops.multiply(score.getchannel('A'),readmask));glow_layer=Image.new('RGBA',(CW,CH))
 for e in recent:
  a,b=e['start'],e['end'];at=t-a
  if t>=max(b+.11,a+.27):continue
  strength=1.
  if t>b:strength=max(0,1-(t-b)/.11)**1.6
  glyph,pulse,off=cache[e['id']];x=NOW+(a-t)*SPEED;y=e['y'];px=(x-LEFT)*S+off[0];py=(y-SCORETOP)*S+off[1]
  if px+glyph.width<0:continue
  pasted(glow_layer,glyph,(px,py),strength)
  # White-core hit, expanding ring, and short geometric shards share this attack.
  # Tied continuations have light but no new hit. Measured repeats are separate events.
  impact=attack_envelope(at) if e['attack'] else 0.
  if impact:pasted(glow_layer,pulse,(px,py),impact)
  if e['attack'] and at<.27:
   dr=ImageDraw.Draw(glow_layer);cx=(x-LEFT)*S;cy=(y-SCORETOP)*S;color=RGB[e['part']]
   if at<.18:
    radius=(6+at*50)*S;alpha=round(195*(1-at/.18)**1.4)
    dr.ellipse((cx-radius,cy-radius,cx+radius,cy+radius),outline=(*color,alpha),width=max(1,round(1.3*S)))
   if at<.055:
    r=(3.3+impact*1.4)*S
    dr.rounded_rectangle((cx-r*1.25,cy-r*.65,cx+r*1.25,cy+r*.65),radius=max(1,round(2*S)),fill=(240,251,255,round(230*impact)))
   upper=(TOP+e['part']*LANE+3-SCORETOP)*S;lower=(TOP+(e['part']+1)*LANE-3-SCORETOP)*S
   for dx,dy,tx,ty,size,opacity,kind in particle_paths(e['id'],at,4 if e['chord'] else 6):
    sx=cx+dx*S;sy=cy+dy*S;rad=size*S
    if sy-rad<upper or sy+rad>lower:continue
    alpha=round(245*opacity)
    if kind==0:dr.line((cx+tx*S,max(upper,min(lower,cy+ty*S)),sx,sy),fill=(*color,round(alpha*.5)),width=max(1,round(S)))
    fill=(*tuple(round(c*.55+255*.45) for c in color),alpha)
    if kind==1:dr.polygon([(sx,sy-rad*1.5),(sx+rad,sy),(sx,sy+rad*1.5),(sx-rad,sy)],fill=fill)
    else:dr.rectangle((sx-rad,sy-rad*.65,sx+rad,sy+rad*.65),fill=fill)
 glow_layer.putalpha(ImageChops.multiply(glow_layer.getchannel('A'),edge));score.alpha_composite(glow_layer);im.alpha_composite(score,(round(LEFT*S),round(SCORETOP*S)))
 d=ImageDraw.Draw(im);beat=float(np.interp(max(t,0),tt,bb));bar=min(C['bars'],int(beat/C['beats_per_bar'])+1);entered=sum(t>=a for a in entries)
 text(d,(1570,1025),f'{entered} / {N_PARTS} voices have entered',sans(14),'#b0bebc')
 text(d,(1730,1047),f'BAR {bar:02d} / {C["bars"]:02d}',sans(10),'#748b97')
 line(d,(1110,1036,1460,1036),'#2b404e',1);line(d,(1110,1036,1110+350*min(1,max(0,t/FINISH)),1036),'#90d9ed',1.5)
 if film_t is not None:
  fade=min(1,max(0,film_t/.35),max(0,(DURATION-film_t)/.7))
  if fade<1:im=Image.blend(Image.new('RGBA',(WW,HH),'#080e15'),im,fade)
 return im.convert('RGB')
if '--movie' in sys.argv or '--preview' in sys.argv:
 preview='--preview' in sys.argv;fps=60;dur=6 if preview else DURATION;start=36 if preview else -LEAD
 path=OUT/('motion-preview.mp4' if preview else 'Mendelssohn — Eight Voices V5.mp4')
 ff=['/opt/homebrew/bin/ffmpeg','-hide_banner','-loglevel','warning','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{WW}x{HH}','-r',str(fps),'-i','-']
 if preview:ff+=['-ss',str(start),'-i',str(R/C['audio']),'-map','0:v','-map','1:a']
 else:ff+=['-i',str(R/C['audio']),'-filter_complex',f'[1:a]atrim=0:{FINISH:.6f},asetpts=PTS-STARTPTS,afade=t=out:st={FINISH-1.0:.6f}:d=1.0,adelay=800|800,apad=pad_dur=0.7[a]','-map','0:v','-map','[a]']
 ff+=['-c:v','libx264','-preset','fast','-crf','17','-threads','6','-pix_fmt','yuv420p','-c:a','aac','-b:a','256k','-ar','48000','-t',str(dur),'-movflags','+faststart',str(path)]
 proc=subprocess.Popen(ff,stdin=subprocess.PIPE)
 for i in range(math.ceil(dur*fps)):
  ft=i/fps;proc.stdin.write(frame(start+ft,None if preview else ft).tobytes())
  if i%300==0:print('Rendered',round(ft),'/',round(dur),'seconds',flush=True)
 proc.stdin.close();assert proc.wait()==0;print('Saved',path,flush=True)
else:
 for t in [.4,7.1,18.35,20.65,22.52,29.3,36.4,37.3,38.1,41.67]:frame(t).save(OUT/f'frame-{t}.jpg',quality=95)
 print('Preview stills ready',flush=True)
(R/'render-manifest.json').write_text(json.dumps({'parts':N_PARTS,'resolution':[WW,HH],'fps':60,'duration':DURATION,'notes':len(es),'tile_width':TW,'cache_tiles':3,'notation_scale':K,'instrument_column_fraction':278/W,'bar_duration_beats':C['beats_per_bar'],'score_alignment':'spectral alignment in half-quarter steps, 20 ms audio grid; estimated, not hand-verified note by note'},indent=2))
