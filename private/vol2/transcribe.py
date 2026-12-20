from faster_whisper import WhisperModel
from pathlib import Path
from zipfile import ZipFile
import io,json,subprocess,numpy as np,imageio_ffmpeg
root=Path(__file__).resolve().parent
model=WhisperModel('small',device='cpu',compute_type='int8',cpu_threads=8)
print('ready',flush=True)
data=json.loads((root.parent.parent/'content/links.json').read_text('utf8'))
z=ZipFile(root.parent/'240020.zip')
names=sorted(z.namelist())
for n in range(26,51):
 for i in data[str(n)]['tracks'][1:]:
  target=root/f'track{i}.txt'
  if target.exists():continue
  raw=subprocess.check_output([imageio_ffmpeg.get_ffmpeg_exe(),'-v','error','-i','-','-ar','16000','-ac','1','-f','f32le','-'],input=z.read(names[i-1]))
  seg,_=model.transcribe(np.frombuffer(raw,dtype='float32').copy(),language='ja',beam_size=3,condition_on_previous_text=False,vad_filter=True)
  target.write_text('\n'.join(f'{q.start:.1f} {q.text}' for q in seg),'utf8')
  print(i,target.stat().st_size,flush=True)

