"""Export only project inputs, app sources and study assets to a private checkout."""
from pathlib import Path
import shutil,sys
root=Path(__file__).resolve().parents[2]
dest=Path(sys.argv[1]).resolve()
assert dest!=root and (dest/'.git').is_dir()
def stage(p):
 f=dest/p.relative_to(root)
 f.parent.mkdir(exist_ok=True,parents=True)
 if not f.exists() or f.stat().st_mtime_ns!=p.stat().st_mtime_ns:shutil.copy2(p,f)
if 'base' in sys.argv:
 for pattern in ['private/vol?/*.txt','private/vol?/*.py','private/vol?/sound/*.mp3','private/vol?/pages/*.webp','private/cd/*.mp3','private/nanami/*.mp3','private/初级1-2*.book.json','private/book_text.json','private/assemble.py','private/from_books.py','private/reader12.*json','private/3a*.html','content/*','tools/*.py','site/*','site/audio/*.mp3','requirements.txt']:
  for p in root.glob(pattern):
   if p.is_file():stage(p)
else:
 for pattern in ['private/textbook/*','private/午间日语-教材版.html','private/spoken/*.mp3']:
  for p in root.glob(pattern):
   if p.is_file():stage(p)
assert not (dest/'private/access.key').exists()

