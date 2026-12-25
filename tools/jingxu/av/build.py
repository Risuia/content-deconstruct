"""Build a standalone Jingxu review. python build.py result_folder NEW.html [annotations.json]"""
from pathlib import Path
import json,base64,sys,subprocess,numpy as np
root=Path(sys.argv[1]);video=root/'preview.mp4'
d=json.loads((root/'motion.json').read_text(encoding='utf8'))
n=len(d['frames']); assert d['fps']==30 and d['cuts'][0]==0
a=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',str(video),'-vn','-ac','2','-ar','12000','-f','f32le','-']),np.float32)
p=np.pad(a[:n*800],(0,max(0,n*800-len(a)))).reshape(n,400,2)
energy=(p*p).mean((1,2))
def log(x):return np.round(10*np.log10(x+1e-10),1).tolist()
low=[];db=[]
for j in range(0,n,15):
 x=p[j:j+15].reshape(-1,2);s=(abs(np.fft.rfft(x*np.hanning(len(x))[:,None],axis=0))**2).sum(1)
 low.append(round(100*s[:int(len(x)/60)].sum()/(s.sum()+1e-20)));db.append(log((x*x).mean()))
m=json.loads(Path(sys.argv[3]).read_text(encoding='utf8')) if len(sys.argv)>3 else {}
m.update(cuts=d['cuts'],frames=[[x[2],x[3]] if x else None for x in d['frames']],db=db,low=low,vol=log(energy),notes=d.get('notes',{}))
m.setdefault('chapters',[[0,'全片']])
for key in ['groups','speech','beat','subs','segments']:m.setdefault(key,[])
template=Path(__file__).with_name('review.html').read_text(encoding='utf8')
with open(sys.argv[2],'x',encoding='utf8') as f:f.write(template.replace('AV64',base64.b64encode(video.read_bytes()).decode()).replace('AVJSON',json.dumps(m,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')))
