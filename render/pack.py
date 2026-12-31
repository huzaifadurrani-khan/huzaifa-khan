# Turns the rendered PNG frames into the web pictures. usage: pack.py <seq folder> <public/seq folder>
import sys,glob,os
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
src,dst=sys.argv[1:3]
for o,q in(('land',76),('port',74)):
    os.makedirs(f'{dst}/{o}',exist_ok=True);F=[f for f in sorted(glob.glob(f'{src}/{o}-hi/[0-9]*.png'))]
    def one(f):
        t=f'{dst}/{o}/{os.path.basename(f)[:-4]}.webp'
        if not os.path.exists(t) or os.path.getmtime(t)<os.path.getmtime(f): Image.open(f).convert('RGB').save(t,quality=q,method=6)
        return os.path.getsize(t)
    with ThreadPoolExecutor(4) as x: S=list(x.map(one,F))
    print(o,len(S),'pictures',round(sum(S)/1e6,2),'MB, largest',max(S or [0])//1024,'KB')
