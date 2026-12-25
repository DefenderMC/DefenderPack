"""Checks the folder pack and puts it into DefenderPack.zip:  python make_zip.py     Needs only Python 3."""
import hashlib,json,os,re,zipfile
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(HERE)
def check(files):
    bad=[]
    for n,d in files.items():
        if not n.endswith(('.json','.mcmeta')): continue
        j=json.loads(d)
        if n=='assets/stalin/sounds.json':
            bad+=[s for v in j.values() for s in(x if isinstance(x,str) else x['name'] for x in v['sounds']) if f'assets/stalin/sounds/{s[7:]}.ogg' not in files]; continue
        for k in re.findall(r'"stalin:([\w/.]+)"',json.dumps(j)):
            if not any(c in files for c in(f'assets/stalin/textures/{k}.png',f'assets/stalin/textures/{k}',f'assets/stalin/models/{k}.json')): bad.append((n,k))
        for e in j.get('elements',[]):
            if any(v<-16 or v>32 for v in e['from']+e['to']): bad.append((n,'too big'))
    assert not bad,('missing or wrong',bad[:9])
def write(files,out=os.path.join(ROOT,'DefenderPack.zip')):
    with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for n in sorted(files): z.writestr(zipfile.ZipInfo(n,(2026,1,1,0,0,0)),files[n],zipfile.ZIP_DEFLATED)
    b=open(out,'rb').read(); print(len(files),'files,',len(b)//1024,'KB, sha1',hashlib.sha1(b).hexdigest())
if __name__=='__main__':
    P=os.path.join(ROOT,'pack'); files={os.path.relpath(os.path.join(a,f),P).replace(os.sep,'/'):open(os.path.join(a,f),'rb').read() for a,_,F in os.walk(P) for f in F}
    check(files); write(files)
