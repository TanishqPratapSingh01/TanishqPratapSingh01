"""Small static, self-contained SVGs for GitHub's image proxy."""
from html import escape
from random import Random
from math import sin, pi, sqrt

WHITE, DIM, MINT, SKY = '#f2f7ff', '#acbdd5', '#62f4d3', '#78baff'
MONO = "Consolas,'Liberation Mono',monospace"


def text(x, y, value, size, fill=WHITE, weight=400, mono=False, spacing=0, anchor='start'):
    family = MONO if mono else 'Arial,Helvetica,sans-serif'
    return (f'<text x="{x}" y="{y}" fill="{fill}" font-family="{family}" font-size="{size}" '
            f'font-weight="{weight}" letter-spacing="{spacing}" text-anchor="{anchor}">{escape(str(value))}</text>')


def path(d, fill='none', stroke='none', width=1, more=''):
    return f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{width}" {more}/>'


def box(x, y, w, h, color, r=0, extra=''):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{color}" {extra}/>'


def dot(x, y, r, fill, opacity=1):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" opacity="{opacity}"/>'


def grad(name, colors, radial=False, direction='x2="0" y2="1"'):
    kind = "radialGradient" if radial else "linearGradient"
    stops = ''.join(f'<stop offset="{i/(len(colors)-1):.3f}" stop-color="{c}"/>' for i,c in enumerate(colors))
    return f'<{kind} id="{name}" {"" if radial else direction}>{stops}</{kind}>'


def svg(w, h, label, parts, radius=19):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img">'
            f'<title>{escape(label)}</title><defs><clipPath id="frame">{box(0,0,w,h,"white",radius)}</clipPath>'
            '<style>@media(prefers-reduced-motion:reduce){.motion{display:none}}</style></defs>'
            '<g clip-path="url(#frame)">' + '\n'.join(parts) + '</g>'
            + box(.75,.75,w-1.5,h-1.5,'none',radius,'stroke="#314056" stroke-width="1.5"') + '</svg>')


def hero():
    rng = Random(418)
    a = ['<defs>', grad('night',['#040711','#0c1835','#34467d','#27748e']),
         grad('halo',['#52ead1','#356290','#172a53','#0a1020'],True),
         grad('moon',['#ecfff8','#8cfddd','#59b8fb']),
         '<linearGradient id="veil"><stop stop-color="#050911"/><stop offset=".32" stop-color="#050911" stop-opacity=".99"/>'
         '<stop offset=".53" stop-color="#050911" stop-opacity=".9"/><stop offset=".75" stop-color="#050911" stop-opacity="0"/></linearGradient>',
         grad('glass',['#173258','#0e1b36','#070c17']),grad('water',['#0e2440','#070b17']),
         '</defs>',box(0,0,1120,340,'url(#night)'),
         '<ellipse cx="865" cy="154" rx="510" ry="380" fill="url(#halo)"/>']
    for _ in range(134):
        a.append(dot(rng.randrange(400,1120),rng.randrange(3,192),rng.choice([.6,.8,1.1]),'#eafaff',rng.choice([.3,.6,.9])))
    a += [dot(876,137,98,'#73ebde',.07),dot(876,137,88,'#84ffed',.10),dot(876,137,81,'url(#moon)')]
    for i in range(8):
        y=135+10*i
        r=int(sqrt(81**2-(y-137)**2))
        a.append(box(875-r,y,2*r+3,1+i*.52,'#386d93'))
    for layer in range(2):
        pts=' '.join(f'{x},{rng.randint(124,182)+layer*38}' for x in range(390,1190,44))
        a.append(path(f'M380 291L{pts}V291Z',['#284472','#19345a'][layer]))
    # Offset glass faces, lit office floors, aerials and stepped crowns.
    def tower(x, w, height, far=False, spire=False, hue=MINT):
        y=285-height
        mid=x+round(w*.64)
        a.extend([box(x,y,w,height,'#080f20'),box(x,y,mid-x,height,'#1b3455' if far else 'url(#glass)'),
                  path(f'M{x} {y}H{mid}V285',stroke=hue if not far else '#33557a',width=.9)])
        if spire:
            a.extend([box(x+3,y-9,w-8,9,'#112541'),box(mid-9,y-19,8,12,'#17314b'),
                      path(f'M{mid-5} {y-17}v-26',stroke='#5984af',width=1.6),dot(mid-5,y-43,1.7,'#ffa17e')])
        if far:
            return
        for j in range(3,w-2,5):
            if abs(x+j-mid)<2:
                continue
            for k in range(5,height-3,7):
                if rng.random() < .43:
                    shade=rng.choice([hue,hue,'#ffa874','#cbe9ff','#4d88d7'])
                    a.append(box(x+j,y+k,2.6,3,shade,0,f'opacity="{rng.choice([.3,.55,.95])}"'))
        if w>31:
            a.append(path(f'M{x+1} {y+1}V283M{x+w-2} {y+8}v{height*.54:.1f}',stroke=hue,width=1.45))
            for k in range(22,height-4,24):
                a.append(box(x+1,y+k,w-2,2,'#030a19'))
    for x in range(441,1120,14):
        tower(x,rng.randint(12,27),rng.randint(46,123),True)
    for x,w,h in [(595,38,90),(642,24,141),(670,40,121),(721,29,153),(759,53,202),
                  (823,25,114),(869,40,96),(925,27,142),(961,44,179),(1020,42,111),(1083,42,159)]:
        tower(x,w,h,spire=h>=141,hue=rng.choice([SKY,MINT,'#ad98ff']))
    for x,w,h in [(569,44,54),(616,45,68),(678,53,89),(742,38,108),(786,32,78),
                  (837,53,84),(901,30,115),(939,38,87),(999,55,131),(1064,24,74),(1094,32,61)]:
        tower(x,w,h,hue=rng.choice([SKY,MINT,'#a598ff']))
    a += [box(0,285,1120,55,'url(#water)'),path('M520 285H1120',stroke='#72cded',width=1.6)]
    for _ in range(380):
        x,y=rng.randrange(553,1120),rng.randrange(287,339)
        a.append(box(x,y,rng.randrange(2,19),1,rng.choice([MINT,SKY,'#ffa579','#879dff']),0,
                     f'opacity="{rng.choice([.11,.18,.42])}"'))
    for x in range(574,1121,90):
        y=257-round(22*sin((x-620)/465*pi))
        a.append(path(f'M{x} {y}v{286-y}h7v-{286-y}Z','#070c18'))
    rail='M455 289Q731 184 1129 273'
    a += [path(rail,stroke='#060b17',width=12),path(rail,stroke='#52c3f3',width=1.6),
          path('M455 286Q731 181 1129 270',stroke='#cefbff',width=1),
          f'<g class="motion"><path d="{rail}" stroke="#fdcc91" stroke-width="3" fill="none" stroke-dasharray="45 700">'
          '<animate attributeName="stroke-dashoffset" from="45" to="-700" dur="7s" repeatCount="indefinite"/></path></g>',
          box(0,0,1120,340,'url(#veil)')]
    a += [path('M46 61l20-11 20 11-20 11Z',MINT),path('M46 66l17 10v16L46 82Z','#52afd9'),
          path('M69 76l17-10v16L69 92Z','#7e82eb'),text(102,78,'SOFTWARE DEVELOPER',16,MINT,700,True,2.5),
          text(44,160,'Tanishq Pratap Singh',52,WHITE,700,False,-1.7),
          text(48,205,'Java   /   Spring Boot   /   React',24,'#c2d8ef',400,True,-.7),
          path('M49 235H501',stroke='#26344a'),
          dot(55,270,10,MINT,.1),dot(55,270,4.5,MINT),text(74,276,'Open to internships',18,WHITE,600),
          text(273,276,'NIET  ·  B.Tech IT 2027',17,DIM)]
    return svg(1120,340,'Tanishq Pratap Singh | Software developer | Java, Spring Boot and React',a)


def block(x, y, w, h, colors):
    top, left, right = colors
    d = w / 2
    return ''.join([path(f'M{x} {y}l{w} {-d} {w} {d} {-w} {d}Z',top),
                    path(f'M{x} {y}l{w} {d}v{h}l{-w} {-d}Z',left),
                    path(f'M{x+w} {y+d}l{w} {-d}v{h}l{-w} {d}Z',right)])


PROJECTS = [
    ('dakpay','DakPay','PAYMENTS',MINT,'#1d988f','#0a505e',
     'Model offline payments and','block duplicate transfers.','Java 17  /  Spring Boot  /  H2'),
    ('springforge','SpringForge','DEVELOPER TOOLS','#ae9dff','#7853cb','#453584',
     'Learn Spring Boot with an OOP','lab and five guided projects.','React  /  TypeScript  /  Vite'),
    ('interviewiq','InterviewIQ','VOICE INTERVIEWS','#69caff','#287ec8','#1e4576',
     'Practise interviews by voice and','get feedback on each answer.','React  /  Node.js  /  MongoDB'),
    ('buddy','Buddy','JOB SEARCH','#ffbd86','#e07849','#883f39',
     'Compare job listings and track','applications on a Kanban board.','React  /  Express  /  MongoDB')
]


def card(i):
    key,name,area,c,l,r,line1,line2,stack = PROJECTS[i]
    colors = (c,l,r)
    a = ['<defs>',grad('glow',[r,'#0a111e'],True),'</defs>',box(0,0,550,237,'#0a111e'),
         '<ellipse cx="451" cy="123" rx="134" ry="130" fill="url(#glow)" opacity=".66"/>',
         text(28,36,area,14,c,700,True,1.7),text(26,80,name,35,WHITE,700,False,-1),
         text(28,119,line1,20,'#c0cee0'),text(28,145,line2,20,'#c0cee0'),
         path('M28 172H522',stroke='#27354e'),text(28,210,stack,17,WHITE,400,True),
         path('M503 213l14-14m-12 0h12v12',stroke=c,width=2.5)]
    a.append(path('M361 119l83-41 82 41-82 41Z',stroke=r))
    if i==0:
        for n in range(3):
            y=95-19*n
            a.append(block(388,y+12,56,10,colors if n==2 else (l,r,'#102b42')))
            a.append(dot(445,y+12,9,r))
            a.append(path(f'M400 {y+12}l12 -6m64 12l12 -6',stroke=r,width=3))
    if i==1:
        for k in range(2):
            for row in range(2):
                for col in range(2):
                    x=391+27*col+27*row
                    y=98-27*k+13.5*(row-col)
                    if k and col and not row:
                        y-=16
                    a.append(block(x,y,24,23,colors if (col+row+k)%2 else ('#dfd9ff','#9d89fb','#644ec9')))
    if i==2:
        for n,h in enumerate([19,37,64,42,89,67,37,51,24]):
            a.append(block(384+14*n,96-h/2,6,h,('#d6efff',c,l)))
    if i==3:
        for n in range(3):
            x=383+40*n
            y=52+9*n
            a.append(f'<g transform="translate({x} {y}) skewY(-20)">')
            a += [box(3,4,35,77,r,5),box(0,0,35,77,l,5),box(0,0,35,6,c,3)]
            for j in range([3,2,1][n]):
                a += [box(4,12+21*j,27,17,'#ffe0c2',2),box(8,17+21*j,16,2,r),box(8,22+21*j,10,2,r)]
            a.append('</g>')
    return svg(550,237,f'{name} | {line1} {line2}',a)


def button(title, icon, w):
    return svg(w,48,title,[box(0,0,w,48,'#0a111e'),path(icon,stroke=MINT,width=2,
        more='stroke-linecap="round" stroke-linejoin="round"'),text(50,30,title,17,WHITE,600)],12)


def static_art():
    files={'header.svg':hero()}
    for i,p in enumerate(PROJECTS):
        files[p[0]+'.svg']=card(i)
    for title,icon,w in [
        ('Portfolio','M14 17h24v18H14zM22 17v-4h8v4m-16 7q12 5 24 0m-12 1v4',139),
        ('LinkedIn','M17 21v13m0-19v.6M24 34V21m0 5c0-7 11-8 11 0v8',139),
        ('LeetCode','M30 12L18 24q-4 4 1 9l2 2q5 4 11-2M24 19q4-4 10 2m-9 7h12',147),
        ('Email','M14 16h24v17H14zM15 17l11 9 11-9',112),
        ('Repositories','M21 16v14m1-5q11 0 11-6v-3M18 14a3 3 0 1 0 6 0 3 3 0 1 0-6 0M30 14a3 3 0 1 0 6 0 3 3 0 1 0-6 0M18 33a3 3 0 1 0 6 0 3 3 0 1 0-6 0',172)
    ]:
        files['link-'+title.lower()+'.svg']=button(title,icon,w)
    return files


def city(counts,today,current,best):
    from datetime import timedelta
    start=today-timedelta(days=len(counts)-1)
    offset=(start.weekday()+1)%7
    rng=Random(756)
    metrics=[('Contributions',sum(counts)),('Active days',sum(map(bool,counts))),
             ('Current streak',current),('Best streak',best)]
    a=['<defs>',grad('ground',['#080c16','#0b182b','#070e19']),'</defs>',
       box(0,0,1120,428,'url(#ground)')]
    for i,(key,value) in enumerate(metrics):
        x=38+i*272
        a += [text(x,39,key.upper(),15,DIM,700,True,1.3),
              text(x,85,str(value)+(' days' if i>=2 and value!=1 else ' day' if i>=2 else ''),
                   38,MINT if i==2 else WHITE,700,False,-1)]
        if i:
            a.append(path(f'M{x-30} 28v58',stroke='#293953'))
    a.append(path('M38 111H1082',stroke='#23334a'))
    # The long axis represents weeks, the short axis represents Sunday through Saturday.
    def pos(week,day):
        return 134+18*week-14*day, 265-0.94*week+12*day
    palette=[('#1b3045','#132436','#0c1929'),('#4089cd','#1e5088','#142f5e'),
             ('#a299ff','#6651bd','#382875'),('#48dbf4','#1889b7','#104e83'),
             ('#79ffe0','#1cba9f','#14696f')]
    for row in range(7):
        for week in reversed(range(53)):
            i=week*7+row-offset
            if i<0 or i>=len(counts):
                continue
            n=counts[i]
            date=start+timedelta(days=i)
            x,y=pos(week,row)
            h=5 if not n else min(87,12+int(sqrt(n)*15))
            top,front,side=palette[sum(n>=k for k in (1,3,6,10))]
            a.append(f'<g transform="translate({x} {y-h:.2f})"><title>{date} · {n}</title>')
            a.append(path(f'M-12 10l16-1.3v{h}l-16 1.3Z',front))
            a.append(path(f'M4 8.7L16-1.3v{h}L4 {8.7+h}Z',side))
            a.append(path('M0 0L16-1.3 4 8.7-12 10Z',top))
            if n:
                lights=[]
                for floor in range(14,h+6,6):
                    for col in range(3):
                        if rng.random()<.63:
                            lights.append(f'M{col*5-10} {floor}h3')
                    if rng.random()<.5:
                        lights.append(f'M7 {floor-3}l5-4')
                a.append(path(''.join(lights),stroke='#c2efff',width=1.7,more='opacity=".78"'))
                if n>=6:
                    a.append(path('M0 1l8-.7-5 5-8 .7Z',side))
                    a.append(path('M2 2v-10',stroke=WHITE,width=1.4))
                    a.append(dot(2,-9,1.6,'#ffc496'))
            a.append('</g>')
    for i in range(len(counts)):
        d=start+timedelta(days=i)
        w=(offset+i)//7
        if d.day==1 and w<=51:
            x,y=pos(w,6)
            a.append(text(x-8,round(y)+30,d.strftime('%b'),15,DIM,400,True))
    a.append(text(38,403,f'365 days  /  {today:%d %b %Y} UTC',16,DIM,400,True))
    a.append(text(612,403,'Contributions per day',16,DIM))
    for j,label in enumerate(['0','1+','3+','6+','10+']):
        x=797+59*j
        a.extend([box(x,391,13,13,palette[j][0],2),text(x+18,403,label,15,DIM)])
    return svg(1120,428,f'Contribution city through {today}. '+', '.join(f'{k} {v}' for k,v in metrics),a)
