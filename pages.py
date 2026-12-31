# مع الآية: one real page per ayah, made on GitHub from the data files. Usage: python3 pages.py OUT
import json,re,os,sys,html,bisect
SITE='https://islamicwisdom2001.github.io/aya/';SUN='https://islamicwisdom2001.github.io/sunnah/'
OUT=sys.argv[1] if len(sys.argv)>1 else '_site'
J=lambda n:json.load(open(n,encoding='utf8'))
AR=str.maketrans('0123456789','٠١٢٣٤٥٦٧٨٩');ad=lambda s:str(s).translate(AR);ar=lambda n:f'{n:,}'.replace(',','٬').translate(AR);esc=lambda s:html.escape(str(s),quote=True)
BN=['صحيح البخاري','صحيح مسلم','سنن أبي داود','جامع الترمذي','سنن النسائي','سنن ابن ماجه'];BAD=re.compile('ضعيف|موضوع|منكر|شاذ|باطل')
X=J('meta.json');Q=J('quran.json');T=J('imla.json');C={}
def ck(k,L,i):
    n=k+str(bisect.bisect_right(L,i)-1)
    if n not in C: C[n]=J(n+'.json')
    return C[n]
def taf(k,i):
    c=ck('t'+k,X['t'][k][1],i);j=i-c['a'];m=c['m'][j]
    if m<0: return None
    a=b=j
    while a>0 and c['m'][a-1]==m: a-=1
    while b+1<len(c['m']) and c['m'][b+1]==m: b+=1
    return c['t'][m],i-(j-a),i+(b-j)
S=X['s'];ST=[s[3] for s in S];sa=lambda i:(bisect.bisect_right(ST,i),i-ST[bisect.bisect_right(ST,i)-1]+1)
pl=lambda t:re.sub(r'\s+',' ',re.sub('[\u0610-\u061a\u064b-\u065f\u0670\u06d6-\u06ed\u0640]','',t)).strip()
PS=[pl(s[0]) for s in S]
def cut(s,n):
    if len(s)<=n: return s
    s=s[:n];s=s[:s.rfind(' ')];return s+(' …' if s.count('﴿')<=s.count('﴾') else '﴾ …')
fmt=lambda t:''.join(f'<p>{re.sub("﴿([^﴾]*)﴾",r"<b>﴿\1﴾</b>",esc(p))}</p>' for p in t.split('\n') if p.strip())
CSS=''':root{--g:#136353;--r:#a8252c;--k:#1b2328;--s:#46595f;--l:#a9c0c2}*{box-sizing:border-box}body{margin:0;background:#dfeaea;color:var(--k);font:19px/1.9 "Segoe UI","Noto Naskh Arabic",Tahoma,sans-serif}a{color:var(--r);text-underline-offset:4px}header{padding:16px 18px;max-width:820px;margin:auto}header a{text-decoration:none;font-weight:700;font-size:25px;margin-inline-end:22px}header a+a{font-size:17px;font-weight:400;color:var(--k)}main{max-width:820px;margin:auto;padding:0 18px}h1{font-size:25px;line-height:1.6;margin:8px 0 14px}h2{font-size:22px;margin:32px 0 8px;color:var(--r)}.q{background:#fffefa;border:2px solid var(--g);border-radius:6px;padding:24px 20px;font:32px/2.1 q-hafs,"Amiri Quran","Traditional Arabic",serif;text-align:center;margin:0}b{color:var(--g);font-weight:600}.s{color:var(--s);font-size:16px}.b{display:inline-block;background:#fffefa;border-radius:8px;padding:0 10px;font-size:15px;margin-inline-start:8px}.w{background:#f7ddd3}.go{display:inline-block;background:var(--g);color:#fff;text-decoration:none;border-radius:8px;padding:10px 20px;margin:16px 0}audio{display:block;width:min(420px,100%);margin:16px auto 4px}nav.pn{display:flex;justify-content:space-between;gap:12px;margin:34px 0}li{margin:8px 0}ul{padding-inline-start:22px}footer{max-width:820px;margin:auto;padding:10px 18px 50px;color:var(--s);font-size:16px;border-top:1px solid var(--l)}'''
URL=[]
def page(path,title,desc,body,crumbs):
    up='../' if '/' in path else '';url=SITE+re.sub(r'(index)?\.html$','',path)
    ld=json.dumps({'@context':'https://schema.org','@type':'BreadcrumbList','itemListElement':[{'@type':'ListItem','position':k+1,'name':n,'item':SITE+u} for k,(n,u) in enumerate([('مع الآية','')]+crumbs)]},ensure_ascii=False).replace('<','\\u003c')
    s=f'<!DOCTYPE html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{esc(title)}</title><meta name="description" content="{esc(desc)}"><link rel="canonical" href="{url}"><meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}"><meta property="og:url" content="{url}"><meta property="og:image" content="{SITE}icon-512.png"><meta property="og:locale" content="ar"><link rel="icon" href="{up}icon-192.png"><link rel="stylesheet" href="{up}page.css"><link rel="stylesheet" href="{up}hafs.css"><script type="application/ld+json">{ld}</script></head><body><header><a href="{SITE}">مع الآية</a><a href="{SITE}surahs">السور</a></header><main>{body}</main><footer>النصوص منقولة من كتبها، وربطها بالآيات عمل البرنامج، ولم يراجعه مختص. ارجع إلى الكتاب أو إلى أهل العلم قبل أن تنقل شيئًا أو تعمل به.</footer></body></html>'
    f=os.path.join(OUT,path);os.makedirs(os.path.dirname(f),exist_ok=True);open(f,'w',encoding='utf8').write(s);URL.append(url)
if __name__=='__main__':
    os.makedirs(OUT,exist_ok=True);open(OUT+'/page.css','w').write(CSS);SG=J('hadith-links.json') if os.path.exists('hadith-links.json') else {}
    HK={'n':'في سبب نزولها','t':'في تفسيرها','f':'في فضلها','q':'في قراءتها','k':'في أحكامها','a':'متعلق بها','i':'عن السورة كلها'}
    for i in range(6236):
        s,a=sa(i);sn=PS[s-1];c=ck('n',X['n'],i);n=c['n'][i-c['a']];H=c['h'];nm=f'سورة {sn}، الآية {ad(a)}'
        o=[f'<h1>تفسير الآية {ad(a)} من سورة {esc(sn)}</h1><p class="q">{Q[i]} ۝{ad(a)}</p><audio controls preload="none" aria-label="استمع للآية" src="https://everyayah.com/data/Husary_128kbps/{s:03}{a:03}.mp3"></audio><p class="s" style="text-align:center;margin:0">بصوت محمود خليل الحصري</p><a class="go" href="{SITE}#a-{s}-{a}">افتحها مع القراءات وبقية القرّاء والتفاسير</a>']
        if n.get('g') or n.get('q'):
            o.append('<h2>معنى الكلمات</h2>'+(''.join(f'<p><b>{esc(w)}</b>: {esc(m)}</p>' for w,m in n['g'])+'<p class="s">أبو بكر السجستاني (ت ٣٣٠ هـ)، نزهة القلوب</p>' if n.get('g') else '')+(fmt(cut(n['q'],1500))+'<p class="s">ابن قتيبة (ت ٢٧٦ هـ)، غريب القرآن</p>' if n.get('q') else ''))
        for k,lim in (('j',2600),('s',2600),('k',1600)):
            t=taf(k,i)
            if not t: continue
            rg=f' هذا التفسير للآيات {ad(sa(t[1])[1])} إلى {ad(sa(t[2])[1])} معًا.' if t[2]>t[1] else ''
            o.append(f'<h2>{X["t"][k][0]}</h2>{fmt(cut(t[0],lim))}'+(f'<p class="s">{rg}{" هذا أوله، وبقيته في صفحة الآية التفاعلية." if len(t[0])>lim else ""}</p>' if rg or len(t[0])>lim else ''))
        if n.get('s'): o.append(f'<h2>سبب النزول</h2>{fmt(cut(n["s"],1800))}<p class="s">الواحدي (ت ٤٦٨ هـ)، أسباب النزول. فيه الصحيح والضعيف.</p>')
        L=[q for q in n.get('h',[]) if q[4]<4][:6]
        if L:
            r=[]
            for g,_,_,ct,l in L:
                h=H[str(g)] if isinstance(H,dict) else H[g];b,j,no,tx=h[:4];w=(HK.get(ct,HK['a']) if l==1 else 'في عنوان الباب' if l==2 else 'ذكره ابن كثير عند تفسيرها')
                u=f'{SUN}{SG[f"{b}-{j}"]}' if f'{b}-{j}' in SG else f'{SUN}#h-{b}-{j}'
                r.append(f'<li>{esc(cut(tx[max(0,tx.find("«")):],260))}<br><a href="{u}">{BN[b]} {ad(no or "بلا رقم")}</a><span class="b{" w" if b>1 and h[6] and BAD.search(h[6][0][1]) else ""}">{esc(h[6][0][0]+": "+h[6][0][1]) if b>1 and h[6] else "صحيح" if b<2 else "لم نجد من حكم عليه"}</span> <span class="s">{w}</span></li>')
            o.append('<h2>في السنّة</h2><ul>'+''.join(r)+'</ul>')
        o.append('<nav class="pn">'+(f'<a href="../{"/".join(map(str,sa(i-1)))}">الآية السابقة</a>' if i else '<span></span>')+f'<a href="./">سورة {esc(sn)}</a>'+(f'<a href="../{"/".join(map(str,sa(i+1)))}">الآية التالية</a>' if i<6235 else '<span></span>')+'</nav>')
        page(f'{s}/{a}.html',f'تفسير {cut(T[i],44)} | سورة {sn} {ad(a)}',f'﴿{cut(T[i],90)}﴾ {nm}: معنى الكلمات، والتفسير، وسبب النزول، وما ورد فيها من الحديث.',''.join(o),[('السور','surahs'),(f'سورة {sn}',f'{s}/'),(f'الآية {ad(a)}',f'{s}/{a}')])
    for s,v in enumerate(S,1):
        sn=PS[s-1];page(f'{s}/index.html',f'تفسير سورة {sn} آية آية | مع الآية',f'سورة {sn}، {ar(v[1])} آية، {"مكية" if v[2] else "مدنية"}: معنى كل آية وتفسيرها وما ورد فيها من الحديث.',f'<h1>سورة {esc(sn)}</h1><p class="s">{"مكية" if v[2] else "مدنية"}، عدد آياتها {ar(v[1])}</p><ul>'+''.join(f'<li><a href="{a+1}">{ad(a+1)}</a>: {esc(cut(T[v[3]+a],130))}</li>' for a in range(v[1]))+'</ul>',[('السور','surahs'),(f'سورة {sn}',f'{s}/')])
    page('surahs.html','سور القرآن وتفسيرها | مع الآية','سور القرآن الكريم، وتفسير كل آية ومعنى كلماتها وما ورد فيها من الحديث.','<h1>السور</h1><ul>'+''.join(f'<li><a href="{s}/">{ad(s)}. سورة {esc(PS[s-1])}</a> ({ar(v[1])})</li>' for s,v in enumerate(S,1))+'</ul>',[('السور','surahs')])
    open(OUT+'/sitemap.xml','w').write('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join(f'<url><loc>{u}</loc></url>' for u in [SITE]+URL)+'</urlset>')
    print('pages',len(URL))
