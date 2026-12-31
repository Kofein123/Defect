# Собирает ../ng-2027/index.html из frames.json (слои и тексты из Figma) и page.html (стили, движок).
import json,re,os,html,base64,io,math
from PIL import Image
D=os.path.dirname(os.path.abspath(__file__)); OUT=os.path.join(D,'..','ng-2027')
FR=json.load(open(os.path.join(D,'frames.json'),encoding='utf8'))
SEC=[0,7.5,8.5,7.5,7.8,6.5,8.5,9.5,7,8,7,8.5,8,8,6,7.5,7.5,7.5,9.5,0]   # сколько секунд держится слайд 1..19 (0 = не листать)
px=lambda v:f'{round(v,1):g}px'

def box(x,y,w=None,h=None):
    return f'left:{px(x)};top:{px(y)}'+(f';width:{px(w)}' if w else '')+(f';height:{px(h)}' if h else '')
def rgba(c,a):
    c=c.lstrip('#'); return f'rgba({int(c[:2],16)},{int(c[2:4],16)},{int(c[4:6],16)},{a:g})'
def img(name,x,y,w,h,cls,delay=0,extra=''):
    return f'<img class="{cls}" src="a/{name}" alt="" draggable="false" style="{box(x,y,w,h)};--d:{delay}ms{extra}">'

STEP=3; RUNS={}
CONT=json.load(open(os.path.join(D,'contour.json'),encoding='utf8'))   # верхние края букв, посчитаны в браузере по шрифту
def pile(name,x,y,w,h,delay,dur=4200,edge=None):
    """сугроб: в каждом столбике шириной STEP px известно, где снег начинается, где кончается и где под ним край буквы или карточки"""
    key=edge if isinstance(edge,str) else name.replace('.webp','')+('' if edge is None else f'_{edge}'); c=CONT.get(key)
    if key not in RUNS:
        a=Image.open(os.path.join(OUT,'a',name)).convert('RGBA').getchannel('A'); W,H=a.size; q=a.load(); r=[]
        for cx in range(0,W,STEP):
            top=None; mid=min(cx+STEP//2,W-1)
            for yy in range(H+1):
                on=yy<H and q[mid,yy]>6
                if on and top is None: top=yy
                if not on and top is not None:
                    if yy-top>2:
                        if c:
                            col=c['cols'][min(cx//STEP,len(c['cols'])-1)]; e=[v for v in col if top-6<=v<=yy+3]; k=e[0] if e else yy
                        else: k=round(edge*H/h)
                        r+=[cx//STEP,top,yy,max(top+1,min(k,yy))]
                    top=None
        RUNS[key]=[W,H,r]
    return f'<canvas class="pile" data-pile="{key}" data-src="{name}" data-delay="{delay}" data-dur="{dur}" style="{box(x,y,w,h)}"></canvas>'

def shield():
    """верхний край щита (карточка 640x910, снег на ней сдвинут на 31,-25) по самой картинке"""
    a=Image.open(os.path.join(OUT,'a','c15.webp')).convert('RGBA').getchannel('A'); q=a.load(); k=a.size[0]/820; cols=[]
    for X in range(0,580,STEP):
        cx=int((X+1+31+90)*k); cols.append([next((round(y/k-90+25) for y in range(a.size[1]) if q[cx,y]>200),45)])
    return dict(cols=cols)
CONT['sn_card']=shield()

def text(t,cls='up',delay=0,attr='',extra='',inner=None):
    x,y,w,h=t['b']; fs=t['fs']; lh=t['lh'] or fs*(1.24 if t['ff']=='Unbounded' else 1.275)
    ls=t.get('ls') or {}; lv=ls.get('value',0); sp=(f'{lv:g}px' if ls.get('unit')=='PIXELS' else f'{lv/100:g}em') if lv else ''
    st=box(x,y,None if t['nw'] else w)+f';font:{t["w"]} {fs:g}px/{lh:g}px {t["ff"]},sans-serif;color:{t["col"]}'
    if sp: st+=f';letter-spacing:{sp}'
    if t['al']!='LEFT': st+=f';text-align:{t["al"].lower()}'
    if (t.get('op') or 1)<1: st+=f';--o:{t["op"]:g}'
    if t.get('sh'): st+=';text-shadow:'+','.join(f'0 0 {r:g}px {rgba(c,a)}' for r,c,a in t['sh'])
    if inner is None and not attr and cls in('up','pop') and t['fs']>=84 and not t.get('sh'):
        k=-1; o=[]
        for ch in t['c']:
            if ch=='\n': o.append('<br>'); continue
            k+=1; o.append(html.escape(ch,quote=False) if ch==' ' else f'<i style="--n:{k}">{html.escape(ch,quote=False)}</i>')
        cls='lt'; inner=''.join(o)
    if t['c']=='∞': inner='<svg class="inf" viewBox="0 0 46 22" fill="none" stroke="currentColor" stroke-width="5" role="img" aria-label="∞"><path d="M23 11C18 4 14.500 3 11.500 3a8 8 0 0 0 0 16C14.500 19 18 18 23 11S31.500 3 34.500 3a8 8 0 0 1 0 16C31.500 19 28 18 23 11Z"/></svg>'
    body=inner if inner is not None else html.escape(t['c'],quote=False).replace('\n','<br>')
    return f'<div class="t{" nw" if t["nw"] else ""} {cls}" style="{st};--d:{delay}ms{extra}"{attr}>{body}</div>'

def count(t,lang,cls='up',delay=0,dur=1500,extra=''):
    """число считает от нуля; хвост («+», « млн+», « часов») остаётся на месте"""
    m=re.match(r'(\d[\d\s  ,]*\d|\d)(.*)$',t['c'],re.S)
    if not m: return text(t,cls,delay,extra=extra)
    n=int(re.sub(r'\D','',m[1])); suf=m[2]
    return text(t,cls,delay,f' data-count="{n}" data-suf="{html.escape(suf)}" data-delay="{delay}" data-dur="{dur}"',extra)

def flat(l):
    for x in l:
        yield x
        if x['t']=='GROUP' and x.get('ch'): yield from flat(x['ch'])

def slide(k,n):
    dev,lang=k.split('_'); m=dev=='m'; W,H=(1080,1920) if m else (1920,1080)
    L=list(flat(FR[k][n-1])); T=[x for x in L if x['t']=='TEXT']
    by=lambda p:next((x for x in L if x['n'].startswith(p)),None)
    o=[]; add=o.append; A=add
    bgcls='bg zoom' if n in(1,2,10) else 'bg'
    if n<19: A(f'<img class="{bgcls}" src="a/{dev}{n:02d}.webp" alt="" draggable="false">')
    # своё фоновое видео: положите v/bg02_m.mp4 (телефон) и v/bg02_d.mp4 (ПК), то же для bg10, и пересоберите
    v=f'v/bg{n:02d}_{dev}.mp4'
    if os.path.exists(os.path.join(OUT,v)):
        A(f'<video class="bgv" src="{v}" muted loop playsinline preload="metadata" poster="a/{dev}{n:02d}.webp"></video><div class="bgs"></div>')
    A('<div class="c">')
    std=lambda ts,d0=250,step=130,cls='up':[A(text(t,cls,d0+i*step)) for i,t in enumerate(sorted(ts,key=lambda t:(t['b'][1],t['b'][0])))]
    name=lambda s:[t for t in T if t['n'].startswith(s)]
    if n==1:
        A(text(name('Title/2027')[0],'pop',300)); c=by('cap2027'); A(pile(f'cap2027_{dev}.webp',*c['b'],1000))
        A(text([t for t in T if t['n']=='Title'][0],'up',700)); A(text(name('Sub')[0],'up',950))
    elif n==2:
        A(text(name('Title')[0],'pop',250)); r=sorted([t for t in T if t['n']!='Title'],key=lambda t:t['b'][1])
        for i,t in enumerate(r): A(text(t,'up',700+(i//2)*700+(i%2)*160))
    elif n==3:
        A(text(name('Title/2026')[0],'pop',250))
        for i,s in enumerate(('Снег на 2026 · 1','Снег на 2026 · 2')): c=by(s); A(pile(f'sn_2026{"ab"[i]}.webp',*c['b'],850+i*300,edge=f'sn_2026{"ab"[i]}_{dev}'))
        A(f'<img class="full" src="a/f_{dev}.webp" alt="" draggable="false">')
        std([t for t in T if t['n']!='Title/2026'],500,180)
    elif n==4:
        A(count(name('Value/24')[0],lang,'pop',250,1100)); c=by('cap24'); A(pile(f'cap24_{dev}.webp',*c['b'],1350))
        std([t for t in T if t['n']!='Value/24'],700,200)
    elif n==5:
        c=by('Vector (Stroke)') or by('Group 36'); x,y=c['b'][:2]; A(img('three.webp',x-105,y-120,769,1010,'pop glow',250))
        if lang=='ru': g=by('Group 36')['b']; A(img('mln.svg',g[0]+520,g[1]+660,468.8,92.4,'up',750))
        std(T,900,200)
    elif n==6:
        v=by('Vinyl')['b']; s=by('Sleeve')['b']
        A(f'<div class="vin" style="{box(*v)};--d:650ms">'+f'<img class="spin" src="a/vinyl.webp" alt="" draggable="false"></div>')
        A(img(f'sleeve_{lang}.webp',s[0]-32,s[1]-26,590,590,'left',200)); c=by('Снег на обложке')['b']; A(pile('sn_sleeve.webp',*c,1000,edge=round(s[1]-c[1])))
        # строки релизов появляются по одной
        G={t['n'].split('/')[1]:t for t in T if t['n'].startswith('Track')}
        for i in range(5):
            for key in ('nums','titles','subs','dates'):
                t=dict(G[key]); t['c']=t['c'].split('\n')[i]; b=list(t['b']); b[1]+=i*140; t['b']=b
                A(text(t,'right' if key!='dates' else 'fade',700+i*420+{'nums':0,'titles':60,'subs':160,'dates':350}[key]))
    elif n==7:
        A(text([t for t in T if t['n']=='Title'][0],'up',150))
        cells=[x for x in L if x['n'].startswith('Cell')]; cells.sort(key=lambda x:{'Q':0}.get(x['n'][5],int(re.sub(r'\D','',x['n'])[:2] or 1)))
        for i,c in enumerate(cells):
            x,y,w,h=c['b']; d=450+i*380; tx=[t for t in c['ch'] if t['t']=='TEXT']
            if c['n'].startswith('Cell 10'):
                A(f'<div class="cell big pop" style="{box(x,y,w,h)};--d:{d+300}ms">'+img(f'oct_{dev}.webp',-70,-70,w+140,h+140,'')+''.join(text(t,'') for t in tx)+'</div>')
                s=by('Снег на карточке')['b']; A(pile('sn_oct.webp',*s,d+900,edge=round(y-s[1])))
            else: A(f'<div class="cell up" style="{box(x,y,w,h)};--d:{d}ms">'+''.join(text(t,'') for t in tx)+'</div>')
    elif n==8:
        c=by('Component 1')['b']; A(img('map.webp',*c,'pop mapg',900))
        A(count(name('Value/50+')[0],lang,'pop',250,1200)); std([t for t in T if not t['n'].startswith('Value')],650,250)
    elif n==9:
        A(text(T[0] if T[0]['n']=='Title' else name('Title')[0],'up',200))
        s=lambda a:math.sin(math.radians(a))
        for i,(p,f,a,w,h,ox,oy) in enumerate((('{FB','n1.webp',-1.7,555,185,0,0),('{23','n2.webp',.49,632,101,0,0),('Clip photo',f'pres_{lang}.webp',3,590,515,40,22),('{CF','n3.webp',-2.33,1022,208,0,0),('{A6','n4.webp',.68,864,279,0,0))):
            x,y,bw,bh=by(p)['b']; x,y=(x-bh*s(-a),y) if a<0 else (x,y-bw*s(a))
            A(img(f,x-ox,y-oy,w,h,'slam',[700,1500,2300,3900,3100][i],f';--r:{[-9,7,10,8,-7][i]}deg'))
    elif n==10:
        b=by('Progress bar')['b']; A(f'<div class="track fade" style="{box(*b)};--d:900ms"><i style="width:{px(800)}"></i></div>')
        for i,p in enumerate(('Title 1','Title 2','Progress/title')): A(text(name(p)[0],'up',250+i*200))
        A(count(name('Progress/pct')[0],lang,'fade',1300,2600)); A(text(name('Progress/found')[0],'up',3700))
    elif n==11:
        p=by('Group 1')['b']; s=by('Sleeve')['b']; c=by('Снег на обложке')['b']
        A(f'<div class="vin plov" style="{box(p[0],p[1],400,400)};--d:650ms"><img class="spin slow" src="a/plov.webp" alt="" draggable="false"></div>')
        A(img('sleeve_tau.webp',s[0]-32,s[1]-26,590,590,'left',200)); A(pile('sn_sleeve.webp',*c,1000,edge=round(s[1]-c[1])))
        A(text(name('Title')[0],'pop',800))
        for i in range(3): A(text(name(['Stats labels','Stats label 2','Stats label 3'][i])[0],'up',1200+i*450)); A(count(name(f'Stats value {i+1}')[0],lang,'up',1300+i*450,1000))
        A(text(name('Bottom')[0],'up',2900))
    elif n==12:
        c=by('Cover')['b']; s=by('Снег на обложке')['b']; r=by('Progress track')['b']; q=by('Progress knob')['b']
        A(img('cover.webp',c[0]-90,c[1]-70,760,760,'pop',250)); A(pile('sn_cover.webp',*s,900,edge=round(c[1]-s[1])))
        A(f'<div class="play fade" style="{box(*r)};--d:900ms"><i></i><b style="--w:{px(r[2])}"></b></div>')
        for i,p in enumerate(('Kicker','Title','Sub')): A(text(name(p)[0],'up',200+i*350))
        A(text(name('Time left')[0],'fade',1000,' data-clock="4200" data-delay="1100"')); A(count(name('Time total')[0],lang,'up',1200,3800))
    elif n==13:
        c=by('Orb')['b']; A(img('orb.webp',c[0]-100,c[1]-100,623,623,'pop float',250)); A(text(name('Title')[0],'up',400))
        r=sorted([t for t in T if t['n']!='Title'],key=lambda t:(t['b'][1]//200,t['b'][0],t['b'][1]))
        g=lambda p,j:sorted(name(p),key=lambda t:t['b'][1])[j]
        for i,(a,b) in enumerate(((g('L labels',0),g('L values',0)),(name('R labels')[0],name('R values')[0]),(g('L labels',1),g('L values',1)))):
            A(text(a,'up',800+i*650)); A(count(b,lang,'up',900+i*650,1500) if i<2 else text(b,'urg',900+i*650))
    elif n==14:
        x,y=by('Shard A · фото')['b'][:2]; hero=sorted(name('Hero'),key=lambda t:t['b'][1])
        A(img('sha.webp',x,y,1080,1350,'shA',700)); A(img('nea.webp',x,y,1080,1350,'shA neon',700)); A(img('shb.webp',x,y,1080,1350,'shB',1050)); A(img('neb.webp',x,y,1080,1350,'shB neon',1050))
        A(text(hero[0],'pop',200)); A(text(hero[1],'pop',450)); A(text(name('Label')[0],'up',900))
    elif n in(15,16,17):
        c=by('FC card'); x,y=c['b'][:2]; tx=[t for t in c['ch'] if t['t']=='TEXT']
        inner=img(f'c{n}.webp',-90,-90,820,1090,'')+''.join(count(t,lang,'',1100,900) if re.search('Rating|value',t['n']) and t['c'].isdigit() else text(t,'') for t in tx)
        s=by('Снег на щите')['b']; snow=pile('sn_card.webp',s[0]-x,s[1]-y+7,s[2],s[3],1500,edge='sn_card')
        A(f'<div class="fl" style="{box(x,y,640,910)}"><img class="bk" src="a/back.webp" alt="" draggable="false"><div class="fr">{inner}</div>{snow}</div>'); std([t for t in T if t['n'] in('Title','Caption')],1500,250)
    elif n==18:
        c=by('Cover')['b']; k2=c[2]/340; b=c[0]-c[3]*math.sin(math.radians(4)); A(img('eur.webp',b-80,c[1]-80,c[2]*(math.cos(math.radians(4))+math.sin(math.radians(4)))+160,None,'pop',500))
        A(text(name('Title')[0],'pop',200))
        for i in range(6):
            a,b=name(f'S{i+1}/label')[0],name(f'S{i+1}/value')[0]; d=700+[0,2,4,1,3,5][i]*350
            A(text(a,'up',d)); A(count(b,lang,'up',d+80,1000) if b['c'][0].isdigit() else text(b,'up',d+80))
        A(text(name('Thanks')[0],'up',3000))
    elif n==19:
        tiles=[x for x in L if x['t']=='RECTANGLE' and x['n']!='Shade']; cols={}
        SRC=[('video_1','V1'),('video_2','V2'),('video_3','V3'),('video_4','V4'),('IMG_4243','t6590'),('image 3','t6591'),('image 4','t6594'),('5488','t6592'),('tree','ttree'),('07_','t6595'),('05_наг','t6597'),('06_','t6598'),('05_вруч','t6599'),('09_','t6601'),('11_','t6602')]
        for x in tiles: cols.setdefault(round(x['b'][0]),[]).append(x)
        A('<div class="mos">'); j=0
        for ci,cx in enumerate(sorted(cols)):
            A(f'<div class="col" style="--s:{[-150,-60,-190,-90,-130][ci]}px;--t:{[17,21,15,23,19][ci]}s">')
            for x in sorted(cols[cx],key=lambda x:x['b'][1]):
                s=next(v for p,v in SRC if x['n'].startswith(p)); st=f'{box(*x["b"])};--d:{150+(j*7%15)*110}ms'; j+=1
                if s[0]=='V': A(f'<video class="tile" style="{st}" src="v/team{s[1]}.mp4" poster="v/team{s[1]}.jpg" muted loop playsinline preload="metadata"></video>')
                else: A(f'<img class="tile" style="{st}" src="a/{s}.webp" alt="" draggable="false">')
            A('</div>')
        A('</div><div class="shade"></div>')
        t1,t2=name('Title 1')[0],name('Title 2')[0]; A(text(t1,'up',1700)); A(text(t2,'pop',2000))
        ax,ay=(80,1778) if m else (1240,890)
        again,other=('Смотреть заново','English') if lang=='ru' else ('Watch again','Русский')
        A(f'<div class="links fade" style="left:{ax}px;top:{ay}px;--d:2600ms"><button type="button" data-act="again">{again}</button><button type="button" data-act="lang">{other}</button></div>')
    A('</div>'); LEAD=300   # камера доезжает, потом всё появляется
    o=[re.sub(r'(--d:|data-delay=")(\d+)',lambda m:m[1]+str(int(m[2])+LEAD),x) for x in o]
    return f'<section class="s s{n:02d}" data-n="{n}" data-ms="{int(SEC[n]*1000)}">'+''.join(o)+'</section>'

def tiny(dev,n):
    n=n if n<19 else 14
    im=Image.open(os.path.join(OUT,'a',f'{dev}{n:02d}.webp')).convert('RGB').resize((9,16) if dev=='m' else (16,9),Image.BOX)
    b=io.BytesIO(); im.save(b,'WEBP',quality=70); return 'data:image/webp;base64,'+base64.b64encode(b.getvalue()).decode()

page=open(os.path.join(D,'page.html'),encoding='utf8').read()
tpl=''.join(f'<template id="{k}">'+'\n'.join(slide(k,n) for n in range(1,20))+'</template>\n' for k in FR)
page=page.replace('<!--SLIDES-->',tpl).replace('/*TINY*/{}',json.dumps({d:[tiny(d,n) for n in range(20)] for d in 'md'}))
page=page.replace('/*RUNS*/{}',json.dumps(RUNS,separators=(',',':')))
logo=open(os.path.join(D,'logo.svg'),encoding='utf8').read(); page=page.replace('<!--LOGO-->',re.sub(r'<\?xml.*?\?>','',logo))
open(os.path.join(OUT,'index.html'),'w',encoding='utf8').write(page); print('готово',len(page)//1024,'КБ')
miss=[f for f in set(re.findall(r'(?:src|poster)="((?:a|v)/[^"]+)"',page)) if not os.path.exists(os.path.join(OUT,f))]; print('нет файлов:',miss)
