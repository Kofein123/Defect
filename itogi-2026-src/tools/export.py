# usage: export.py outdir name1 name2 ...  (names map to exports in order of latest screenshot file)
import sys,json,base64,glob,os
f=sorted(glob.glob('/tmp/claude-tool-results/*/*get_screenshot*.txt'),key=os.path.getmtime)[-1]
d=json.load(open(f)); out=sys.argv[1]; os.makedirs(out,exist_ok=True)
for e,n in zip(d['exports'],sys.argv[2:]):
    p=os.path.join(out,n); open(p,'wb').write(base64.b64decode(e['base64'])); print(p,e['width'],e['height'],e['nodeName'])
