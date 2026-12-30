# appended to gen2.py output: builds news.html from index.html shell
import re, html, urllib.parse as up
# 그 주(지난주 토요일~이번 주 금요일) 기사만 넣음. 매 업데이트 때 그 주 기사로 갱신하고, 더 중요한 기사가 나오면 교체 (사용자 지정, 26/12/22)
N=[
('12/28', '금융', '서플(SBS Biz)', "보험사에 묶인 돈 39조 풀린다…배당 '청신호'", '해약환급금준비금 규제 손질로 생·손보사 약 39조원 부담 완화, 26년 결산부터 적용.', 'https://supple.kr/news/cmy6x3tvyfe86z2y9ntr7l4za'),
('12/29', '금융', '뉴데일리', '저축은행 특별계정 내년 말까지 연장 … 1.5조 결손 해소 나선다', '예금자보호법 개정안 국회 통과로 저축은행 특별계정 운영 기한이 27년 말로 1년 늘어남.', 'https://biz.newdaily.co.kr/site/data/html/2026/12/29/2026122950331.html'),
('12/29', '금융', '아시아경제', '블록체인 송금·결제에 망분리 규제 푼다…스테이블코인은 제외', '금융위, 블록체인 송금·결제 시험을 위한 망분리 특례를 27년 1월 혁신금융서비스 지정으로 추진.', 'https://view.asiae.co.kr/article/2026122911594407961'),
('12/28', '증권', 'Businesskorea', '[마감시황] 미·중 반도체 전운과 개인 2.1조 ‘팔자’에 코스피 2% 급락 5,139선 후퇴….극적 반등한 코스닥', '수출통제법 발효 확정과 대주주 양도세 회피 매도에 코스피 △2.05%, 코스닥은 보합권 상승.', 'https://www.businesskorea.co.kr/news/articleView.html?idxno=284789'),
('12/29', '증권', 'Businesskorea', '[마감 시황] 배당락·美 쿠바 공습 악재 뚫은 저가 매수세…코스피 5,238선 회복·코스닥 3.27% 급등', '전날 양도세 회피 매도가 끝나자 저가 매수가 들어와 코스피 +1.93%, 코스닥 +3.27%.', 'https://www.businesskorea.co.kr/news/articleView.html?idxno=284896'),
('12/27', '부동산', '아시아경제', "총수도 없는데 '대기업 딱지'…노후자금 굴리다 날벼락 맞은 공제회들[부동산AtoZ]", '공제회가 출자한 리츠 자산이 대기업집단 지정에 합산되자 리츠협회가 제외를 건의.', 'https://view.asiae.co.kr/article/2026122618590979134'),
('12/27', '업계', '한국경제', "'농슬라' 대동 M&A에 印 타페·美 PEF 참전", '회생절차를 밟는 농기계 1위 대동 인수전에 인도 타페와 미국 PEF 플래티넘에쿼티가 참여.', 'https://www.hankyung.com/article/2026122740981'),
('12/27', '가상자산', '테크M', "금융위 '디지털자산기본법' 결국 해 넘긴다...거래소 지분 제한·스테이블코인 발행 이견 여전", '거래소 대주주 지분 20% 제한과 은행 중심 스테이블코인 발행을 두고 이견이 남아 연내 입법 어려울 전망.', 'https://www.techm.kr/news/articleView.html?idxno=158688'),
('12/28', '해외경제', '서울경제', '트럼프 “대중 반도체 수출통제법 서명 않고 발효 허용”', '서명 의사를 밝혔던 트럼프가 입장을 바꿔 서명도 거부권도 없이 법안 발효를 허용.', 'https://m.sedaily.com/article/20131432'),
('12/28', '해외경제', '파이낸셜뉴스', '美, 쿠바 석유봉쇄 1년만에… 정밀폭탄 32발 새벽 기습 투하 [美, 쿠바 공습]', '미국이 아바나 군사시설을 정밀폭탄 32발로 공습, 지상군 투입이나 추가 공격 계획은 없다고 밝힘.', 'https://www.fnnews.com/news/202612282052215813'),
('12/31', '해외경제', 'CBC뉴스', '연준 12월 의사록…"물가 진전 정체", 거의 모든 참석자 추가 인상 적절', '12월 FOMC 의사록에서 물가 둔화가 멈췄다는 평가와 함께 대부분 위원이 추가 인상을 지지한 것으로 확인.', 'https://cbci.co.kr/news/articleView.html?idxno=640241'),
('12/30', '증권', 'Businesskorea', "[마감 시황] ‘9천피’ 찍고 롤러코스터 탄 26년 증시…코스피 5,177선·코스닥 779선으로 폐장", '미 반도체주 약세에 코스피 △1.16%로 올해 거래를 마쳤고, 코스닥은 바이오·2차전지 순환매에 +2.27%.', 'https://www.businesskorea.co.kr/news/articleView.html?idxno=285012'),
]
SUM=[
['생명보험사 24조3천억원, 손해보험사 14조4천억원 등 약 39조원의 적립 부담 완화', '해약환급금준비금은 23년 34조원에서 26년 9월 말 67조원으로 거의 두 배', '금융위가 준비금 규제를 손질하고 변액보험을 적립 대상에서 제외, 26년 결산부터 적용', '25년 결산 때 상장 보험사 10곳 중 7곳이 배당하지 못함', '설계사 수수료 직접 규제, 예상 손해율을 낮게 잡으면 준비금을 더 쌓게 하는 보완책 검토'],
['예금자보호법 개정안 국회 본회의 통과, 특별계정 기한 26/12/31 → 27/12/31', '26년 말 남은 결손 약 1조5천억원 해소가 연장 이유', '은행·보험·금융투자는 예보료의 45%, 저축은행은 예보료 전액을 특별계정에 냄', '11년 부실 정리에 31곳 27조2천억원 투입, 25년 말까지 약 22조9천억원 상환'],
['27년 1월부터 블록체인 송금·결제 시험용 혁신금융서비스 지정 절차 시작', '대상은 금융회사, 전자금융감독규정 망분리 규제에 특례 부여', '스테이블코인 발행·이를 활용한 송금·결제는 제외, 입법에 따라 별도 검토', '체인에는 최소 정보만 기록, 개인신용정보는 암호화해도 직접 기록 금지'],
['코스피 5,139.09(△2.05%), 장중 5,125.49까지 하락', '개인 2조1,605억원 순매도, 기관 1조7,012억원·외국인 5,256억원 순매수', '미 대중 반도체 수출통제법 발효 확정과 중국의 희토류 보복 우려, 배당락을 앞둔 매도·양도세 회피 물량이 겹침', '코스닥 737.70(+0.06%), 바이오·보안·로봇 개별 종목 강세로 장중 낙폭 만회'],
['코스피 5,238.44(+1.93%), 코스닥 761.80(+3.27%)', '배당락일·쿠바 공습 악재에도 전날 대주주 양도세 회피 매도가 끝나 저가 매수 유입', '코스피는 개인 5,429억원 순매수, 외국인 4,195억원·기관 918억원 순매도', '코스닥은 외국인·기관이 바이오·2차전지를 사들여 삼천당제약 +20.3% 등 급등', '원/달러 1,330.3원(△5.5원), 장중 2주 만의 최저'],
['한국리츠협회, 공제회 출자 리츠를 공시대상기업집단 합산에서 빼 달라고 건의', '한 대형 리츠 운용사 출자금 6조9,586억원 중 공제회 자금 1조5,566억원(22.4%)', '교직원공제회는 리츠 6곳에 7,300억원을 냈지만 공정위는 리츠 자산 4조7,200억원을 합산', '교직원공제회는 8월 이후 신규 리츠 투자 중단, 행정공제회는 기존 리츠 지분 매각 추진', '국민연금·사학연금은 공공기관 지배 집단으로 제외돼 형평성 논란'],
['국내 1위 농기계 업체 대동, 12/18 회생절차 신청 후 ARS 적용 요청', '매각 대상은 김준식 회장 등 특수관계인 지분 34.6%', 'IB업계 추산 경영권 지분 가치 1,000억~1,500억원, 기업가치 1조5,000억~1조6,000억원', '인도 타페(세계 3위 트랙터)·미 PEF 플래티넘에쿼티(운용자산 약 64조원) 참여, LS엠트론·어피니티도 검토', '이달 말 비구속 제안을 받고 27년 1월 말~2월 초 최종 후보 선정 예정'],
['금융위 정부안: 거래소를 디지털자산플랫폼운영자로 규정, 대주주 지분 20% 제한', '금융위 승인 시 최대 34%까지 보유 가능한 예외, 세부 요건은 하위 법령에 위임', '원화 스테이블코인은 은행이 과반 지분을 가진 컨소시엄 중심 발행안', '은행권과 비은행권 시각차가 커 업계는 연내 입법이 어렵다고 봄', '쟁점: 지분 제한 적용 범위, 기존 사업자 경과조치, 컨소시엄 구성 요건'],
['트럼프, 27일(현지) 트루스소셜에서 대중 반도체 수출통제법에 서명하지 않겠다고 밝힘', '거부권도 시사하지 않아 서명 없이 발효될 전망', '24일까지는 서명하겠다고 했다가 입장을 바꿈', '법안 핵심: 반도체 수출 의회 감독 강화, 첨단 반도체 밀반출 방지, 동맹국 장비 수출통제 강화', '트럼프는 이 법이 중국의 미국산 농산물 구매 확대 계획을 무산시켰다고 주장'],
['트럼프, 28일(현지) 쿠바 수도 아바나의 군사시설 공습으로 무기 파괴했다고 발표', '정밀폭탄 32발 사용, F-35 투입, 지상군은 동원되지 않음', 'CBS: 새벽에 시작돼 아바나 창고 4곳 타격, 추가 공격 계획은 없음', '미국은 26년 들어 쿠바 연료 공급을 막아 석유 봉쇄가 1년 가까이 이어짐', '공습 뒤 달러지수 선물 +0.33%, 미국채 10년물 금리 1bp 하락'],
['12/8~9 회의에서 12명 전원 찬성으로 기준금리 25bp 인상(4.00~4.25%) 결정', '참석자들은 물가가 2%로 내려가는 흐름이 멈췄다고 평가, 거의 모두 물가 상방 위험을 지적', '일부는 50bp 인상도 검토했으나 25bp로 의견 모음, 거의 모든 참석자가 추가 인상이 적절하다고 봄', '27년 말 정책금리 전망 중간값 4.6%(9월 전망 4.1%), 다음 회의는 27/1/26~27'],
['코스피 5,177.80(△1.16%), 장중 5,137.86까지 하락', '미 반도체주 약세·수출통제법 발효 임박에 D램 계약가 상승 둔화 전망이 겹쳐 메모리 피크아웃 우려', '외국인 2,461억원·기관 9,194억원 순매도, 개인 1조1,406억원 순매수', '코스닥 779.11(+2.27%), 2차전지·바이오·로봇주 저가 매수와 순환매', '코스피 연간 +22.9%(상반기 +101.1%, 하반기 △38.9%), 코스닥 연간 △15.8%'],
]
IMP=[
'보험사 배당 여력 확대 가능성, 판매 수수료 규제 강화는 비용 요인',
'저축은행 예보료 부담 1년 연장, 업계 비용 부담 지속 가능성',
'송금 핀테크의 블록체인 활용 여부는 추가 확인 필요',
'연말 개인 매도 집중으로 변동성 확대, 배당락 후 수급 회복 여부 주목',
'연말 매도 압력 해소로 수급 정상화 여부 주목',
'공제회 리츠 출자 위축 시 리츠 자금 조달 여건 악화 가능성',
'회생 기업 M&A에 외국계 자본 참여 확대, 국내 PEF 경쟁 심화 가능성',
'거래소 지분 구조·스테이블코인 발행 주체 불확실성 장기화',
'국내 반도체 대중 수출·중국 공장 운영 영향 점검 필요',
'지정학 위험 확대로 달러 강세·위험회피 심리 강화 가능성',
'1월 추가 인상 가능성 확대, 원화 약세·국내 금리 상승 압력 지속 가능성',
'하반기 급락 뒤 외국인 이탈 지속, 새해 수급 회복 여부 주목',
]
NEWS_PERIOD="12/26~1/1"
NOEMB={0, 9}  # 사이트가 미리보기를 막은 기사 번호(예: supple.kr, mt.co.kr, fnnews.com)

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
    _show=[(i,c) for i,c in enumerate(CATS) if (not N) or any(x[1]==c for x in N)]  # 기사 없는 분류는 메뉴에서 뺌
    nav='<nav class="nv"><div class="w">'+''.join(f'<a href="#n-{i}">{c}</a>' for i,c in _show)+'</div></nav>'
    head=re.sub(r'<nav class="nv">.*?</nav>',nav,head,flags=re.S)
    head=head.replace('<title>주간 경제 동향 · ','<title>주간 경제 뉴스 · ',1)
    body='<main class="w news"><div class="nwrap"><div class="ncol">'
    for i,c in enumerate(CATS):
        items=sorted([n for n in N if n[1]==c],key=lambda n:-md(n[0]))
        if not N:
            body+=f'<section class="card" id="n-{i}"><header class="sh"><span class="sn">{i+1:02d}</span><h2>{c}</h2></header><div class="nl"><p class="nx">—</p></div></section>'
            continue
        if not items: continue
        _no=[k for k,_ in _show].index(i)+1
        body+=f'<section class="card" id="n-{i}"><header class="sh"><span class="sn">{_no:02d}</span><h2>{c}<span class="hu">({len(items)}건)</span></h2></header><div class="nl">'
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
