"""Offline synthetic test. No user media or model weights required."""
import json, subprocess, sys, tempfile
from pathlib import Path
with tempfile.TemporaryDirectory() as tmp:
    video = Path(tmp)/'test.mp4'
    out = Path(tmp)/'result'
    subprocess.run(['ffmpeg','-v','error','-f','lavfi','-i','testsrc2=size=480x270:rate=30:duration=2','-c:v','libx264',str(video)],check=True)
    subprocess.run([sys.executable,str(Path(__file__).with_name('run.py')),str(video),str(out)],check=True)
    data = json.loads((out/'motion.json').read_text(encoding='utf8'))
    assert len(data['frames']) == 60 and any(data['frames'])
    assert data['cuts'][0] == 0 and (out/'preview.mp4').stat().st_size
    page = (out/'index.html').read_text(encoding='utf8')
    assert 'MOVIE64' not in page and 'DATAJSON' not in page
    print('PASS jingxu-02 60 frames')
