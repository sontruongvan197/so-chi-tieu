"""Tranh Kremlin vẽ bằng SVG. Ánh sáng từ trái: mỗi khối có nền, mặt tối bên phải, viền sáng bên trái."""
BR,BD,BL='#b8402f','#8a2a22','#d96a50'   # gạch
WH,WD='#fbf6f0','#cfd0dc'                # đá trắng
GR,GD,GL='#2f7d60','#1d5945','#5aa585'   # mái tháp
AU,AD,AL='#efb73e','#c07f1f','#ffe39a'   # vàng
R=lambda x,y,w,h,f,e='':f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{f}" {e}/>'
P=lambda d,f,e='':f'<path d="{d}" fill="{f}" {e}/>'
T=lambda x,y,s,b:f'<g transform="translate({x} {y}) scale({s})">{b}</g>'
_n=0
def onion(r,base,shade,light,stripes=None,cross=True):
    global _n;_n+=1;i=f'o{_n}'
    d=f'M{-.6*r} 0C{-1.35*r} {-.45*r} {-1.1*r} {-1.2*r} {-.42*r} {-1.62*r}C{-.16*r} {-1.8*r} {-.05*r} {-2*r} 0 {-2.35*r}C{.05*r} {-2*r} {.16*r} {-1.8*r} {.42*r} {-1.62*r}C{1.1*r} {-1.2*r} {1.35*r} {-.45*r} {.6*r} 0Z'
    s=f'<clipPath id="{i}"><path d="{d}"/></clipPath>'+P(d,base)+f'<g clip-path="url(#{i})">'
    if stripes:
        for k in range(-4,5):s+=f'<path d="M{k*r*.62-r*.5} {.1*r}Q{k*r*.62+r*.35} {-1*r} {k*r*.2+r*.1} {-2.3*r}" fill="none" stroke="{stripes}" stroke-width="{r*.24}"/>'
    s+=P(f'M{.3*r} 0C{1*r} {-.6*r} {.6*r} {-1.3*r} 0 {-2.3*r}H{2*r}V0Z',shade,'opacity=".55"')+P(f'M{-.75*r} {-.45*r}C{-.95*r} {-.9*r} {-.6*r} {-1.25*r} {-.35*r} {-1.45*r}C{-.6*r} {-1.05*r} {-.7*r} {-.8*r} {-.6*r} {-.45*r}Z',light)+'</g>'
    if cross:s+=f'<path d="M0 {-2.3*r}V{-2.3*r-7}M-2.200 {-2.3*r-4.6}H2.200" stroke="{AU}" stroke-width="1.2"/>'
    return s
def star(r):
    import math
    pt=lambda k,q:(q*math.sin(k*math.pi/5),-q*math.cos(k*math.pi/5))
    o=' '.join('%.1f,%.1f'%pt(k,r if k%2==0 else r*.45) for k in range(10))
    return f'<polygon points="{o}" fill="#e3231f" stroke="{AL}" stroke-width="{r*.16:.1f}" stroke-linejoin="round"/>'
def arch(x,y,w,h,f):return P(f'M{x-w/2} {y}V{y-h+w/2}A{w/2} {w/2} 0 0 1 {x+w/2} {y-h+w/2}V{y}Z',f)
def pin(x,y,h):return P(f'M{x-3} {y}V{y-h*.45}L{x} {y-h}L{x+3} {y-h*.45}V{y}Z',WH)+P(f'M{x} {y}V{y-h}L{x+3} {y-h*.45}V{y}Z',WD)
def spasskaya():
    s=R(-31,-112,62,112,BR)+R(13,-112,18,112,BD)+R(-31,-112,3,112,BL)
    s+=arch(0,0,30,48,WH)+arch(0,0,22,43,'#3a1518')
    s+=R(-8,-74,16,17,WH)+R(-5.5,-71.5,11,12,'#3a6ea5')
    for x in(-23,19):s+=arch(x+2,-22,7,20,WH)+arch(x+2,-22,4,17,'#5a1c1a')+arch(x+2,-62,7,20,WH)+arch(x+2,-62,4,17,'#5a1c1a')
    s+=R(-31,-90,62,2.5,WH)+R(-35,-117,70,6,WH)+R(13,-117,22,6,WD)
    s+=R(-32,-130,64,13,BR)+R(13,-130,19,13,BD)
    for x in range(-27,30,9):s+=arch(x,-117,6,10,WH if x<13 else WD)
    for x in(-31,-16,16,31):s+=pin(x,-129,20)
    s+=R(-22,-166,44,36,BR)+R(9,-166,13,36,BD)+R(-22,-166,2.5,36,BL)
    s+=f'<circle cx="0" cy="-148" r="14.500" fill="{AU}"/><circle cx="0" cy="-148" r="12" fill="#17181f"/><circle cx="0" cy="-148" r="9.500" fill="none" stroke="{AL}" stroke-width="2" stroke-dasharray="1 3.975"/><path d="M0-148V-156M0-148L5.500-145" stroke="{AL}" stroke-width="1.8" stroke-linecap="round"/>'
    s+=R(-25,-170,50,5,WH)+R(9,-170,16,5,WD)
    for x in(-23,23):s+=pin(x,-169,14)
    s+=R(-16,-192,32,22,BR)+R(7,-192,9,22,BD)
    for x in(-10,0,10):s+=arch(x,-171,7.5,18,WH if x<8 else WD)+arch(x,-171,4.5,15,'#2a1a2a')
    s+=R(-19,-196,38,4.5,WH)+R(7,-196,12,4.5,WD)
    s+=P('M-17-196L-3.500-246H3.500L17-196Z',GR)+P('M5-196L1-246H3.500L17-196Z',GD)+P('M-17-196L-3.500-246H-1.500L-12-196Z',GL)
    for y,x in((-206,-3),(-222,-1.5)):s+=P(f'M{x-3.5} {y}L{x} {y-9}L{x+3.5} {y}Z',AU)
    s+=R(-3.5,-252,7,6.5,AU)+R(.8,-252,2.7,6.5,AD)+P('M-3.500-252L0-259L3.500-252Z',GR)
    return s+T(0,-268,1,star(11))
def bell():   # tháp chuông Ivan Đại đế
    s=R(-15,-92,30,92,WH)+R(5,-92,10,92,WD)
    for y in(-20,-58):
        for x in(-7,6):s+=arch(x,y,6,17,'#8c93ad')
    s+=R(-18,-96,36,5,WH)+R(5,-96,13,5,WD)+R(-11,-130,22,34,WH)+R(3,-130,8,34,WD)
    for x in(-5,5):s+=arch(x,-103,5,18,'#8c93ad')
    s+=R(-13,-134,26,4.5,WH)+R(-9,-144,18,10,'#2b3b66')
    return s+T(0,-144,1,onion(13,AU,AD,AL))
def cathedral():
    s=R(-34,-52,68,52,WH)+R(18,-52,16,52,WD)
    for x in(-23,-1,21):s+=P(f'M{x-11}-52A11 11 0 0 1 {x+11}-52Z',WH if x<20 else WD)+arch(x,-14,6,24,'#8c93ad')
    for x,y,r in((-22,-62,8),(22,-62,8),(0,-68,11.5)):s+=R(x-r*.55,y,r*1.1,16,WH)+R(x+r*.1,y,r*.45,16,WD)+T(x,y,1,onion(r,AU,AD,AL))
    return s
def basil():
    s=R(-40,-26,80,26,BR)+R(14,-26,26,26,BD)
    for x in(-31,-17,-3,11,25):s+=arch(x+3,0,9,17,WH if x<11 else WD)+arch(x+3,0,6,14,'#4a1a1c')
    s+=R(-42,-29,84,4,WH)
    def drum(x,h,w,c):return R(x-w/2,-29-h,w,h,c)+R(x+w*.12,-29-h,w*.38,h,BD)+R(x-w/2-1.5,-31-h,w+3,3.5,WH)
    s+=drum(0,44,22,BR)+arch(0,-34,7,22,WH)+P('M-12-75L-3-118H3L12-75Z',BR)+P('M3-75L.5-118H3L12-75Z',BD)
    for y in(-84,-94,-104):s+=f'<path d="M{-10+(-84-y)*.22} {y}L0 {y-5}L{10-(-84-y)*.22} {y}" fill="none" stroke="{WH}" stroke-width="1.8"/>'
    s+=T(0,-118,1,onion(6,AU,AD,AL))
    s+=drum(-28,20,15,BR)+T(-28,-51,1,onion(11,'#2f6fb3','#17406f','#9cc8f0',WH))
    s+=drum(28,20,15,BR)+T(28,-51,1,onion(11,GR,GD,GL,AU))
    s+=drum(-13,8,13,BR)+T(-13,-39,1,onion(9,'#d8483a','#8a2a22','#f7a08c',WH))
    s+=drum(14,8,13,BR)+T(14,-39,1,onion(9,AU,AD,AL,GR))
    return s
def sister(c):   # nhà chọc trời kiểu Stalin, xa và nhạt
    return ''.join(R(-w/2,-h,w,h,c) for w,h in((84,34),(56,58),(34,86),(20,106),(9,120)))+P('M-3-120L0-152L3-120Z',c)
def skyline():
    s=T(38,190,.82,sister('#c3a9b4'))+T(362,190,.66,sister('#c9adb3'))+P('M0 190V160Q50 150 100 158T200 156T300 158T400 154V190Z','#a98a9d')
    s+=T(62,192,1,cathedral())+T(124,192,1,bell())+T(312,192,1.12,basil())+T(212,194,.66,spasskaya())
    for x,y,r in((20,40,1.6),(58,72,1.3),(96,30,1.2),(150,60,1.7),(172,104,1.2),(252,34,1.5),(268,84,1.3),(300,22,1.2),(352,58,1.7),(384,96,1.3),(90,100,1),(388,18,1.2)):s+=f'<circle cx="{x}" cy="{y}" r="{r}" fill="#fff" opacity=".85"/>'
    return f'<svg class="art" viewBox="0 0 400 190" role="img" aria-label="Tháp Spasskaya, nhà thờ mái vòm vàng và nhà thờ thánh Basil ở Moscow">{s}</svg>'
def merlon(fill='#97302a',snow=True):   # lỗ châu mai đuôi én, lặp ngang
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="30" height="26">{P("M4 26V5Q4 2 6 2L15 10L24 2Q26 2 26 5V26Z",fill)}{P("M21 26V5L24 2Q26 2 26 5V26Z","#70201c")}{"<path d=\'M4 6Q4 1.500 6.500 1.500L15 9L23.500 1.500Q26 1.500 26 6L24 4.500L15 12.500L6 4.500Z\' fill=\'#fff\'/>" if snow else ""}<rect y="23" width="30" height="3" fill="{fill}"/></svg>'
def icon(fg=False):
    t=T(256,478,1.55,spasskaya())
    if fg:return T(87,80,.66,t)
    g='<defs><linearGradient id="sk" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#17305a"/><stop offset=".6" stop-color="#55719f"/><stop offset="1" stop-color="#f0c0a4"/></linearGradient></defs>'
    m=''.join(T(x,430,2.0,P("M4 26V5Q4 2 6 2L15 10L24 2Q26 2 26 5V26Z",'#97302a')+P("M4 6Q4 1.500 6.500 1.500L15 9L23.500 1.500Q26 1.500 26 6L24 4.500L15 12.500L6 4.500Z",'#fff')) for x in range(-14,512,60))
    return g+R(0,0,512,512,'url(#sk)')+T(104,480,2.7,bell_low())+T(408,480,2.7,bell_low())+t+m+R(0,476,512,36,'#97302a')+R(0,478,512,5,'#70201c')
def bell_low():return R(-15,-60,30,60,WH)+R(5,-60,10,60,WD)+arch(-4,-14,8,30,'#8c93ad')+R(-18,-64,36,5,WH)+T(0,-64,1,onion(18,AU,AD,AL))
