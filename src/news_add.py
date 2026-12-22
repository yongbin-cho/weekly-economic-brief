# appended to gen2.py output: builds news.html from index.html shell
import re, html, urllib.parse as up
# 그 주(지난주 토요일~이번 주 금요일) 기사만 넣음. 주중(최종본 전)에는 빈 목록 → 분류별 "—" 표시 (사용자 지정, 26/12/22)
NEWS_PERIOD="12/19~25"   # 뉴스 화면 상단 기간 문구
N=[]
SUM=[]
IMP=[]
NOEMB=set()  # 사이트가 미리보기를 막은 기사 번호(예: supple.kr, mt.co.kr, fnnews.com)
CATS=["금융", "증권", "부동산", "업계", "가상자산", "해외송금", "해외경제"]
def md(d): m,dd=d.split('/'); return int(m)*100+int(dd)
GH='https://yongbin-cho.github.io/weekly-economic-brief/'
def kk_btn(nid,gh):
    if gh: return '<button type="button" class="sb kk">카카오톡</button>'
    return f'<a class="sb kk" href="{GH}news.html#a{nid}" target="_blank" rel="noopener">카카오톡</a>'
PCJS=r'''<script>{const mq=matchMedia('(min-width:1061px)');const V=document.querySelector('.nview'),F=V.querySelector('.vf'),X=V.querySelector('.vx');
const W=document.querySelector('.nwrap');const sel=n=>{if(W.classList.contains('open')){W.classList.remove('fx1','fx2');void W.offsetWidth;W.classList.add('fx2')}else W.classList.add('open','fx1');document.querySelectorAll('.nw.sel').forEach(x=>x.classList.remove('sel'));n.classList.add('sel');const u=n.dataset.u;
V.querySelector('.vt').textContent=n.dataset.t;V.querySelector('.vs').textContent=n.dataset.s;V.querySelector('.vo').href=u;X.querySelector('.vo2').href=u;
if(n.dataset.emb==='1'){X.hidden=true;F.hidden=false;if(F.getAttribute('src')!==u)F.setAttribute('src',u)}else{F.hidden=true;F.removeAttribute('src');X.hidden=false}
const A=document.querySelector('.nsum');A.querySelector('.ss').textContent=n.dataset.s;A.querySelector('.sl').innerHTML=n.querySelector('.sm').innerHTML;const q=n.querySelector('.si0');A.querySelector('.si span').textContent=q?q.lastChild.textContent:'';A.querySelector('.si').hidden=!q};
const close=()=>{if(!W.classList.contains('open')||W.classList.contains('closing'))return;W.classList.remove('fx1','fx2');W.classList.add('closing');setTimeout(()=>{W.classList.remove('open','closing');document.querySelectorAll('.nw.sel').forEach(x=>x.classList.remove('sel'))},650)};document.querySelector('.vc').addEventListener('click',close);document.addEventListener('keydown',e=>{if(e.key==='Escape'&&mq.matches)close()});document.addEventListener('click',e=>{const t=e.target.closest('a.nt');if(!t||!mq.matches)return;e.preventDefault();sel(t.closest('.nw'))});
const first=()=>{if(mq.matches&&!document.querySelector('.nw.sel')){const h=location.hash.match(/^#a(\d+)$/),a=h&&document.getElementById('a'+h[1]);if(a){sel(a);a.scrollIntoView({block:'nearest'})}}};
first();mq.addEventListener('change',first);}</script>
'''
def build(out,gh=False):
    head,rest=out.split('<main class="w">',1)
    scripts=rest[rest.index('<script>'):]
    head=re.sub(r'<div class="w intro">.*?</div></header>','<div class="w intro"><h1 class="tabs"><a class="tb" href="index.html">주간 경제 동향</a><span class="tsep" aria-hidden="true">|</span><span class="tb on" aria-current="page">뉴스</span></h1><p class="ml">'+NEWS_PERIOD+' 주요 기사 · '+('기사별로 텔레그램·카카오톡 바로 보내기' if N else '이번 주 기사는 토요일 최종본에서 정리')+'</p></div></header>',head,flags=re.S)
    nav='<nav class="nv"><div class="w">'+''.join(f'<a href="#n-{i}">{c}</a>' for i,c in enumerate(CATS))+'</div></nav>'
    head=re.sub(r'<nav class="nv">.*?</nav>',nav,head,flags=re.S)
    head=head.replace('<title>주간 경제 동향 · ','<title>주간 경제 뉴스 · ',1)
    body='<main class="w news"><div class="nwrap"><div class="ncol">'
    for i,c in enumerate(CATS):
        items=sorted([n for n in N if n[1]==c],key=lambda n:-md(n[0]))
        if not N:
            body+=f'<section class="card" id="n-{i}"><header class="sh"><span class="sn">{i+1:02d}</span><h2>{c}</h2></header><div class="nl"><p class="nx">—</p></div></section>'
            continue
        if not items: continue
        body+=f'<section class="card" id="n-{i}"><header class="sh"><span class="sn">{i+1:02d}</span><h2>{c}<span class="hu">({len(items)}건)</span></h2></header><div class="nl">'
        for d,_,src,t,s,u in items:
            nid=N.index((d,_,src,t,s,u))
            tg='https://t.me/share/url?url='+up.quote(u,safe='')+'&text='+up.quote(t,safe='')
            body+=(f'<article class="nw" id="a{nid}" data-id="{nid}" data-emb="{0 if (nid in NOEMB or not gh) else 1}" data-s="{html.escape(src)} · {d}" data-t="{html.escape(t)}" data-u="{html.escape(u)}"><div class="nm"><span class="nd">{d}</span><span class="ns">{html.escape(src)}</span></div>'
                   f'<a class="nt" href="{html.escape(u)}" target="_blank" rel="noopener">{html.escape(t)}</a><p class="nx">{html.escape(s)}</p><p class="si0"><b>▶ 시사점</b>{html.escape(IMP[nid])}</p>'
                   f'<div class="nb"><a class="sb tg" href="{html.escape(tg)}" target="_blank" rel="noopener">텔레그램</a>{kk_btn(nid,gh)}<button type="button" class="sb cp">링크 복사</button></div><ul class="sm" hidden>'+''.join(f'<li>{html.escape(x)}</li>' for x in SUM[nid])+f'</ul></article>')
        body+='</div></section>'
    body+=('</div><section class="nview" aria-label="기사 보기"><div class="vh"><div><span class="vs"></span><b class="vt"></b></div><div class="vbtn"><a class="vo" target="_blank" rel="noopener">원문 새 창 ↗</a><button type="button" class="vo vc" title="원문·핵심요약을 닫고 기사 목록을 넓게 봅니다 (Esc)">목록 넓게 ✕</button></div></div>'
           '<div class="vb"><iframe class="vf" title="기사 원문" referrerpolicy="no-referrer"></iframe><div class="vx" hidden><p>이 언론사는 다른 사이트 안에서 기사를 보여주지 않도록 막아 두었습니다.</p><a class="vo2 sb" target="_blank" rel="noopener">원문 새 창으로 열기</a></div></div></section>'
           '<aside class="nsum" aria-label="핵심요약"><h3>핵심요약</h3><p class="ss"></p><ul class="sl"></ul><p class="si"><b>▶ 시사점</b><span></span></p></aside></div>')
    body+='</main><div id="toast" role="status"></div>\n<footer class="w">기사 제목·링크는 각 언론사 원문 · 요약은 원문을 바탕으로 짧게 정리</footer>\n'
    js="""<script>{const T=document.getElementById('toast');let h;const toast=m=>{T.textContent=m;T.classList.add('on');clearTimeout(h);h=setTimeout(()=>T.classList.remove('on'),2200)};
const copy=async s=>{try{await navigator.clipboard.writeText(s);return true}catch(e){const a=document.createElement('textarea');a.value=s;a.style.position='fixed';a.style.opacity='0';document.body.appendChild(a);a.select();let ok=false;try{ok=document.execCommand('copy')}catch(e){}a.remove();return ok}};
document.addEventListener('click',async e=>{const b=e.target.closest('.sb');if(!b||b.tagName==='A')return;const n=b.closest('.nw'),t=n.dataset.t,u=n.dataset.u;
if(b.classList.contains('kk')){if(navigator.share){try{await navigator.share({title:t,text:t,url:u});return}catch(err){if(err&&err.name==='AbortError')return}}
const ok=await copy(t+'\\n'+u);toast(ok?'복사됨 · 카카오톡 대화방에 붙여넣기':'복사 실패 · 링크를 길게 눌러 복사');return}
const ok=await copy(t+'\\n'+u);toast(ok?'링크 복사됨':'복사 실패')});}</script>
"""
    if gh:
        js=js.replace("if(b.classList.contains('kk')){","if(b.classList.contains('kk')){if(window.Kakao&&Kakao.isInitialized&&Kakao.isInitialized()){const go=new URL('go.html?id='+n.dataset.id,location.href).href;try{Kakao.Share.sendDefault({objectType:'text',text:t+'\\n'+n.dataset.s,link:{mobileWebUrl:go,webUrl:go},buttonTitle:'기사 보기'});return}catch(err){}}")
        js='<script src="config.js?v=20261219"></script>\n<script src="https://t1.kakaocdn.net/kakao_js_sdk/2.7.4/kakao.min.js" crossorigin="anonymous"></script>\n<script>try{if(window.Kakao&&window.KAKAO_JS_KEY&&!Kakao.isInitialized())Kakao.init(window.KAKAO_JS_KEY)}catch(e){}</script>\n'+js
    return head+body+js+PCJS+scripts

def go_page():
    import json
    urls=json.dumps([n[5] for n in N])
    return f'''<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>기사로 이동</title><meta name="robots" content="noindex"></head>
<body style="font:16px/1.6 sans-serif;padding:24px"><p id="m">기사로 이동 중…</p>
<script>{{const U={urls};const i=parseInt(new URLSearchParams(location.search).get('id'),10);const u=U[i];
if(u){{document.getElementById('m').innerHTML='';const a=document.createElement('a');a.href=u;a.textContent='기사 열기';document.getElementById('m').append('이동하지 않으면 ',a);location.replace(u)}}else document.getElementById('m').textContent='기사를 찾을 수 없습니다.'}}</script></body></html>'''

def restack(h):
    """Move title tabs into a sticky block together with the tab bar; subtitle goes to top of main."""
    m=re.search(r'<div class="w intro">(<h1 class="tabs">.*?</h1>)<p class="ml">(.*?)</p></div></header>',h,flags=re.S)
    h1,ml=m.group(1),m.group(2)
    h=h.replace(m.group(0),'</header>')
    nv=re.search(r'<nav class="nv">.*?</nav>',h,flags=re.S).group(0)
    h=h.replace(nv,f'<div class="stk"><div class="w ttl">{h1}</div>{nv}</div>',1)
    # 안내 문구는 핵심 3줄 박스가 있으면 그 아래(지표 카드 위)에, 없으면 본문 맨 위에
    h=re.sub(r'(<main class="w[^"]*">\s*(?:<section class="t3".*?</section>)?)',lambda x:x.group(1)+f'<p class="lead">{ml}</p>',h,count=1,flags=re.S)
    h=h.replace("document.querySelector('.nv');const f=","document.querySelector('.stk');const f=")
    # 주간·월간·연간 전환 줄(header)도 스크롤해도 위에 고정: 높이를 재서 바로가기 줄을 그 아래에 붙임
    js=("<script>(()=>{const r=document.documentElement,t=document.querySelector('header.top'),s=document.querySelector('.stk');"
        "const f=()=>{r.style.setProperty('--toph',t.offsetHeight+'px');if(s)r.style.setProperty('--navh',s.offsetHeight+'px')};"
        "f();addEventListener('resize',f);addEventListener('load',f);"
        # 뉴스 PC 3단 화면: 분류 바로가기는 왼쪽 기사 목록 안에서만 스크롤(창 전체가 밀려 올라가지 않게)
        "const W=document.querySelector('.nwrap');if(W)document.querySelectorAll('.nv a[href^=\"#\"]').forEach(a=>a.addEventListener('click',e=>{"
        "if(innerWidth<1061)return;const t=document.querySelector(a.getAttribute('href'));if(!t)return;"
        "let c=t.parentElement;while(c&&c!==W&&!(c.scrollHeight>c.clientHeight&&/auto|scroll/.test(getComputedStyle(c).overflowY)))c=c.parentElement;"
        "if(!c||c===W)return;e.preventDefault();c.scrollTo({top:t.getBoundingClientRect().top-c.getBoundingClientRect().top+c.scrollTop-8,behavior:'smooth'});history.replaceState(null,'',a.getAttribute('href'))}))"
        "})()</script>")
    h=h.replace('</body>',js+'</body>',1)
    return h
