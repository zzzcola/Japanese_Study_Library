from pathlib import Path
import imageio_ffmpeg as ff,subprocess,zipfile,concurrent.futures
home=Path(__file__).resolve().parents[1]
folder=home/'cd';folder.mkdir(exist_ok=True)
def task(it):
 name,raw=it
 if not name.exists():subprocess.run([ff.get_ffmpeg_exe(),'-loglevel','error','-nostdin','-y','-i','-','-ac','1','-ar','24000','-b:a','48k',str(name)],input=raw,check=True)
def alltracks():
 for i,zipname in enumerate(['230020.zip','240020.zip'],1):
  with zipfile.ZipFile(home/zipname) as z:
   for t,n in enumerate(sorted(z.namelist()),1):
    yield folder/f'{i}-{t}.mp3',z.read(n)
with concurrent.futures.ThreadPoolExecutor(4) as pool:list(pool.map(task,alltracks()))
print(len(list(folder.glob('*.mp3'))))
