import sys,subprocess as sp,cv2,numpy as np
def enrich(a,v,data,save):
 if a.tracker:
  sys.path.insert(0,a.tracker[0])
  import torch
  from cotracker.predictor import CoTrackerPredictor
  torch.set_num_threads(5)
  dev='cuda' if torch.cuda.is_available() else 'cpu'
  tracker=CoTrackerPredictor(checkpoint=a.tracker[1]).eval().to(dev)
 if a.camera:
  import t2v_metrics
  scorer=t2v_metrics.VQAScore(model='qwen2.5-vl-7b',checkpoint='chancharikm/qwen2.5-vl-7b-cam-motion')
 cuts=data['cuts']
 for i,(l,r) in enumerate(zip(cuts,cuts[1:]+[len(data['frames'])]),1):
  if a.only and i not in a.only:continue
  record=data['models'][str(l)]={'end':r}
  if a.tracker:
   cap=cv2.VideoCapture(str(v));cap.set(1,l); tracks=[]
   for start in range(l,r,12):
    ims=[cap.read()[1][:,:,::-1] for _ in range(min(12,r-start))]
    n=len(ims)
    while len(ims)<8:ims.append(ims[-1])
    with torch.inference_mode():
     xy,vis=tracker(torch.from_numpy(np.stack(ims)).permute(0,3,1,2)[None].float().to(dev),grid_size=6)
    for points,mask in zip(xy[0,:n].cpu().numpy(),vis[0,:n].cpu().numpy()):
     tracks.append(np.column_stack((points,mask.reshape(-1))).round(2).tolist())
   cap.release();record['points']=tracks;save()
  if a.camera:
   clip=a.out/f'shot{i}.mp4'
   sp.run(['ffmpeg','-v','error','-ss',str(l/30),'-i',str(v),'-frames:v',str(r-l),'-an',str(clip)],check=True)
   record['scores']={k:float(scorer(images=[str(clip)],texts=['The camera '+t+'.']).item()) for k,t in zip('固定 左摇 右摇 推近 拉远 环绕'.split(),['is stationary','pans left','pans right','moves forward','moves backward','orbits the subject'])}
   save()
  if a.vision:
   import urllib.request as http,json,base64
   cap=cv2.VideoCapture(str(v));cap.set(1,l);images=[]
   samples=np.unique(np.linspace(l,r-1,min(r-l,12),dtype=int))
   for j in range(l,r):
    ok,image=cap.read()
    if j in samples:images.append(base64.b64encode(cv2.imencode('.jpg',image)[1]).decode())
   cap.release()
   msg='本镜依次采样帧号'+str(samples.tolist())+'。按帧号说明景别、人物动作起止、背景相对位置变化、遮挡与运镜假设。可见事实和推断分开，不足写待核，不猜对白。以下为候选运镜分数：'+str(record.get('scores',{}))
   req=http.Request('http://127.0.0.1:11434/api/chat',json.dumps(dict(model=a.vision,stream=False,messages=[dict(role='user',content=msg,images=images)])).encode(),{'Content-Type':'application/json'})
   record['draft']=json.load(http.urlopen(req,timeout=600))['message']['content'];save()
