"""Compile checked, personal transcriptions into an offline reader pack."""
import re, json, base64, asyncio, sys, io
from PIL import Image
from voice import ROOT, key, synthesize
def spoken(jp):
    clean=re.sub(r'\{[^}]*\}|[　…［］]','',jp)
    return re.sub(r'か。$','か？',clean)
def uri(data,typ):
    return 'data:'+typ+';base64,'+base64.b64encode(data).decode('ascii')
def image(path):
    img=Image.open(path)
    img.thumbnail((1900,2700))
    b=io.BytesIO()
    img.convert('RGB').save(b,format='JPEG',quality=90)
    return uri(b.getvalue(),'image/jpeg')
async def generate(manifest):
    f=ROOT/'private'/manifest
    pack=json.loads(f.read_text('utf8'))
    folder=f.parent/'nanami'
    for lesson in pack['books']:
        if 'transcript' in lesson:
            lesson['lines']=[]
            for row in (f.parent/lesson.pop('transcript')).read_text('utf8').splitlines():
                if row.strip():
                    group,role,jp,cn=row.split('|')
                    lesson['lines'].append(dict(group=int(group),role=role,jp=jp,cn=cn))
        for page in lesson.get('pages',[]):
            page['image']=image(f.parent/page.pop('file'))
        answers={}
        for a in lesson.pop('answers',[]):
            if a['ref'] in answers:raise ValueError('Duplicate answer '+a['ref'])
            answers[a['ref']]=a
        for q in lesson.get('questions',[]):
            if q['ref'] in answers:
                a=answers.pop(q['ref'])
                if not a.get('source'):raise ValueError('Missing answer source')
                q.update(answer=a['answer'],source=a['source'])
        if answers:raise ValueError('Unmatched answers '+str(list(answers)))
        lines=lesson.get('lines',[])
        await synthesize([spoken(i['jp']) for i in lines],folder)
        for line in lines:
            data=(folder/(key(spoken(line['jp']))+'.mp3')).read_bytes()
            line['clip']=uri(data,'audio/mpeg')
        print(lesson['lesson'],len(lines),'lines',len(lesson.get('questions',[])),'questions')
    (f.parent/(f.stem+'.book.json')).write_text(json.dumps(pack,ensure_ascii=False,separators=(',',':')),encoding='utf8')
if __name__=='__main__':asyncio.run(generate(sys.argv[1]))
