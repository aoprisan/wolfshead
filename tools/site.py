"""Build the published site into _site/, listing every file in the service worker so the game plays offline."""
import hashlib,json,pathlib,shutil
R=pathlib.Path(__file__).resolve().parent.parent;O=R/'_site'
shutil.rmtree(O,ignore_errors=True);O.mkdir()
for f in [*R.glob('*.js'),*(R/n for n in ('index.html','manifest.webmanifest','models.json','moves.json','credits.txt'))]:shutil.copy(f,O)
for d in ('tex','vendor','fonts','icons'):shutil.copytree(R/d,O/d)
F=sorted(p for p in O.rglob('*') if p.is_file());h=hashlib.sha256()
for p in F:h.update(p.relative_to(O).as_posix().encode()+b'\0'+p.read_bytes())
L=['./']+[n for p in F if (n:=p.relative_to(O).as_posix()) not in('sw.js','index.html') and p.suffix!='.txt']
s=(O/'sw.js').read_text();t=s.replace("VERSION = '', FILES = []",f"VERSION = '{h.hexdigest()[:12]}', FILES = {json.dumps(L)}")
assert s!=t,'sw.js: VERSION and FILES not found'
(O/'sw.js').write_text(t);print(len(L),'files offline,',round(sum(p.stat().st_size for p in F)/1e6,1),'MB, version',h.hexdigest()[:12])
