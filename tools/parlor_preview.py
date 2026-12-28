# a private copy of the parlor page for Marie's phone: same code and files, without the house's notebook, bar and keys
import os, re, shutil
R='/home/claude/petunias-peculiarium/'; O='/home/claude/petunias-peculiarium/../scratch/preview/'; O=os.path.normpath(O)+'/'
shutil.rmtree(O, ignore_errors=True); os.makedirs(O+'assets')
shutil.copytree(R+'assets/parlor-baked', O+'assets/parlor-baked'); os.makedirs(O+'assets/vendor')
shutil.copytree(R+'assets/vendor/three', O+'assets/vendor/three')
for f in ('sky.js','sky-stars.js'): shutil.copy(R+'assets/'+f, O+'assets/'+f)
h=open(R+'lab/parlor-baked.html').read()
h=re.sub(r'<title>.*?</title>', '<title>Front parlor test copy</title>\n  <meta name="claude:search" content="A private test copy of a Victorian front parlor in 3D: a live fire, a mirror, a street window, a parlor organ and a tea table. Drag to look round, tap the floor to walk, tap things to hear about them, and switch the lamps. A Numbers button measures how fast the device draws it.">', h)
h=h.replace('  <meta name="robots" content="noindex, nofollow">\n','').replace('  <base href="../">\n','')
h=re.sub(r'  <script src="assets/(keep|curios|fullscreen|bar)\.js[^\n]*\n','',h)
h=re.sub(r'    <a (data-out )?href[^\n]*\n','',h)
h=h.replace('private test</span>','test copy</span>').replace('id="pb-straight" data-straighten hidden','id="pb-straight" hidden').replace('    <button type="button" id="pb-nb"','    <button type="button" onclick="document.getElementById(\'pb-straight\').click()">Back to the door</button>\n    <button type="button" id="pb-nb"')
h=h.replace('bottom: 84px','bottom: 150px')
open(O+'index.html','w').write(h)
p=O+'assets/parlor-baked/room.js'; s=open(p).read(); s2=s.replace("let curator = false; try { curator = localStorage.getItem('pec-curator') === '1'; } catch (e) {}","const curator = true;"); assert s!=s2; open(p,'w').write(s2)
for d,_,fs in os.walk(O):
    for f in fs: print(os.path.relpath(os.path.join(d,f),O), os.path.getsize(os.path.join(d,f)))
