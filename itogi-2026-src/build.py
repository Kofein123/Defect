import os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
import json, html, re
S = json.load(open('story.json'))
P = json.load(open('pos9.json'))
N = 17
BY = {}
def ix(n):
    BY[n['id']] = n
    for c in n.get('children', []): ix(c)
for f in S.values(): ix(f)

def col(hexc, op=1):
    h = hexc.lstrip('#'); r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    return hexc if op >= .999 else f'rgba({r},{g},{b},{op:.2f})'

def tstyle(n, top=None, lh=None, left=None):
    st = n['styles']; b = n['bounds']
    fam = st['fontFamily']; w = st['fontWeight']; sz = st['fontSize']
    L = st['lineHeight']
    if lh is not None: lhs = f'{lh}px'
    elif L.get('unit') == 'PIXELS': lhs = f"{L['value']}px"
    else: lhs = '1.24' if fam == 'Unbounded' else '1.28'
    ls = st['letterSpacing']; lsv = ls.get('value', 0) or 0
    lspx = lsv if ls['unit'] == 'PIXELS' else lsv * sz / 100
    f = st['fills'][0]
    s = [f"left:{(b['x'] if left is None else left):.0f}px", f"top:{(b['y'] if top is None else top):.0f}px",
         f"font:{w} {sz}px/{lhs} {fam}", f"color:{col(f['color'], f.get('opacity', 1))}"]
    if lspx: s.append(f'letter-spacing:{lspx:g}px')
    if st['textAutoResize'] == 'WIDTH_AND_HEIGHT': s.append('white-space:nowrap')
    else: s.append(f"width:{b['width']:.0f}px")
    al = st['textAlignHorizontal']
    if al == 'CENTER': s.append('text-align:center')
    if al == 'RIGHT': s.append('text-align:right')
    sh = [f"0 0 {e['radius']}px {col(e['color'], e['opacity'])}" for e in st.get('effects', []) if e['type'] == 'DROP_SHADOW' and e.get('visible', True)]
    if sh: s.append('text-shadow:' + ','.join(sh))
    return ';'.join(s)

def words(txt, d0, step=.07):
    out = []; k = 0
    for line in txt.split('\n'):
        ws = []
        for w in line.split(' '):
            if not w: continue
            ws.append(f'<span class="w"><i style="animation-delay:{d0 + step * k:.2f}s">{html.escape(w)}</i></span>'); k += 1
        out.append(' '.join(ws))
    return '<br>'.join(out)

def T(nid, anim='up', delay=0.0, extra='', inner=None, attrs='', cls='', **kw):
    n = BY['401:' + str(nid)] if isinstance(nid, int) else BY[nid]
    if anim == 'words':
        txt = words(inner if inner is not None else n['characters'], delay)
        return f'<div class="L show {cls}" style="{tstyle(n, **kw)};{extra}" {attrs}>{txt}</div>'
    txt = inner if inner is not None else html.escape(n['characters']).replace('\n', '<br>')
    dl = f'animation-delay:{delay}s;' if delay else ''
    return f'<div class="L {anim} {cls}" style="{tstyle(n, **kw)};{dl}{extra}" {attrs}>{txt}</div>'

def HDR(logo, cnt, num, d=.25, unb=False):
    c = T(cnt, 'fade', d) if num is None else T(cnt, 'fade', d, inner=f'{num:02d} / {N}')
    return T(logo, 'fade', d) + '\n' + c

def IMG(name, cls='', delay=0.0, extra='', alt=''):
    p = P[name]
    st = f"left:{p['x']}px;top:{p['y']}px;width:{p['w']}px;height:{p['h']}px;{f'animation-delay:{delay}s;' if delay else ''}{extra}"
    return f'<img class="L {cls}" style="{st}" src="a/{name}.webp" alt="{alt}">'

def BG(s):
    return f'<img class="L bgin abs" style="left:0;top:0;width:1080px;height:1920px" src="a/b{s}.jpg" alt="">'

def sec(num, d, body, css='', bgc='#16123f'):
    return f'''<!-- {num:02d} -->
<style>.s{num:02d}{{background:{bgc}}}{css}</style>
<section class="slide s{num:02d}" data-d="{d}" data-bg="a/b{num:02d}.jpg">
{BG(f"{num:02d}")}
{body}
</section>'''

SL = []
# 01
SL.append(sec(1, 7500, f'''
<div class="L y26" style="{tstyle(BY['401:778'])}">2026</div>
{IMG('s01_ppl','ppl')}
{IMG('s01_fb','fade')}
{IMG('s01_ft','fade',extra='opacity:.22')}
{T(786,'up',1.1)}
{T(782,'words',1.35)}
{T(783,'up',1.75)}
{HDR(787,788,1)}''', css='''
.on.s01 .y26{animation:s01y 1.3s .35s cubic-bezier(.2,1.1,.3,1) both,glow 3.2s 1.8s ease-in-out infinite}
.s01 .ppl{opacity:1}
.on.s01 .ppl{animation:none}
.on.s01 .bgin{animation:fade .5s both}''', bgc='#1f1f1f'))
# 02
SL.append(sec(2, 6500, f'''
{T(794,'up',.2)}
{T(795,'n24',0,inner='0',attrs='data-count="24" data-dur="1500" data-delay="350"')}
{T(796,'slr',0)}
{T(797,'words',1.8,step=.05) if False else T(797,'words',1.8)}
{HDR(792,793,2)}''', css='''
.on.s02 .n24{animation:s01y 1.3s .35s cubic-bezier(.2,1.1,.3,1) both,glow2 3.2s 2s ease-in-out infinite}
.on.s02 .slr{animation:s03m .9s 1.3s cubic-bezier(.2,1.2,.3,1) both}'''))
# 03
SL.append(sec(3, 6500, f'''
{IMG('s03_three','three',alt='3')}
<div class="L tick" style="left:600px;top:640px" data-count="3000000" data-dur="1500" data-delay="300" data-fmt="sp">0</div>
{IMG('s03_mln','mln',alt='млн+')}
{T(816,'words',1.9)}
{HDR(817,818,3)}''', css='''
.on.s03 .three{animation:led 1.5s .3s steps(22,end) both,flick .5s 1.8s steps(2) 2,breathe 3s 2.4s ease-in-out infinite}
.on.s03 .mln{animation:s03m .9s 1.5s cubic-bezier(.2,1.2,.3,1) both}
.s03 .tick{font:700 48px/1 Unbounded;color:var(--lav)}
.on.s03 .tick{animation:tick 1.6s .3s both}'''))
# 04 vinyl
tn, tt, ts = BY['401:867'], BY['401:868'], BY['401:869']
rows = []
for k in range(5):
    d = 1.5 + .16 * k
    rows.append(T(867, 'up', d, inner=tn['characters'].split('\n')[k], top=970 + 140 * k, lh=140))
    rows.append(T(868, 'up', d + .04, inner=html.escape(tt['characters'].split('\n')[k].strip()), top=960 + 140 * k, lh=140, extra='white-space:nowrap'))
    rows.append(T(869, 'up', d + .08, inner=html.escape(ts['characters'].split('\n')[k].strip()), top=1023 + 140 * k, lh=140, extra='white-space:nowrap'))
    rows.append(T(870, 'pop', d + .25, inner='New', top=970 + 140 * k, lh=140))
v = P['s04_vinyl']
SL.append(sec(4, 8500, f'''
<div class="L abs vin fade" style="left:{v['x']}px;top:{v['y']}px;width:{v['w']}px;height:{v['h']}px"><img src="a/s04_vinyl.webp" alt=""><div class="sheen"></div></div>
{IMG('s04_sleeve','sleeve',alt='Обложка «Что нового», выпуск 2026')}
<div class="L fade abs eq" style="left:868px;top:860px;animation-delay:1.3s"><i></i><i></i><i></i><i></i><i></i></div>
{chr(10).join(rows)}
{HDR(871,872,4)}''', css='''
.on.s04 .vin{animation:s04out 1s .75s cubic-bezier(.2,.9,.25,1) both}
.s04 .vin img{width:100%;height:100%;display:block}
.on.s04 .vin img{animation:spin 1.8s 1s linear infinite}
.s04 .sheen{position:absolute;inset:2%;border-radius:50%;background:conic-gradient(from 20deg,transparent 0 40deg,rgba(255,255,255,.14) 55deg,transparent 75deg 210deg,rgba(255,255,255,.09) 235deg,transparent 255deg);mix-blend-mode:screen;pointer-events:none}
.on.s04 .sleeve{animation:s04sl 1s .15s cubic-bezier(.2,1,.3,1) both}'''))
# 05
cells = []
for k in range(7):
    c = f's05_c{k+1}'
    cells.append(IMG(c, 'hero5', alt='Октябрь, пик года: «Стартап года»') if k == 4 else IMG(c, 'pop', .45 + .13 * k + (.45 if k > 4 else 0)))
SL.append(sec(5, 8500, f'''
{T(877,'words',.2)}
{chr(10).join(cells)}
{HDR(875,876,5)}''', css='''
.on.s05 .hero5{animation:hero5 1.1s 1.25s cubic-bezier(.2,1.1,.3,1) both}'''))
# 06
logos = [IMG(f's06_l{k+1}', 'popb', 1.6 + .11 * k, alt='Лого клиники') for k in range(9)]
SL.append(sec(6, 8000, f'''
{IMG('s06_title','up',.25,alt='Более 50+ клиник уже с нами')}
{IMG('s06_line','draw')}
{chr(10).join(logos)}
{HDR(918,919,6)}''', bgc='#120e20'))
# 07
order = [2, 0, 1, 3, 4, 5]
rots = [5, -7, 4, 8, -5, 6]
clips = [IMG(f's07_k{k+1}', 'drop', .7 + .22 * order[k], f'--r:{rots[k]}deg', alt='Публикация о Defect AI') for k in range(6)]
SL.append(sec(7, 8500, f'''
{T(957,'words',.2)}
{chr(10).join(clips)}
{HDR(955,956,7)}'''))
# 08
found = ('Уже найдено: <span data-count="142" data-dur="1200" data-delay="2700">0</span> похода в «Узбечку» и '
         '<span data-count="1247" data-fmt="sp" data-dur="1400" data-delay="2800">0</span> часов созвонов')
SL.append(sec(8, 7500, f'''
{T(978,'words',.35)}
{T(979,'words',.55)}
{T(980,'fade',1.0)}
{T(981,'fade',1.0,inner='0%',attrs='data-count="87" data-dur="2200" data-delay="1200" data-suf="%"')}
<div class="L fade abs trk8" style="left:80px;top:1450px;width:920px;height:28px;animation-delay:1s"><i></i></div>
{T(985,'up',2.5,inner=found)}
{HDR(976,977,8)}''', css='''
.on.s08 .bgin{animation:s08bg 9s ease-out both}
.s08 .trk8{border-radius:14px;background:rgba(250,249,255,.15);overflow:hidden}
.s08 .trk8 i{display:block;height:100%;width:800px;border-radius:14px;background:#8e51ff;box-shadow:0 0 24px rgba(142,81,255,.9);transform-origin:0 50%;transform:scaleX(0)}
.on.s08 .trk8 i{animation:bar8 2.2s 1.2s cubic-bezier(.3,.1,.2,1) both}'''))
# 09 plov plate
lg = P['s09_logo']
SL.append(sec(9, 7500, f'''
<div class="L abs plate fade" style="left:{lg['x']}px;top:{lg['y']}px;width:{lg['w']}px;height:{lg['h']}px"><img src="a/s09_logo.webp" alt="Тарелка плова"></div>
{IMG('s09_sleeve','sleeve',alt='Логотип TAU uzbechka')}
<div class="L fade abs eq" style="left:842px;top:820px;animation-delay:1.3s"><i></i><i></i><i></i><i></i><i></i></div>
{T(992,'up',1.3)}
{T(997,'fade',1.7)}{T(998,'fade',1.85)}{T(999,'fade',2.0)}
{T(1000,'pop',1.75,inner='0',attrs='data-count="142" data-dur="1200" data-delay="1750"')}
{T(1001,'pop',1.9)}
{T(1002,'pop',2.05)}
{T(993,'words',2.6)}
{HDR(994,995,9)}''', css='''
.on.s09 .plate{animation:s04out 1s .75s cubic-bezier(.2,.9,.25,1) both}
.s09 .plate img{width:100%;height:100%;display:block;transform-origin:340px 340px}
.on.s09 .plate img{animation:spin 2.4s 1s linear infinite}
.on.s09 .sleeve{animation:s04sl 1s .15s cubic-bezier(.2,1,.3,1) both}
.s09 .eq i{background:#a8a7fb}''', bgc='#120e20'))
# 10 podcast
trk = BY['401:1023']['bounds']; kn = BY['401:1024']['bounds']
SL.append(sec(10, 8000, f'''
{T(1014,'words',.15)}
{IMG('s10_cover','cov',alt='Обложка подкаста «Созвоны Defect AI»')}
{T(1021,'words',.9)}
{T(1022,'up',1.1)}
<div class="L fade abs trk10" style="left:{trk['x']:.0f}px;top:{trk['y']:.0f}px;width:{trk['width']:.0f}px;height:{trk['height']:.0f}px;animation-delay:1s"><i></i></div>
<div class="L abs knob" style="left:{trk['x']-kn['width']/2:.0f}px;top:{kn['y']:.0f}px;width:{kn['width']:.0f}px;height:{kn['height']:.0f}px"></div>
{T(1025,'fade',1.1,inner='0:00',attrs='data-clock="6000" data-delay="1200"')}
{T(1026,'up',1.3,inner='0 часов',attrs='data-count="1247" data-dur="2200" data-delay="1400" data-suf=" часов"')}
{HDR(1027,1028,10)}''', css=f'''
.on.s10 .cov{{animation:cov 1.1s .35s cubic-bezier(.2,1.1,.3,1) both,pulse10 2.4s 1.6s ease-in-out infinite}}
@keyframes pulse10{{50%{{transform:scale(1.02)}}}}
.s10 .trk10{{border-radius:6px;background:rgba(142,81,255,.25)}}
.s10 .trk10 i{{position:absolute;left:0;top:0;height:100%;width:100%;border-radius:6px;background:#8e51ff;transform-origin:0 50%;transform:scaleX(0)}}
.s10 .knob{{border-radius:50%;background:#faf9ff;box-shadow:0 0 20px rgba(142,81,255,.9)}}
.on.s10 .trk10 i{{animation:t10 6s 1.2s linear both}}
.on.s10 .knob{{animation:fade .4s 1s both,k10 6s 1.2s linear both}}
@keyframes k10{{from{{transform:translateX(0)}}to{{transform:translateX({trk['width']:.0f}px)}}}}''', bgc='#120e20'))
# 11
stick = [IMG(f's11_t{k+1}', 'rise', 2.2 + .12 * k, alt='Стикер из чата команды') for k in range(5)]
SL.append(sec(11, 8000, f'''
{IMG('s11_orb1','orb',extra='--dl:.15s',alt='Команда Defect AI')}
{T(1038,'words',.8)}
{T(1039,'fade',1.05)}
{T(1041,'up',1.1,inner='0',attrs='data-count="48210" data-fmt="sp" data-dur="1600" data-delay="1150"')}
{T(1043,'fade',1.2)}
{T(1044,'up',1.25,inner='0',attrs='data-count="1380" data-fmt="sp" data-dur="1500" data-delay="1300"')}
{T(1040,'fade',1.7)}
{T(1042,'pop',1.85)}
{chr(10).join(stick)}
{IMG('s11_fade','fd fade')}
{HDR(1037,1045,11)}''', css='''
.on.s11 .orb{animation:pop .9s var(--dl) cubic-bezier(.3,1.5,.4,1) both,flt 5s calc(var(--dl) + 1s) ease-in-out infinite}''', bgc='#1f1f1f'))
# 12
SL.append(sec(12, 7500, f'''
{T(1064,'up',.2)}
{T(1065,'up',.4)}
{T(1063,'words',.8)}
{IMG('s12_sa','shA',alt='Фото команды')}
{IMG('s12_na','neon',extra='--dl:1.6s')}
{IMG('s12_sb','shB',alt='Фото команды')}
{IMG('s12_nb','neon',extra='--dl:1.95s')}
{HDR(1061,1062,12)}''', css='''
.on.s12 .shA{animation:shA 1s 1s cubic-bezier(.2,1,.3,1) both}
.on.s12 .shB{animation:shB 1s 1.35s cubic-bezier(.2,1,.3,1) both}
.on.s12 .neon{animation:neon 1s var(--dl) steps(1) both,nglow 2.6s calc(var(--dl) + 1s) ease-in-out infinite}''', bgc='#120e20'))
# 13-15 cards
def card(num, img, alt, stats, title_id, cap_id, logo_id, url_id):
    nums = [f'<span class="num rt" data-count="99" data-dur="900" data-delay="1900">0</span>']
    for k, (lft, top, w, val, lime) in enumerate(stats):
        c = 'color:#d5ed8f;' if lime else ''
        if isinstance(val, int):
            nums.append(f'<span class="num sv" style="left:{lft}px;top:{top}px;width:{w}px;{c}" data-count="{val}" data-dur="900" data-delay="{2100+150*k}">0</span>')
        else:
            nums.append(f'<span class="num sv pop L" style="left:{lft}px;top:{top}px;width:{w}px;{c}animation-delay:{2.1+.15*k}s">{val}</span>')
    return sec(num, 8000, f'''
<div class="cglow"></div>
<div class="abs wrap" style="left:220px;top:370px;width:640px;height:910px"><div class="card">
<div class="face back"><img src="a/back.webp" alt=""><span class="bk26">ИТОГИ<br>2026</span><span class="bkd">Defect AI</span></div>
<div class="face front"><img src="a/{img}" alt="{alt}">
{chr(10).join(nums)}
</div>
<div class="shine" style="-webkit-mask-image:url(a/{img});mask-image:url(a/{img})"></div>
</div></div>
<div class="abs flash"></div>
{T(title_id,'words',2.5)}
{T(cap_id,'up',2.9)}
{T(logo_id,'fade',.3)}
{T(url_id,'fade',.3)}''', bgc='#120e20')
SL.append(card(13, 's13_card.webp', 'Карточка игрока: TARS, AI-бот', [(50, 662, 180, '∞', True), (230, 662, 180, '24/7', False), (410, 662, 180, 0, False)], 1132, 1133, 1135, 1136))
SL.append(card(14, 's14_card.webp', 'Карточка игрока: Куаныш, Founder & CPO', [(50, 662, 180, 32, True), (230, 662, 180, 99, False), (410, 662, 180, 100, False)], 1182, 1183, 1185, 1186))
SL.append(card(15, 's15_card.webp', 'Карточка игрока: Дина, CCO', [(58, 662, 240, 100, True), (268, 662, 180, 99, False), (403, 658, 180, '∞', False)], 1233, 1234, 1236, 1237))
# 16
SL.append(sec(16, 8500, f'''
{T(1250,'words',.2)}
{IMG('s16_cover','cv',alt='Команда Defect AI на 500 Eurasia')}
{T(1255,'fade',.9)}{T(1256,'up',.95,inner='0 млн+',attrs='data-count="24" data-dur="1200" data-delay="950" data-suf=" млн+"')}
{T(1257,'fade',1.15)}{T(1258,'up',1.2,inner='0 млн+',attrs='data-count="3" data-dur="900" data-delay="1200" data-suf=" млн+"')}
{T(1259,'fade',1.4)}{T(1260,'up',1.45,inner='0',attrs='data-count="142" data-dur="1100" data-delay="1450"')}
{T(1261,'fade',1.65)}{T(1262,'up',1.7)}
{T(1263,'fade',1.85)}{T(1264,'pop',1.9)}
{T(1265,'fade',2.05)}{T(1266,'pop',2.1)}
{T(1254,'words',2.6)}
{HDR(1248,1249,16)}''', css='''
.on.s16 .cv{animation:cv16 1.1s .45s cubic-bezier(.2,1.2,.3,1) both,flt 5s 1.6s ease-in-out infinite}''', bgc='#120e20'))
# 17
SL.append(sec(17, 7500, f'''
{T(1275,'words',.4)}
{T(1276,'words',.75)}
{T(1277,'gl',0)}
{HDR(1270,1271,17)}''', css='''
.on.s17 .bgin{animation:s08bg 10s ease-out both}
.on.s17 .gl{animation:fade 1s 1.6s both,glow3 3s 2.6s ease-in-out infinite}'''))

HEAD = open('head.html').read()
TAIL = open('tail.html').read()
open('../itogi-2026/index.html', 'w').write(HEAD + '\n\n'.join(SL) + TAIL)
print('ok')
