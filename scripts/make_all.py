"""Makes the whole texture pack again:  python make_all.py [--sounds]
It writes ../pack, ../tables and ../DefenderPack.zip. Needs Python 3, Pillow and numpy. With --sounds also scipy, and ffmpeg with libvorbis and flite."""
import json,os,shutil,subprocess,sys,time,zipfile
HERE=os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE); sys.path.insert(0,HERE)
import make_zip
FORMATS=(97,120)                                       # resource pack formats of the game versions it is made for
def run(*a):
    t=time.time(); subprocess.run([sys.executable,*a,*(['--sounds'] if '--sounds' in sys.argv else [])],check=True,env={**os.environ,'PYTHONPATH':HERE}); print('done:',' '.join(a),round(time.time()-t),'s',flush=True)
if __name__=='__main__':
    shutil.rmtree('build',ignore_errors=True); os.makedirs('../tables',exist_ok=True)
    for f in('radio.py','radio_screen.py','music.py','printer.py','safe.py'): run(f)
    if '--sounds' in sys.argv:
        for m in('make_train_sounds','make_whoosh','make_announcements'): subprocess.run([sys.executable,'-m','train.'+m],check=True)
    run('-m','train.make_train_pack')
    def together(*names):                                  # they take the longest
        P=[subprocess.Popen([sys.executable,'-m',m],env={**os.environ,'PYTHONPATH':HERE}) for m in names]; assert not any([p.wait() for p in P]),names
    together('power.make_house','power.make_towers'); run('-m','power.make_plant'); together('power.make_cables','power.make_yard','power.make_depot','power.make_lamps','lift.make_lift')
    S='assets/stalin/sounds.json'; files={}; sounds={}
    for part in('radio','safe','train','lift'):               # every feature has its own files. Writing a name twice is an error
        for a,_,F in os.walk('build/'+part):
            for f in F:
                p=os.path.join(a,f); q=os.path.relpath(p,'build/'+part).replace(os.sep,'/'); d=open(p,'rb').read()
                if q==S: j=json.loads(d); assert not set(j)&set(sounds); sounds.update(j); continue
                assert q not in files,q; files[q]=d
    files[S]=json.dumps(sounds,indent=1).encode()
    # The dogs are kept as they are, see pets/make_pets.py
    for a,_,F in os.walk('../pack'):
        for f in F:
            q=os.path.relpath(os.path.join(a,f),'../pack').replace(os.sep,'/')
            if '/pets_' in q or '/pets/' in q: files[q]=open(os.path.join(a,f),'rb').read()
    files['pack.mcmeta']=json.dumps({"pack":{"description":"DefenderPack","min_format":FORMATS[0],"max_format":FORMATS[1]}},indent=2).encode()
    # The same pack, but smaller and faster for the game
    make_zip.write(files,'build/big.zip'); run('light/make_light.py','build/big.zip','build/small.zip'); z=zipfile.ZipFile('build/small.zip'); files={n:z.read(n) for n in z.namelist()}; z.close()
    make_zip.check(files); shutil.rmtree('../pack',ignore_errors=True)
    for n,d in files.items(): os.makedirs(os.path.dirname('../pack/'+n) or '.',exist_ok=True); open('../pack/'+n,'wb').write(d)
    make_zip.write(files); shutil.rmtree('build')
