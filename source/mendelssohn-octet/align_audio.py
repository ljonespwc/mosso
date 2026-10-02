from pathlib import Path
import numpy as np,json
from scipy import signal,ndimage
from PIL import Image,ImageDraw
R=Path(__file__).parent/'assets';sr=22050;hop=441
x=np.fromfile(R/'audio.f32',np.float32)
f,t,Z=signal.stft(x,sr,nperseg=4096,noverlap=4096-hop,boundary='zeros')
mag=np.abs(Z).astype(np.float32);pitches=np.arange(32,96);freqs=440*2**((pitches-69)/12)
T=np.zeros((len(f),len(pitches)),np.float32)
for k,f0 in enumerate(freqs):
 for h in range(1,9):T[:,k]+=np.exp(-.5*((f-f0*h)/max(4,f0*h*.008))**2)/h**.85
whiten=1/np.maximum(ndimage.gaussian_filter1d(mag.mean(axis=1),20),.00001)**.6
T*=whiten[:,None];T/=np.linalg.norm(T,axis=0);Y=mag*whiten[:,None]
TY=np.maximum(T.T@Y,1e-10);A=TY.copy();G=T.T@T
for _ in range(70):A*=TY/np.maximum(G@A,1e-10)
A=np.sqrt(A);A/=np.maximum(np.linalg.norm(A,axis=0),1e-10)
es=json.load(open(R/'score-events.json'));beats=np.arange(0,204,.5)
S=np.zeros((len(pitches),len(beats)))
for j,b in enumerate(beats):
 for e in es:
  if e['beat']<=b+.2<e['beat']+e['duration']:S[e['pitch']-32,j]=1
S/=np.maximum(np.linalg.norm(S,axis=0),1e-10)
# Estimate tempo and offset from the exposed opening subject, before dense polyphony.
best=(-1,None,None)
for qdur in np.arange(.15,.36,.002):
 for start in np.arange(-.4,1.21,.02):
  qs=np.arange(1,17,.5);ats=np.clip(np.round((start+(qs+.23)*qdur)/.02).astype(int),0,len(t)-1)
  val=np.mean(np.sum(S[:,(qs*2).astype(int)]*A[:,ats],axis=0))
  if val>best[0]:best=(val,qdur,start)
print('Opening fit, quarter seconds, origin:',best,flush=True)
qdur=best[1];start=best[2];expected=qdur*.5/.02
cost=.5-S.T@A
N,M=cost.shape;cum=np.pad(np.cumsum(cost,axis=1),((0,0),(1,0)))
D=np.full((N+1,M+1),np.inf);P=np.zeros((N+1,M+1),np.int8)
origin=max(0,int(round(start/.02)));D[0,origin]=0
for i in range(1,N+1):
 for d in range(max(2,int(expected)-2),int(expected)+4):
  vals=D[i-1,:M+1-d]+cum[i-1,d:]-cum[i-1,:M+1-d]+.065*(d-expected)**2
  improve=vals<D[i,d:];D[i,d:][improve]=vals[improve];P[i,d:][improve]=d
end=np.argmin(D[-1]);path=[];j=end
for i in range(N,0,-1):
 d=P[i,j];assert d;path.append((i-1,j-d,j));j-=d
path.reverse();bt=np.array([t[a] for _,a,b in path]+[t[end]])
anchors=[{'beat':float(b),'time':float(tm)} for b,tm in zip(np.arange(N+1)*.5,bt)]
(R/'alignment.json').write_text(json.dumps(anchors,indent=2))
for e in es:
 e['start']=float(np.interp(e['beat'],np.arange(N+1)*.5,bt));e['end']=float(np.interp(e['beat']+e['duration'],np.arange(N+1)*.5,bt))
(R/'timed-notes.json').write_text(json.dumps(es,indent=2))
np.savez(R/'alignment-analysis.npz',t=t,A=A,pitches=pitches,cost=cost)
print('Finish',bt[-1]);print('Bar boundaries',[(i+1,round(bt[i*8],2)) for i in range(51)])
for segment in range(3):
 lo=segment*20;hi=lo+20;sel=(t>=lo)&(t<=hi)
 im=Image.new('RGB',(1800,800),'#0d151d');d=ImageDraw.Draw(im)
 heat=np.uint8(np.clip(A[:,sel],0,1)*255);heat=np.stack([heat,heat*.8,heat*.48],axis=2).astype('uint8')
 im.paste(Image.fromarray(heat[::-1]).resize((1700,700)),(60,20));d=ImageDraw.Draw(im)
 for e in es:
  if e['end']<lo or e['start']>hi:continue
  y=20+(95-e['pitch']+.5)/64*700
  d.line((60+(max(lo,e['start'])-lo)/20*1700,y,60+(min(hi,e['end'])-lo)/20*1700,y),fill=['#ffc879','#efae72','#fa93aa','#c48dbd','#baa8ff','#87baff','#73d8ca','#bada87'][e['part']],width=2)
 for sec in range(lo,hi+1):d.text((60+(sec-lo)/20*1700,735),str(sec),fill='white')
 im.save(R/f'alignment-check-{segment}.jpg')
