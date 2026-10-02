"""Seek-stable attack feedback: every effect belongs to a scored attack."""
import hashlib,math

def attack_envelope(age):
 return math.exp(-age/0.065) if 0<=age<0.24 else 0.

def particle_paths(note_id,age,count=6):
 if not 0<=age<0.27:return []
 seed=hashlib.sha256(note_id.encode()).digest();out=[]
 for j in range(count):
  a,b,c=seed[j*3:j*3+3];side=-1 if j%2 else 1
  vx=side*(40+a/255*95);vy=(-1 if j%3==0 else 1)*(45+b/255*110)
  x=vx*age;y=vy*age+130*age*age
  before=max(0,age-.024)
  out.append((x,y,vx*before,vy*before+130*before*before,1.4+c/255*1.7,(1-age/.27)**1.3,j%3))
 return out
