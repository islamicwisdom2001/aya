# مع الآية: one real page per ayah, made on GitHub from the data files. Usage: python3 pages.py OUT
import json,re,os,sys,html,bisect,glob,zipfile
# the other languages come packed, because GitHub takes at most 100 files in one upload
for z in sorted(glob.glob('langs*.zip')):
    zipfile.ZipFile(z).extractall('.')
    if os.environ.get('GITHUB_ACTIONS'): os.remove(z)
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
CSS=''':root{--g:#136353;--r:#a8252c;--k:#1b2328;--s:#46595f;--l:#a9c0c2}*{box-sizing:border-box}body{margin:0;background:#dfeaea;color:var(--k);font:19px/1.9 "Segoe UI","Noto Naskh Arabic",Tahoma,sans-serif}a{color:var(--r);text-underline-offset:4px}header{padding:16px 18px;max-width:820px;margin:auto}header a{text-decoration:none;font-weight:700;font-size:25px;margin-inline-end:22px}header a+a{font-size:17px;font-weight:400;color:var(--k)}main{max-width:820px;margin:auto;padding:0 18px}h1{font-size:25px;line-height:1.6;margin:8px 0 14px}h2{font-size:22px;margin:32px 0 8px;color:var(--r)}.q{background:#fffefa;border:2px solid var(--g);border-radius:6px;padding:24px 20px;font:32px/2.1 q-hafs,"Amiri Quran","Traditional Arabic",serif;text-align:center;margin:0}b{color:var(--g);font-weight:600}.s{color:var(--s);font-size:16px}.b{display:inline-block;background:#fffefa;border-radius:8px;padding:0 10px;font-size:15px;margin-inline-start:8px}.w{background:#f7ddd3}.go{display:inline-block;background:var(--g);color:#fff;text-decoration:none;border-radius:8px;padding:10px 20px;margin:16px 0}audio{display:block;width:min(420px,100%);margin:16px auto 4px}body.w0{font-family:'Iowan Old Style','Palatino Linotype',Palatino,Georgia,serif;line-height:1.7}.tl{font-size:21px;margin:18px 0 6px}summary{cursor:pointer;color:var(--g);font-weight:600;padding:8px 0}nav.pn{display:flex;justify-content:space-between;gap:12px;margin:34px 0}li{margin:8px 0}ul{padding-inline-start:22px}footer{max-width:820px;margin:auto;padding:10px 18px 50px;color:var(--s);font-size:16px;border-top:1px solid var(--l)}'''
URL=[]
MORE=json.load(open('langs.json',encoding='utf8')) if os.path.exists('langs.json') else {};NEWL=[l for l in MORE if l not in('en','de','fr','es')];WITH=[l for l in NEWL if MORE[l]['m']]
RTL={'ur','fa','ps','ku','ug','nqo'};ASC=RTL-{'nqo'}
LG=('en','de','fr','es');ALT=lambda u:'' if u==SITE+'surahs' else ''.join(f'<link rel="alternate" hreflang="{l}" href="{SITE}{p}{u[len(SITE):]}">' for l,p in [('ar','')]+[(l,l+'/') for l in LG+(tuple(WITH) if re.fullmatch(r'\d+/',u[len(SITE):]) else ())]) if os.path.exists('intl.html') else ''
def page(path,title,desc,body,crumbs):
    up='../' if '/' in path else '';url=SITE+re.sub(r'(index)?\.html$','',path)
    ld=json.dumps({'@context':'https://schema.org','@type':'BreadcrumbList','itemListElement':[{'@type':'ListItem','position':k+1,'name':n,'item':SITE+u} for k,(n,u) in enumerate([('مع الآية','')]+crumbs)]},ensure_ascii=False).replace('<','\\u003c')
    s=f'<!DOCTYPE html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{esc(title)}</title><meta name="description" content="{esc(desc)}"><link rel="canonical" href="{url}">{ALT(url)}<meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}"><meta property="og:url" content="{url}"><meta property="og:image" content="{SITE}icon-512.png"><meta property="og:locale" content="ar"><link rel="icon" href="{up}icon-192.png"><link rel="stylesheet" href="{up}page.css"><link rel="stylesheet" href="{up}hafs.css"><script type="application/ld+json">{ld}</script></head><body><header><a href="{SITE}">مع الآية</a><a href="{SITE}surahs">السور</a></header><main>{body}</main><footer>النصوص منقولة من كتبها، وربطها بالآيات عمل البرنامج، ولم يراجعه مختص. ارجع إلى الكتاب أو إلى أهل العلم قبل أن تنقل شيئًا أو تعمل به.</footer></body></html>'
    f=os.path.join(OUT,path);os.makedirs(os.path.dirname(f),exist_ok=True);open(f,'w',encoding='utf8').write(s);URL.append(url)
UI={'en':dict(site='With the Ayah',v='verse',s='Surah',mean='translation of the meaning',had='Related hadiths',ex='Explanation',nt='Notes',go='Open with all reciters and search',all='All verses',pv='Previous verse',nx='Next verse',q='Translation: Saheeh International (Noor International Center), <a href="https://quranenc.com/en/browse/english_saheeh">QuranEnc.com</a>, version {}',h='Translation: <a href="https://hadeethenc.com/en/home">HadeethEnc.com</a>, version {}',by='Recited by Mahmoud Khalil Al-Husary',d='Read {n} in Arabic and English, listen to it, and see hadiths that scholars mentioned with it.',ds='All {k} verses of Surah {n} ({m}) in Arabic and English.',f='A translation conveys the meaning as the translator understood it and is not the Quran itself. No scholar has reviewed this site. Please check with a reliable book or a scholar before you quote or act on something here.',home='The Quran with translation, recitation and hadith',hd='Read a verse in Arabic and English, hear it recited, and see hadiths that scholars mentioned with it.'),
'de':dict(site='Mit dem Vers',v='Vers',s='Sure',mean='Übersetzung der Bedeutung',had='Hadithe zum Vers',ex='Erklärung',nt='Anmerkungen',go='Mit allen Rezitatoren und Suche öffnen',all='Alle Verse',pv='Vorheriger Vers',nx='Nächster Vers',q='Übersetzung: Frank Bubenheim, <a href="https://quranenc.com/en/browse/german_bubenheim">QuranEnc.com</a>, Version {}',h='Übersetzung: <a href="https://hadeethenc.com/de/home">HadeethEnc.com</a>, Version {}',by='Rezitiert von Mahmoud Khalil Al-Husary',d='Lies {n} auf Arabisch und Deutsch, höre die Rezitation und sieh Hadithe, die Gelehrte zum Vers erwähnt haben.',ds='Alle {k} Verse der Sure {n} ({m}) auf Arabisch und Deutsch.',f='Eine Übersetzung gibt die Bedeutung so wieder, wie der Übersetzer sie verstanden hat, und ist nicht der Quran selbst. Kein Gelehrter hat diese Seite geprüft. Bitte schau in einem verlässlichen Buch nach oder frage einen Gelehrten, bevor du etwas von hier zitierst oder danach handelst.',home='Der Quran mit Übersetzung, Rezitation und Hadith',hd='Lies einen Vers auf Arabisch und Deutsch, höre die Rezitation und sieh Hadithe, die Gelehrte zu ihm erwähnt haben.'),
'fr':dict(site='Avec le verset',v='verset',s='Sourate',mean='traduction du sens',had='Hadiths liés au verset',ex='Explication',nt='Notes',go='Ouvrir avec tous les récitateurs et la recherche',all='Tous les versets',pv='Verset précédent',nx='Verset suivant',q='Traduction : Rachid Maach, <a href="https://quranenc.com/en/browse/french_rashid">QuranEnc.com</a>, version {}',h='Traduction : <a href="https://hadeethenc.com/fr/home">HadeethEnc.com</a>, version {}',by='Récité par Mahmoud Khalil Al-Husary',d='Lisez {n} en arabe et en français, écoutez sa récitation et voyez les hadiths que les savants ont cités à son sujet.',ds='Les {k} versets de la sourate {n} ({m}) en arabe et en français.',f='Une traduction rend le sens tel que le traducteur l’a compris et n’est pas le Coran lui-même. Aucun savant n’a relu ce site. Vérifiez dans un livre fiable ou auprès d’un savant avant de citer un passage ou d’agir en conséquence.',home='Le Coran avec traduction, récitation et hadith',hd='Lisez un verset en arabe et en français, écoutez sa récitation et voyez les hadiths que les savants ont cités à son sujet.'),
'es':dict(site='Con la aleya',v='aleya',s='Sura',mean='traducción del significado',had='Hadices relacionados',ex='Explicación',nt='Notas',go='Abrir con todos los recitadores y el buscador',all='Todas las aleyas',pv='Aleya anterior',nx='Aleya siguiente',q='Traducción: Isa García, <a href="https://quranenc.com/en/browse/spanish_garcia">QuranEnc.com</a>, versión {}',h='Traducción: <a href="https://hadeethenc.com/es/home">HadeethEnc.com</a>, versión {}',by='Recitado por Mahmoud Khalil Al-Husary',d='Lee {n} en árabe y en español, escucha su recitación y consulta los hadices que los sabios citaron sobre ella.',ds='Las {k} aleyas de la sura {n} ({m}) en árabe y en español.',f='Una traducción transmite el significado tal como lo entendió el traductor y no es el Corán mismo. Ningún sabio ha revisado este sitio. Consulta un libro fiable o a un sabio antes de citar algo de aquí o de actuar según ello.',home='El Corán con traducción, recitación y hadiz',hd='Lee una aleya en árabe y en español, escucha su recitación y consulta los hadices que los sabios citaron sobre ella.')}
def world():
    """English and German: the reader at en/ and de/, and one page per verse"""
    if not os.path.exists('intl.html'): return
    I=open('intl.html',encoding='utf8').read();NM=J('names.json');cl=lambda t:re.sub(r'^\d+\. |\[\d+\]','',t);noar=lambda t:t and not re.search('[\u0600-\u06ff]',t)
    ui=lambda h,l:re.sub(r'/\*UI\*/.*?/\*END\*/',lambda m:json.dumps({l:MORE[l]['ui']},ensure_ascii=False).replace('<','\\u003c'),h,count=1,flags=re.S) if l in MORE else h
    def alt(p): return ''.join(f'<link rel="alternate" hreflang="{x}" href="{SITE}{y}{p}">' for x,y in [('ar','')]+[(z,z+'/') for z in LG+(tuple(NEWL) if not p else tuple(WITH))])
    def head(l,t,d,u,p): return f'<title>{esc(t)}</title><meta name="description" content="{esc(d)}"><link rel="canonical" href="{u}">{alt(p)}<meta property="og:title" content="{esc(t)}"><meta property="og:description" content="{esc(d)}"><meta property="og:url" content="{u}"><meta property="og:image" content="{SITE}icon-512.png">'
    for l in NEWL: # the reader in every other language, and one page per surah where the menus are translated too
        T_=MORE[l]['ui'];base=f'{SITE}{l}/';dr='rtl' if l in RTL else 'ltr';R=J(f'q-{l}.json');os.makedirs(f'{OUT}/{l}',exist_ok=True);assert (R['d']=='rtl')==(dr=='rtl'),l
        home=T_.get('home','Quran: '+R['ti']);h=ui(I,l);h=h[:h.index('<!--HEAD-->')]+head(l,f'{home} | {T_["site"]}' if l in WITH else f'{MORE[l]["n"]}: {home}',f'{home}. {R["ti"]}.',base,'')+h[h.index('<!--/HEAD-->')+12:]
        open(f'{OUT}/{l}/index.html','w',encoding='utf8').write(h.replace('<html lang="en" dir="ltr"',f'<html lang="{l}" dir="{dr}"',1));URL.append(base)
        if l not in WITH: continue
        for s,v in enumerate(S,1):
            n=PS[s-1] if l in ASC else NM[s-1][0];u=f'{base}{s}/';os.makedirs(f'{OUT}/{l}/{s}',exist_ok=True)
            b=f'<h1>{T_["sura"]} {s}, {n}</h1><p><a class="go" href="{base}#s-{s}">{T_["lall"]}</a></p>'+''.join(f'<p class="q" lang="ar" dir="rtl">{Q[v[3]+a]} ۝{ad(a+1)}</p><p class="tl"><a href="{base}#a-{s}-{a+1}">{s}:{a+1}</a> {esc(cl(R["t"][v[3]+a]))}</p>' for a in range(v[1]))+f'<p class="s">{esc(T_["tr"])}: {esc(R["ti"])}, <a href="https://quranenc.com/en/browse/{R["k"]}">QuranEnc.com</a>, {R["v"]}</p><nav class="pn">'+(f'<a href="../{s-1}/">{T_["prev"]}</a>' if s>1 else '<span></span>')+(f'<a href="../{s+1}/">{T_["next"]}</a>' if s<114 else '<span></span>')+'</nav>'
            hd_=head(l,T_['sura']+f' {n} ({s}), '+T_['tr']+' | '+T_['site'],cut(cl(R['t'][v[3]])+' '+cl(R['t'][v[3]+1]),170),u,f'{s}/');bc='w0' if dr=='ltr' else ''
            open(f'{OUT}/{l}/{s}/index.html','w',encoding='utf8').write(f'<!DOCTYPE html><html lang="{l}" dir="{dr}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">{hd_}<link rel="icon" href="../../icon-192.png"><link rel="stylesheet" href="../../page.css"><link rel="stylesheet" href="../../hafs.css"></head><body class="{bc}"><header><a href="{base}">{T_["site"]}</a><a href="{base}#s">{T_["sur"]}</a></header><main>{b}</main><footer lang="en" dir="ltr">'+UI['en']['f']+'</footer></body></html>');URL.append(u)
    for l in LG:
        U=UI[l];R=J(f'q-{l}.json');H=J(f'h-{l}.json');base=f'{SITE}{l}/'
        def alt(p): return ''.join(f'<link rel="alternate" hreflang="{x}" href="{SITE}{y}{p}">' for x,y in [('ar','')]+[(z,z+'/') for z in LG+(tuple(NEWL) if not p else tuple(WITH) if re.fullmatch(r'\d+/',p) else ())])
        def put(p,t,d,b):
            url=base+re.sub(r'(index)?\.html$','',p);f=f'{OUT}/{l}/{p}';os.makedirs(os.path.dirname(f),exist_ok=True)
            open(f,'w',encoding='utf8').write(f'<!DOCTYPE html><html lang="{l}" dir="ltr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{esc(t)}</title><meta name="description" content="{esc(d)}"><link rel="canonical" href="{url}">{alt(re.sub(r"(index)?[.]html$","",p))}<meta property="og:title" content="{esc(t)}"><meta property="og:description" content="{esc(d)}"><meta property="og:url" content="{url}"><meta property="og:image" content="{SITE}icon-512.png"><link rel="icon" href="../../icon-192.png"><link rel="stylesheet" href="../../page.css"><link rel="stylesheet" href="../../hafs.css"></head><body class="w0"><header><a href="{base}">{U["site"]}</a><a href="{base}#s">{U["s"]} 1–114</a></header><main>{b}</main><footer>{U["f"]}</footer></body></html>');URL.append(url)
        h=I[:I.index('<!--HEAD-->')]+f'<title>{U["home"]} | {U["site"]}</title><meta name="description" content="{U["hd"]}"><link rel="canonical" href="{base}">{alt("")}<meta property="og:title" content="{U["site"]}"><meta property="og:description" content="{U["hd"]}"><meta property="og:image" content="{SITE}icon-512.png">'+I[I.index('<!--/HEAD-->')+12:];h=ui(h,l)
        os.makedirs(f'{OUT}/{l}',exist_ok=True);open(f'{OUT}/{l}/index.html','w',encoding='utf8').write(h.replace('<html lang="en"',f'<html lang="{l}"',1));URL.append(base)
        for i in range(6236):
            s,a=sa(i);n=NM[s-1][0];ref=f'{n} {s}:{a}';t=R['t'][i]
            o=[f'<h1>{U["s"]} {n}, {U["v"]} {a} ({s}:{a})</h1><p class="q" lang="ar" dir="rtl">{Q[i]} ۝{ad(a)}</p><audio controls preload="none" src="https://everyayah.com/data/Husary_128kbps/{s:03}{a:03}.mp3"></audio><p class="s" style="text-align:center;margin:0">{U["by"]}</p><p class="tl">{esc(t)}</p><p class="s">{U["q"].format(R["v"])}</p>']
            if str(i) in R['f']: o.append(f'<h2>{U["nt"]}</h2>'+''.join(f'<p>{esc(x)}</p>' for x in R['f'][str(i)].split('\n') if x.strip()))
            o.append(f'<a class="go" href="{base}#a-{s}-{a}">{U["go"]}</a>')
            A=H['a'].get(str(i),[])
            if A:
                o.append(f'<h2>{U["had"]}</h2>')
                for d,_,_ in A:
                    x=H['h'][d];o.append(''.join(f'<p>{esc(p)}</p>' for p in x[0].split('\n') if p.strip())+f'<p class="s">{esc(". ".join(z for z in x[1:3] if noar(z)))}</p>'+(f'<details><summary>{U["ex"]}</summary>'+''.join(f'<p>{esc(p)}</p>' for p in x[3].split('\n') if p.strip())+'</details>' if x[3] else ''))
                o.append(f'<p class="s">{U["h"].format(H["v"])}</p>')
            z=lambda j:'../'+'/'.join(map(str,sa(j)))
            o.append('<nav class="pn">'+(f'<a href="{z(i-1)}">{U["pv"]}</a>' if i else '<span></span>')+f'<a href="./">{U["s"]} {n}</a>'+(f'<a href="{z(i+1)}">{U["nx"]}</a>' if i<6235 else '<span></span>')+'</nav>')
            put(f'{s}/{a}.html',f'Quran {s}:{a} ({n}): {cut(cl(t),60)}',U['d'].format(n=ref),''.join(o))
        for s,v in enumerate(S,1):
            n,m=NM[s-1][0],NM[s-1][1+LG.index(l)]
            put(f'{s}/index.html',f'{U["s"]} {n} ({m}), {U["mean"]} | {U["site"]}',U['ds'].format(k=v[1],n=n,m=m),f'<h1>{U["s"]} {s}, {n} ({m})</h1><p><a class="go" href="{base}#s-{s}">{U["go"]}</a></p>'+''.join(f'<p class="q" lang="ar" dir="rtl">{Q[v[3]+a]} ۝{ad(a+1)}</p><p class="tl"><a href="{a+1}">{s}:{a+1}</a> {esc(cl(R["t"][v[3]+a]))}</p>' for a in range(v[1]))+f'<p class="s">{U["q"].format(R["v"])}</p>')
if __name__=='__main__':
    os.makedirs(OUT,exist_ok=True);open(OUT+'/page.css','w').write(CSS);SG=J('hadith-links.json') if os.path.exists('hadith-links.json') else {}
    HK={'n':'في سبب نزولها','t':'في تفسيرها','f':'في فضلها','q':'في قراءتها','k':'في أحكامها','a':'متعلق بها','i':'عن السورة كلها'}
    for i in range(6236):
        s,a=sa(i);sn=PS[s-1];c=ck('n',X['n'],i);n=c['n'][i-c['a']];H=c['h'];nm=f'سورة {sn}، الآية {ad(a)}'
        o=[f'<h1>تفسير الآية {ad(a)} من سورة {esc(sn)}</h1><p class="q">{Q[i]} ۝{ad(a)}</p><audio controls preload="none" aria-label="استمع للآية" src="https://everyayah.com/data/Husary_128kbps/{s:03}{a:03}.mp3"></audio><p class="s" style="text-align:center;margin:0">بصوت محمود خليل الحصري</p><a class="go" href="{SITE}#a-{s}-{a}">افتحها مع القراءات وبقية القرّاء والتفاسير</a>']
        if n.get('w'):
            o.append('<h2>معنى الكلمات</h2>'+''.join(f'<p><b>{esc(w)}</b>: {esc(m)}</p>' for w,m in n['w'])+'<p class="s">الميسر في غريب القرآن، مجمع الملك فهد</p>')
        elif n.get('g') or n.get('q'):
            o.append('<h2>معنى الكلمات</h2>'+(''.join(f'<p><b>{esc(w)}</b>: {esc(m)}</p>' for w,m in n['g'])+'<p class="s">أبو بكر السجستاني (ت ٣٣٠ هـ)، نزهة القلوب</p>' if n.get('g') else '')+(fmt(cut(n['q'],1500))+'<p class="s">ابن قتيبة (ت ٢٧٦ هـ)، غريب القرآن</p>' if n.get('q') else ''))
        for k,lim in (('y',2600),('j',2600),('s',2600)):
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
    world()
    open(OUT+'/sitemap.xml','w').write('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join(f'<url><loc>{u}</loc></url>' for u in [SITE]+URL)+'</urlset>')
    print('pages',len(URL))
