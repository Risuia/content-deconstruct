import cv2 as c,numpy as np,scenedetect as sd, json,base64,sys,subprocess as sp,argparse
from pathlib import Path
p=argparse.ArgumentParser()
p.add_argument('video')
p.add_argument('out',type=Path)
p.add_argument('--crop')
p.add_argument('--review')
p.add_argument('--vision')
p.add_argument('--camera',action='store_true')
p.add_argument('--tracker',nargs=2,metavar=('REPO','WEIGHTS'))
p.add_argument('--only',type=int,nargs='+')
a=p.parse_args();out=a.out;out.mkdir(exist_ok=False)
v=out/'preview.mp4'
sp.run(['ffmpeg','-v','error','-i',a.video,'-vf',('crop='+a.crop+',' if a.crop else '')+'fps=30,scale=480:-2,setsar=1','-c:v','libx264','-pix_fmt','yuv420p','-c:a','aac',str(v)],check=True)
cuts=[s.frame_num for s,e in sd.detect(str(v),sd.AdaptiveDetector(min_scene_len=4))]
old={}
if a.review:
 review=json.loads(Path(a.review).read_text(encoding='utf8'));cuts=review['cuts'];old=review.get('notes',{})
cap=c.VideoCapture(str(v));frames=[];prev=None;c.setNumThreads(3)
def flow(prev,g):
 pts=c.goodFeaturesToTrack(prev,240,.01,9)
 if pts is None:return None
 q,ok,_=c.calcOpticalFlowPyrLK(prev,g,pts,None)
 r,ok2,_=c.calcOpticalFlowPyrLK(g,prev,q,None)
 mask=((ok*ok2).ravel()>0)&(np.linalg.norm((r-pts).reshape(-1,2),axis=1)<1.2)
 x,y=pts[mask].reshape(-1,2),q[mask].reshape(-1,2)
 if len(x)<12:return None
 m,k=c.estimateAffinePartial2D(x,y,ransacReprojThreshold=1.8)
 if m is None or k.sum()<10 or k.mean()<.4:return None
 center=np.array([g.shape[1]/2,g.shape[0]/2])
 dx,dy=m@np.r_[center,1]-center
 residual=y-(x@m[:,:2].T+m[:,2])
 arrows=np.column_stack((x,y-x))[::max(1,len(x)//32)][:32]
 return [round(float(z),3) for z in (dx,dy,np.hypot(dx,dy),np.percentile(np.linalg.norm(residual,axis=1),90),np.degrees(np.arctan2(m[1,0],m[0,0])),100*(np.hypot(*m[:,0])-1),k.mean())]+[arrows.round(1).tolist()]
while True:
 ok,im=cap.read()
 if not ok:break
 g=c.cvtColor(im,c.COLOR_BGR2GRAY);g[int(len(g)*.86):]=0
 frames.append(None if prev is None else flow(prev,g));prev=g
cap.release()
if not cuts:cuts=[0]
if cuts!=sorted(set(cuts)) or cuts[0]!=0 or cuts[-1]>=len(frames):raise ValueError('cuts')
data=dict(cuts=cuts,notes=old,frames=frames,models={},fps=30)
def save():
 j=json.dumps(data,ensure_ascii=False,separators=(',',':'))
 (out/'motion.json').write_text(j,encoding='utf8')
 (out/'index.html').write_text(Path(__file__).with_name('view.html').read_text(encoding='utf8').replace('MOVIE64',base64.b64encode(v.read_bytes()).decode()).replace('DATAJSON',j.replace('<',r'\u003c')),encoding='utf8')
save()
print(len(frames),cuts,flush=True)
if a.camera or a.tracker or a.vision:
 from models import enrich
 enrich(a,v,data,save)
