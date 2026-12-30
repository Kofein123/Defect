import cv2, numpy as np, json, math
S=json.load(open('story.json'))
by={}
def ix(n):
    by[n['id']]=n
    for c in n.get('children',[]): ix(c)
for f in S.values(): ix(f)
L={'s01_ppl':('01','401:779'),'s01_fb':('01','401:780'),'s01_ft':('01','401:781'),'s03_three':('03','401:810'),'s03_mln':('03','401:811'),
's04_vinyl':('04','401:841'),'s04_sleeve':('04','401:862'),'s06_title':('06','401:920'),'s06_line':('06','401:925'),
's09_logo':('09','401:1003'),'s09_sleeve':('09','401:1006'),'s10_cover':('10','401:1015'),'s11_orb1':('11','401:1032'),'s11_fade':('11','401:1051'),'s16_cover':('16','401:1251')}
for i,c in enumerate(['401:878','401:882','401:886','401:890','401:894','401:900','401:904']): L[f's05_c{i+1}']=('05',c)
for i,c in enumerate(['401:926','401:929','401:932','401:935','401:938','401:941','401:944','401:947','401:950']): L[f's06_l{i+1}']=('06',c)
for i,c in enumerate(['401:961','401:962','401:963','401:964','401:969','401:970']): L[f's07_k{i+1}']=('07',c)
for i,c in enumerate(['401:1046','401:1047','401:1048','401:1049','401:1050']): L[f's11_t{i+1}']=('11',c)
for i,c in enumerate(['401:1066','401:1074','401:1076','401:1084']): L['s12_'+['sa','na','sb','nb'][i]]=('12',c)
out={}
refs={}
for n,(k,nid) in L.items():
    nd=by[nid];b=nd['bounds'];r=nd['styles'].get('rotation') or 0
    x,y,w,h=b['x'],b['y'],b['width'],b['height']
    t=math.radians(r);c,s=math.cos(t),math.sin(t)
    pts=[(x+px*c+py*s,y-px*s+py*c) for px,py in [(0,0),(w,0),(0,h),(w,h)]]
    x0,x1=min(p[0] for p in pts),max(p[0] for p in pts);y0,y1=min(p[1] for p in pts),max(p[1] for p in pts)
    im=cv2.imread(f'raw/{n}.png',cv2.IMREAD_UNCHANGED);th,tw=im.shape[:2]
    # clipped-aware estimate
    cx=(max(x0,0)+min(x1,1080))/2; cy=(max(y0,0)+min(y1,1920))/2
    ex,ey=int(cx-tw/2),int(cy-th/2)
    if k not in refs: refs[k]=cv2.imread(f'ref/o{k}.jpg').astype(np.float32)
    ref=refs[k]
    a=im[:,:,3].astype(np.float32)/255; rgb=im[:,:,:3].astype(np.float32)
    if n.startswith('s12') or n=='s01_ppl' and tw>=1080:
        pass
    m=(a>0.97).astype(np.float32)
    if m.sum()<50: m=(a>0.5).astype(np.float32)
    P=500;R=cv2.copyMakeBorder(ref,P,P,P,P,cv2.BORDER_CONSTANT,value=(0,0,0))
    S_=70
    x0w,y0w=ex-S_+P,ey-S_+P
    win=R[y0w:y0w+th+2*S_, x0w:x0w+tw+2*S_]
    res=cv2.matchTemplate(win,rgb,cv2.TM_SQDIFF,mask=cv2.merge([m,m,m]))
    mn,_,loc,_=cv2.minMaxLoc(res)
    bx,by_=loc[0]+x0w-P,loc[1]+y0w-P
    out[n]=dict(x=int(bx),y=int(by_),w=tw,h=th)
    print(f'{n:10s} est({ex},{ey}) found({bx},{by_}) d=({bx-ex},{by_-ey}) err={mn/max(1,m.sum()*3):.0f} size {tw}x{th}')
json.dump(out,open('pos9.json','w'),indent=0)
