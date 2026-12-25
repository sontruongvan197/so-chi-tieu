#!/usr/bin/env python3
"""src/ -> dist/web (PWA cho iPhone và Android) và dist/so-chi-tieu.apk.
Cần: node + playwright (vẽ icon); aapt, apksigner, zipalign, dalvik-exchange, android-sdk-platform-23 (apt)."""
import hashlib,json,os,re,shutil,subprocess as sp
from pathlib import Path
R=Path(__file__).resolve().parent;W=R/'dist/web';B=R/'dist/tmp'
run=lambda *a,**k:sp.run([str(x) for x in a],check=True,**k)
shutil.rmtree(R/'dist',ignore_errors=True);W.mkdir(parents=True);B.mkdir()
import sys,urllib.parse;sys.path.insert(0,str(R/'src'));sys.dont_write_bytecode=True;import art
h=(R/'src/ui.html').read_text()
def r(a,b):
    global h
    assert h.count(a)==1,(a,h.count(a));h=h.replace(a,b)
uri=lambda x:'data:image/svg+xml,'+urllib.parse.quote(x,safe="/:=' ,()-.")
r('__ART__',art.skyline())
h=h.replace('__MERLON__',uri(art.merlon())).replace('__BRICK__',uri('<svg xmlns="http://www.w3.org/2000/svg" width="36" height="20"><path d="M0 .5H36M0 10.5H36M9 0V10M27 10V20" stroke="#6b1d1a" stroke-opacity=".28" fill="none"/></svg>'))
# phông chữ đi kèm app
rng={'latin':'U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD','latin-ext':'U+0100-0102,U+0104-010F,U+0112-0127,U+012A-0130,U+0132-0151,U+0154-0167,U+016A-019F,U+01A2-01AE,U+01B1-02BA,U+1E00-1E9F,U+1EF2-1EFF,U+20A0-20AA,U+20AD-20C0','vietnamese':'U+0102-0103,U+0110-0111,U+0128-0129,U+0168-0169,U+01A0-01A1,U+01AF-01B0,U+0300-0301,U+0303-0304,U+0308-0309,U+0323,U+0329,U+1EA0-1EF9,U+20AB'}
face=''.join(f"@font-face{{font-family:'Be Vietnam Pro';font-weight:{w};font-display:swap;src:url(fonts/be-vietnam-pro-{k}-{w}-normal.woff2) format('woff2');unicode-range:{u}}}\n" for w in(400,500,600,700)for k,u in rng.items())+''.join(f"@font-face{{font-family:'Yeseva One';font-weight:400;font-display:swap;src:url(fonts/yeseva-one-{k}-400-normal.woff2) format('woff2');unicode-range:{u}}}\n" for k,u in rng.items())
h=re.sub(r'<link rel="stylesheet"[^>]*>\n','',h);h=re.sub(r'<meta name="claude:search"[^>]*>\n','',h)
# light-dark() cần máy khá mới: đổi sang prefers-color-scheme
h=h.replace(":root[data-theme=light]{color-scheme:light}:root[data-theme=dark]{color-scheme:dark}\n",'')
L,D,seen=[],[],{}
def ld(m):
    a,b=m.group(1),m.group(2)
    if (a,b) not in seen:
        seen[a,b]=f'--x{len(seen)}';L.append(f'{seen[a,b]}:{a}');D.append(f'{seen[a,b]}:{b}')
    return f'var({seen[a,b]})'
h=re.sub(r'light-dark\((#\w+),(#\w+)\)',ld,h);assert 'light-dark' not in h
r('<style>\n','<style>\n'+face+':root{'+';'.join(L)+'}\n@media(prefers-color-scheme:dark){:root{'+';'.join(D)+'}}\n.alt{background:var(--fill);font-weight:600;height:52px;border-radius:12px}\n')
r('<meta charset="utf-8">','''<meta charset="utf-8"><meta http-equiv="Content-Security-Policy" content="default-src 'self' blob: data:;script-src 'self' 'unsafe-inline';style-src 'self' 'unsafe-inline'">''')
r('<meta name="viewport"','<link rel="manifest" href="manifest.webmanifest"><link rel="icon" href="kremlin-192.png"><link rel="apple-touch-icon" href="kremlin-180.png"><meta name="apple-mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-title" content="Sổ chi tiêu"><meta name="theme-color" content="#17305a">\n<meta name="viewport"')
r('<button id="csv" hidden>Xuất CSV</button><claude-share></claude-share>','<button id="dat">Dữ liệu</button>')
r("Không mở được sổ ở chế độ xem này. Hãy đăng nhập Claude rồi mở lại trang.","Không mở được bộ nhớ trên máy. Hãy tắt chế độ ẩn danh hoặc giải phóng bớt dung lượng rồi mở lại.")
r("Chưa lưu được, kiểm tra mạng rồi thử lại.","Chưa lưu được, hãy thử lại.")
i=h.index('<script>\n{\nconst $=');h=h[:i]+(R/'src/data-dialog.html').read_text()+'<script src="local.js"></script>\n'+h[i:]
r("\nasync function start(","""
window.CATS=N;
$('dat').onclick=()=>{let l='';try{l=localStorage.saoluu||''}catch{}$('last').textContent=l?'Sao lưu gần nhất: '+l:'Chưa sao lưu lần nào.';$('inst').hidden=!!window.Native||matchMedia('(display-mode:standalone)').matches||!!navigator.standalone;$('dd').showModal()};
$('bk').onclick=async()=>{try{const n=await Kho.backup();$('dd').close();toast(`Đã sao lưu ${n} khoản`)}catch{toast('Chưa lưu được bản sao')}};
$('rs').onclick=()=>$('rf').click();
$('rf').onchange=async e=>{const f=e.target.files[0];e.target.value='';if(!f)return;$('dd').close();try{toast(`Đã nhập ${await Kho.restore(f)} khoản`)}catch{toast('Tệp này không đúng định dạng của Sổ chi tiêu')}};
async function start(""")
(W/'index.html').write_text(h);shutil.copy(R/'src/local.js',W);shutil.copytree(R/'src/fonts',W/'fonts')
# icon
page=lambda b:f'<body style="margin:0;background:transparent"><svg width="512" height="512" viewBox="0 0 512 512" style="display:block">{b}</svg>'
(B/'icon.html').write_text(page(art.icon()));(B/'fg.html').write_text(page(art.icon(True)))
js="""const{chromium}=require('playwright');(async()=>{const b=await chromium.launch();for(const[f,s,h]of JSON.parse(process.argv[1])){const p=await b.newPage({viewport:{width:512,height:512},deviceScaleFactor:s/512});await p.goto('file://%s/'+(h?'fg.html':'icon.html'));await p.screenshot({path:f,omitBackground:true})}await b.close()})()"""%B
J=[[str(W/f'kremlin-{s}.png'),s,'']for s in(180,192,512)]
RES=B/'res';shutil.copytree(R/'android/res',RES)
for d,k in{'mdpi':1,'hdpi':1.5,'xhdpi':2,'xxhdpi':3,'xxxhdpi':4}.items():
    m=RES/f'mipmap-{d}';m.mkdir();J+=[[str(m/'icon.png'),48*k,''],[str(m/'icon_fg.png'),108*k,'#fg']]
run('node','-e',js,json.dumps(J))
(W/'manifest.webmanifest').write_text(json.dumps({'name':'Sổ chi tiêu','short_name':'Sổ chi tiêu','lang':'vi','id':'./','start_url':'./','scope':'./','display':'standalone','background_color':'#17305a','theme_color':'#17305a','icons':[{'src':f'kremlin-{s}.png','sizes':f'{s}x{s}','type':'image/png','purpose':p}for s in(192,512)for p in('any','maskable')]},ensure_ascii=False))
F=sorted(str(p.relative_to(W))for p in W.rglob('*')if p.is_file()and p.name not in('index.html','LICENSE','LICENSE-yeseva'))
ver=hashlib.sha256(b''.join((W/f).read_bytes()for f in F+['index.html'])).hexdigest()[:10]
(W/'sw.js').write_text((R/'src/sw.js').read_text().replace('__VER__',ver).replace('__FILES__',json.dumps(['./']+F)))
# bản GitHub Pages phục vụ
shutil.rmtree(R/'docs',ignore_errors=True);shutil.copytree(W,R/'docs');(R/'docs/.nojekyll').touch()
# APK
A=B/'assets/www';shutil.copytree(W,A)
for f in('sw.js','manifest.webmanifest'):(A/f).unlink()
JAR='/usr/lib/android-sdk/platforms/android-23/android.jar'
run('aapt','package','-f','-m','-J',B,'-M',R/'android/AndroidManifest.xml','-S',RES,'-A',B/'assets','-I',JAR,'-0','arsc','-F',B/'u.apk')
(B/'c').mkdir();run('javac','-nowarn','-Xlint:-options','-source','8','-target','8','-bootclasspath',JAR,'-d',B/'c',*(R/'android/java').rglob('*.java'),*B.rglob('R.java'))
run('dalvik-exchange','--dex','--min-sdk-version=24',f'--output={B}/classes.dex',B/'c');run('aapt','add','u.apk','classes.dex',cwd=B)
K=R/'android/signing.keystore'
if not K.exists():run('keytool','-genkeypair','-keystore',K,'-storepass','sochitieu','-alias','app','-keyalg','RSA','-keysize','2048','-validity','10000','-dname','CN=So chi tieu')
run('zipalign','-f','4',B/'u.apk',B/'a.apk')
run('apksigner','sign','--ks',K,'--ks-pass','pass:sochitieu','--out',R/'dist/so-chi-tieu.apk',B/'a.apk')
for p in(R/'dist').glob('*.idsig'):p.unlink()
shutil.rmtree(B);print('ok',ver)
