# appended to gen2.py output: builds news.html from index.html shell
import re, html, urllib.parse as up
N=[
("12/14","해외경제","bloomingbit","일본은행, 이번 주 기준금리 1.5% 인상 전망…37년 만에 연간 세 차례 인상","BOJ가 12/17~18 회의에서 1.25%→1.5% 인상할 것이라는 시장 전망을 정리한 사전 기사.","https://bloomingbit.io/feed/news/126595"),
("12/16","증권","MTN","기관 매수세에 오천피 사수…코스닥 1%↓ [MTN 마감시황]","외국인 매도에도 기관 순매수로 코스피 5,039.69 마감, 마이크론 실적 앞두고 경계감.","https://news.mtn.co.kr/article/2026121615453456981"),
("12/15","증권","MTN","코스피, AI 투자 불확실성에 2%대 하락… 반도체주 약세 [MTN 마감시황]","AI 투자 우려와 미국 추가 인상 우려로 코스피 2.36% 하락, 외국인 대규모 순매도.","https://news.mtn.co.kr/article/2026121516010691197"),
("12/16","업계","MTN","내년부터 유동성비율 규제 전 증권사로 확대된다","금융위 의결로 유동성비율 규제가 49개 전 증권사로 확대, 신조정유동성비율 단계 도입.","https://news.mtn.co.kr/article/2026121617093991918"),
("12/15","업계","SBS Biz","저축은행 지역기업 대출한도 늘린다…대형사 주식 보유한도 2배","중·대형사 지역 대출한도 상향, 자산 5조 이상 대형사 주식 보유한도 50→100%로 확대.","https://biz.sbs.co.kr/amp/article/20000352960"),
("12/15","금융","CEO스코어데일리","11월 신규취급액 코픽스 3.74%…2년11개월 만에 '최고치'","코픽스 3개월 연속 상승, 변동형 주담대 금리 추가 상승 압력.","https://ceoscoredaily.com/page/view/2026121517391665349"),
("12/14","업계","SBS Biz","국내 리츠 자산규모 130조원…10년만 4배 '쑥'","리츠 자산 129.8조원으로 급성장했지만 5년간 법령 위반 812건 적발.","https://biz.sbs.co.kr/amp/article/20000352564"),
("12/9","업계","SBS Biz","내년 실손보험료 또 오른다…4세대 최대 20% 인상 전망","업계는 평균 8~10% 인상 거론, 4세대는 20% 안팎 인상 필요 주장.","https://supple.kr/news/cmxfjivxcjbufdgw0ccg60wb2"),
("12/16","가상자산","블록미디어","비트코인 4만달러에 3600억원 매수벽…글래스노드 \"저점 재시험 경계\"","BTC 4.5만달러대 공방, 4만달러 부근 대기 매수와 저점 재시험 경고가 공존.","https://www.blockmedia.co.kr/archives/1179553"),
("12/11","부동산","KB부동산","서울 매수심리 1년 9개월 만에 50선 붕괴… 서울/경기 집값 상승폭 둔화","KB 12/7 조사 기준 서울 매수우위지수 50 아래로, 강남구 낙폭 확대.","https://kbthink.com/realestate/issue/data-261211.html"),
("12/10","부동산","이투데이","서울 집값 낙폭 확대에 분당ㆍ과천도 하락⋯수도권 조정 장기화하나","부동산원 기준 서울 아파트 0.05% 하락, 경기 상급지로 약세 확산.","https://etoday.co.kr/news/view/2659430"),
("12/19","가상자산","디지털애셋","국내 주간 코인 거래대금 20조→12조...1주새 39%↓","12/11~18 국내 5대 거래소 거래대금 약 12.3조원, 업비트 점유율 59.2%로 1위 유지.","https://www.digitalasset.works/news/articleView.html?idxno=45057"),
("12/18","가상자산","제민일보","업비트·빗썸, 시빅(CVC)·아하토큰(AHT) 상장폐지…내년 1월 18일 거래 종료","유의종목 지정 한 달여 만에 두 거래소가 함께 상장폐지 결정, 출금은 2/17까지.","https://www.jemin.com/news/articleView.html?idxno=852890"),
("12/16","해외송금","녹색경제신문","이나인페이 공모가 87.5% 고평가…IPO 의견 ‘부정적’-리서치알음","리서치알음, 해킹 피해·비교기업 선정·높은 구주매출 비중을 들어 적정 공모가 3,700~4,400원 제시.","https://www.greened.kr/news/articleView.html?idxno=357703"),
("12/9","해외송금","머니투데이","이나인페이, 증권신고서 정정 제출… IPO 일정 내년 1월로 순연","1호 소액해외송금사 이나인페이, 11월 보안사고를 반영해 청약을 27년 1월로 연기.","https://www.mt.co.kr/stock/2026/12/09/2026120910092364061"),
("12/14","해외송금","파이낸셜뉴스","케이뱅크, SBI홀딩스와 스테이블코인 송금 협력...한·일 결제망 구축","케이뱅크가 엔화 스테이블코인 JPYSC와 자체 '스왑풀' 기술로 한·일 송금 검증 추진.","https://www.fnnews.com/news/202612141001315179"),
("12/7","해외송금","녹색경제신문","한패스, 해외송금 점유율 확대에 플랫폼 사업 다각화…실적 턴어라운드 기대-리서치알음","이나인페이 해킹 이후 한패스로 고객 유입, 27년 영업이익 92억원 흑자전환 전망.","https://www.greened.kr/news/articleView.html?idxno=356584"),
("12/3","해외송금","스페셜경제","가상자산 해외 이전 관리 강화…외환거래법 개정 시행","소액해외송금·PG 등을 '해외지급결제업무'로 통합, 선불수단 이용 소액해외송금 연 10만달러 허용.","https://www.speconomy.com/news/articleView.html?idxno=420666"),
]

# 기사별 요약 (원문을 바탕으로 Claude가 정리) — N과 같은 순서
SUM=[
["시장은 12/17~18 회의에서 0.25%p 올린 1.5%를 예상","실현되면 올해 세 번째, 연 3회 인상은 1989년 이후 처음","배경: 물가 압력 지속, 연준 긴축에 따른 엔화 약세","부담: 3분기 가계소비 감소로 경제 역성장","일부 IB는 내년 6월까지 2%까지 인상 가능성 제시"],
["코스피 5,039.69(+0.59%), 장중 4,800선까지 밀렸다가 회복","기관 2,160억원 순매수, 외국인 9,410억원·개인 1,980억원 순매도","부담 요인: 뉴욕증시 AI 수익성·고금리 우려, 마이크론 실적 경계, 연말 수급","코스닥 732.52(△1.08%), 원/달러 1,350.0원(+5.6원)"],
["코스피 5,010.04(△2.36%)로 5,000선 간신히 방어","외국인 2조8,000억원 순매도, 개인·기관은 순매수","AI 투자 회수 우려와 미국 추가 금리 인상 우려가 겹침","반도체 대형주 약세, 코스닥은 740.52(+0.86%)","이번 주 미 PPI·마이크론 실적이 변동성 변수"],
["유동성비율 100% 의무 대상이 23개사 → 전체 49개 증권사로 확대","유동자산에 할인율, 유동부채에 우발채무를 반영한 '신조정유동성비율' 도입","종투사 등 27년 85% → 29년 100%, 중소형사 27년 75% → 31년 100% 단계 상향","업계 의견 반영해 일부 산정 기준 완화, 27/1/1 시행"],
["중·대형사 지역 법인 대출한도 120억 → 수도권 140억·비수도권 150억원","자산 5조원 이상 대형사 주식 보유한도 자기자본 50% → 100%","레버리지 ETF는 배율을 곱해 보유액 산정(건전성 강화)","1/25까지 입법예고, 내년 상반기 개정 완료 목표"],
["11월 신규취급액 코픽스 3.74%(+0.12%p), 23년 12월 이후 최고","9월부터 3개월 연속 상승, 오름폭은 0.25 → 0.19 → 0.12%p로 축소","잔액기준 3.38%, 신잔액기준 3.02%로 2년 만에 3%대","변동형 주담대 금리 상승으로 이어지는 구조"],
["9월 말 리츠 자산 129.8조원, 17년 말 대비 4배 이상","리츠 수 193개 → 480개","운용 자산은 주택 43.7%, 오피스 34.1%","21~25년 법령 위반 812건 적발, 감독 강화 요구"],
["내년 실손보험료 평균 8~10% 인상 거론(올해 7.8%)","업계 요구: 1·2세대 4~6%, 3세대 15% 안팎, 4세대 20%대","손해율이 높아 최근 5년 누적 적자 10조원 가까이","도수치료 관리급여 전환 효과 반영 여부가 변수, 12월 중 확정"],
["BTC 4.5만달러대, 사상 최고가 대비 63% 넘게 하락","3.8만~4.1만달러 구간에 2.5억달러 이상 매수 대기 주문","고레버리지·연준 인상·강달러로 저점 재시험 가능성 경고","5.1만달러 회복은 반등 신호, 3.8만달러 이탈은 경계 신호"],
["KB 12/7 조사 서울 매매 +0.04%(전주 0.09%에서 둔화), 전세 +0.13%","강남구 △0.36%로 3년 10개월 만에 최대 하락, 강동·마포 하락 전환","서울 매수우위지수 44.4(△2.5p), 3주 연속 하락·연중 최저"],
["부동산원 12/7 조사 서울 아파트 △0.05%, 2주 연속 하락","송파 △0.58%·강남 △0.38%·서초 △0.23%, 외곽 상승폭도 둔화","분당·과천도 하락 전환","금리 상승·증시 변동성·대출 규제로 매수 심리 위축, 전세는 +0.10%"],
["집계 기간 12/11 14시~12/18 14시, 5대 거래소 합산 약 12.3조원","전주 약 20.1조원보다 38.6%(약 7.8조원) 감소","점유율: 업비트 59.2%(△2.4%p), 빗썸 27.3%(+1.8%p), 코인원 9.4%, 디지털엑스 4.1%","고팍스는 11/6부터 입출금·매매 중단으로 집계 제외"],
["업비트·빗썸이 12/18 16시 공지로 CVC·AHT 상장폐지 결정","매매는 27/1/18 15시 종료, 출금은 27/2/17 15시까지","유의종목 지정 한 달여 만의 결정","입금이 막혀 거래소 안팎 가격 차이 확대"],
["리서치알음 IPO 의견 '부정적', 적정 기업가치 965억원 제시","희망공모가 하단 기준 기업가치 1,809억원보다 87.5% 높다는 평가","근거: 11월 해킹으로 약 25억원 유출, 같은 송금업체 한패스를 비교기업에서 제외","공모 640만주 중 구주매출 비중 45.3%","적정 공모가 3,700~4,400원(희망 7,500~10,500원)"],
["11/26 자금관리 시스템 전자적 침해, 회사는 고객자금이 아닌 운영자금이라고 설명","고객 258명 개인정보 유출도 추가 확인돼 신고","수요예측 27/1/8~14, 일반청약 27/1/19~20로 순연","공모 예정 480억~672억원"],
["케이뱅크, 일본 SBI홀딩스와 스테이블코인 해외송금 MOU(12/14)","SBI신세이은행의 신탁형 엔화 스테이블코인 JPYSC로 송금 구조 검증","유동성 풀에 각국 스테이블코인을 모아 블록체인으로 처리하는 '스왑풀' 방식","목표: SWIFT·중계은행 1~5영업일 → 수 초~수 분, 수수료 절감","국내 스테이블코인 법제화 일정에 맞춰 상용화 검토"],
["리서치알음, 한패스 투자의견 '긍정적'·적정주가 1만1,600원","11월 말 이나인페이 해킹(약 25억원) 이후 한패스로 고객 유입 가속","12월 일평균 송금 건수 전월 같은 기간 대비 두 자릿수 증가","월 별도 적자 7월 5.4억원 → 9월 1.1억원, 10월 흑자 추정","27년 매출 899억원(+29.4%)·영업이익 92억원 흑자전환 전망"],
["개정 외국환거래법·시행령·규정 12/3 시행","소액해외송금·PG·선불 등 핀테크 외국환업무를 '해외지급결제업무'로 통합, 전자결제대금예치·전자고지결제 2개 업종 신설","본인 명의 선불전자지급수단으로 소액해외송금 연 10만달러 허용","유학생 등록금·기숙사비를 등록 PG사로 납부 가능","가상자산이전업자 26곳 등록, 이전 내역은 한국은행 보고"],
]
# 기사별 시사점 (핵심요약 아래 '▶ 시사점') — N과 같은 순서, 원문 사실에 근거해 한 문장
IMP=[
"일본 금리 상승이 이어지면 엔화 약세 완화와 글로벌 채권금리 상승 압력 요인",
"AI 수익성 우려 속 외국인 매도 지속, 마이크론 실적이 반도체 투자심리의 분기점",
"5,000선이 지지선 역할, 미 PPI·마이크론 실적 결과에 따라 변동성 확대 가능",
"중소형 증권사는 유동자산 확충·우발채무 관리 부담 확대, PF 익스포저 축소 유인",
"저축은행의 지역 대출 여력과 대형사 운용 자율성 확대, 투자 건전성 관리는 과제",
"변동형 주담대 금리 상승 압력 지속, 가계 이자 부담 증가와 대출 수요 위축 요인",
"리츠가 부동산 자금조달 창구로 커졌지만 내부통제·감독 강화가 함께 필요",
"보험료 인상으로 가입자 부담 확대, 손해율 개선 여부가 보험사 실적의 핵심 변수",
"단기 저점 재시험 가능성, 연준 정책과 달러 흐름이 반등 여부를 좌우",
"강남권 중심 매수심리 위축, 금리 상승기 서울 집값 조정 확대 가능성",
"하락세가 경기 상급지로 확산, 대출 규제·금리 부담으로 거래 위축 장기화 가능성",
"거래 급감으로 거래소 수수료 수익 감소, 업비트 우위 속 점유율 경쟁 지속",
"상장폐지 종목은 유동성 급감, 투자자는 출금 기한(27/2/17) 안에 자산 이전 필요",
"해킹 리스크가 송금 핀테크 밸류에이션 할인 요인으로 작용, 공모가 조정 압력",
"보안사고가 상장 일정 지연으로 이어져 송금업계 전반의 보안 투자 확대 압력",
"스테이블코인 송금 상용화 시 기존 송금업체의 수수료·속도 경쟁력 약화 가능성",
"경쟁사 보안사고가 반사이익으로 연결, 송금 시장 점유율은 보안·신뢰가 좌우",
"해외지급결제업으로 업무 범위 확대, 송금 핀테크의 신규 서비스·제휴 기회 확대",
]
assert len(IMP)==len(N)==len(SUM)
NOEMB={7,14,15}  # 사이트가 미리보기를 막은 기사(supple.kr, mt.co.kr, fnnews.com)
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
    head=re.sub(r'<div class="w intro">.*?</div></header>','<div class="w intro"><h1 class="tabs"><a class="tb" href="index.html">주간 경제 동향</a><span class="tsep" aria-hidden="true">|</span><span class="tb on" aria-current="page">뉴스</span></h1><p class="ml">12/3~19 주요 기사 · 기사별로 텔레그램·카카오톡 바로 보내기</p></div></header>',head,flags=re.S)
    nav='<nav class="nv"><div class="w">'+''.join(f'<a href="#n-{i}">{c}</a>' for i,c in enumerate(CATS))+'</div></nav>'
    head=re.sub(r'<nav class="nv">.*?</nav>',nav,head,flags=re.S)
    head=head.replace('<title>주간 경제 동향 · ','<title>주간 경제 뉴스 · ',1)
    body='<main class="w news"><div class="nwrap"><div class="ncol">'
    for i,c in enumerate(CATS):
        items=sorted([n for n in N if n[1]==c],key=lambda n:-md(n[0]))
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
