import numpy as np,subprocess,imageio_ffmpeg as ff
from pathlib import Path
def F(v,t,start,end):
 file=Path(__file__).resolve().parents[1]/'cd'/f'{v}-{t}.mp3'
 x=np.frombuffer(subprocess.check_output([ff.get_ffmpeg_exe(),'-v','error','-i',str(file),'-ar','8000','-ac','1','-f','f32le','-']),np.float32)
 print(v,t)
 for s in range(start,end,10):
  line=[]
  for k in range(10):
   ff0=[]
   for j in range(0,8000,200):
    y=x[(s+k)*8000+j:(s+k)*8000+j+350]
    if len(y)<350 or np.max(abs(y))<.014:continue
    y=y-np.mean(y)
    r=np.correlate(y,y,'full')[349:];idx=21+np.argmax(r[21:94])
    if r[idx]>.45*r[0]:ff0.append(8000/idx)
   line.append(int(np.median(ff0)) if len(ff0)>1 else 0)
  print(s,line)
for a in [(2,3,80,90),(2,72,53,63),(2,39,74,94),(1,84,40,110),(2,75,0,100),(2,12,16,46),(2,69,20,60),(2,54,30,80),(2,57,54,74),(1,48,54,74),(1,74,70,90),(2,63,40,65),(2,42,0,21),(1,27,0,20)]:F(*a)
