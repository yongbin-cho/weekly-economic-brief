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
("12/16","가상자산","블록미디어","비트코인 4만달러에 3600억원 매수벽…글래스노드 \"저점 재시험 경계\"","BTC 4.5만달러대 공방, 4만달러 부근 대기 매수와 저점 재시험 경고가 공존.","https://www.blockmedia.co.kr/archives/1179553"),
("12/11","부동산","KB부동산","서울 매수심리 1년 9개월 만에 50선 붕괴… 서울/경기 집값 상승폭 둔화","KB 12/7 조사 기준 서울 매수우위지수 50 아래로, 강남구 낙폭 확대.","https://kbthink.com/realestate/issue/data-261211.html"),
("12/19","가상자산","디지털애셋","국내 주간 코인 거래대금 20조→12조...1주새 39%↓","12/11~18 국내 5대 거래소 거래대금 약 12.3조원, 업비트 점유율 59.2%로 1위 유지.","https://www.digitalasset.works/news/articleView.html?idxno=45057"),
("12/18","가상자산","제민일보","업비트·빗썸, 시빅(CVC)·아하토큰(AHT) 상장폐지…내년 1월 18일 거래 종료","유의종목 지정 한 달여 만에 두 거래소가 함께 상장폐지 결정, 출금은 2/17까지.","https://www.jemin.com/news/articleView.html?idxno=852890"),
("12/16","해외송금","녹색경제신문","이나인페이 공모가 87.5% 고평가…IPO 의견 ‘부정적’-리서치알음","리서치알음, 해킹 피해·비교기업 선정·높은 구주매출 비중을 들어 적정 공모가 3,700~4,400원 제시.","https://www.greened.kr/news/articleView.html?idxno=357703"),
("12/14","해외송금","파이낸셜뉴스","케이뱅크, SBI홀딩스와 스테이블코인 송금 협력...한·일 결제망 구축","케이뱅크가 엔화 스테이블코인 JPYSC와 자체 '스왑풀' 기술로 한·일 송금 검증 추진.","https://www.fnnews.com/news/202612141001315179"),
("12/17","부동산","세계일보","서울 아파트값 0.10%↓…강남 3구 급락에 3년 8개월 만에 최대 낙폭","부동산원 12/14 조사 서울 아파트 △0.10%로 3주 연속 하락, 송파 △0.76%로 낙폭 주도.","https://www.segye.com/newsView/20261217512474"),
("12/20","부동산","핀포인트뉴스","“서울 집값 결국 꺾였다”…민간 통계도 97주 만에 하락 전환","KB 12/14 조사 서울 아파트 △0.02%로 97주 만에 하락, 매수우위지수 42.3으로 4주 연속 하락.","https://www.pinpointnews.co.kr/news/articleView.html?idxno=516027"),
("12/20","증권","파이낸셜뉴스","[주간증시전망]굵직한 이벤트 넘긴 코스피…뒤늦은 '산타랠리' 펼쳐질까","PCE 등 이번 주 일정과 함께 저평가 매력에 따른 연말 반등 가능성을 점검.","https://fnnews.com/news/202612200701460348"),
("12/19","해외경제","글로벌이코노믹","[뉴욕증시] 기술주·보안주 강세에 나스닥 1.92% 급등...마이크론 6.2% 급락","12/18 뉴욕증시 3대 지수 사흘째 상승, 마이크론은 실적 전망이 기대를 겨우 넘어 급락.","https://www.g-enews.com/article/World/2026/12/202612190646562832e250e8e188_1"),
("12/21","해외경제","뉴스핌","[중국증시 주간 포인트] 美 물가지수 발표, 美 반도체 수출통제 법안, 中 12월 LPR, 앤스로픽 나스닥100 편입, 스페이스X 스타십 16차 비행, 텐센트 AI 서비스 종료 등","이번 주 미 PCE, 미 하원 반도체 법안 표결, 중국 LPR 등 주요 변수를 정리.","https://www.newspim.com/news/view/20261220000210"),
("12/18","업계","한국경제","\"배당 못한 53조 풀린다\"…'하루새 15% 급등' 개미 환호 [종목+]","당국이 해약환급금준비금 제도 개선을 검토하면서 배당 재개 기대에 보험주가 급등.","https://www.hankyung.com/article/2026121768016"),
("12/19","업계","디지털데일리","[2026결산/보험] 새 주인 찾고 해외 영토 넓히고…M&A로 다시 짜는 보험시장","신한의 롯데손보, 한국금융의 BNP카디프생명 인수 등 올해 보험업계 M&A를 정리.","https://www.ddaily.co.kr/page/view/2026121410065920072"),
("12/16","금융","뉴스포스트","[2026 금융 결산①] '9000피' 봄은 짧았다…증권·운용·생보 덮친 한파","4대 금융지주는 사상 최대 실적, 증권·운용·생보는 3분기 이익이 급감.","https://www.newspost.kr/news/articleView.html?idxno=228554"),
("12/21","가상자산","토큰포스트","[모닝 시세브리핑] 암호화폐 시장 혼조세… 비트코인 46,857달러, 이더리움 1,555달러","12/21 새벽 BTC 4.6만달러대 보합, 파생상품 거래 감소로 관망세.","https://www.tokenpost.kr/news/briefing/457842"),
("12/18","가상자산","CoinDesk","Bitcoin’s year in summary: More pain, less gain","BTC가 올해 약 50% 하락, 증시 하락은 따라가고 상승은 따라가지 못한 한 해를 정리.","https://www.coindesk.com/daybook-us/2026/12/18/bitcoin-s-year-in-summary-more-pain-less-gain"),
]

# 기사별 요약 (원문을 바탕으로 Claude가 정리) — N과 같은 순서
SUM=[
["시장은 12/17~18 회의에서 0.25%p 올린 1.5%를 예상","실현되면 올해 세 번째, 연 3회 인상은 89년 이후 처음","배경: 물가 압력 지속, 연준 긴축에 따른 엔화 약세","부담: 3분기 가계소비 감소로 경제 역성장","일부 IB는 내년 6월까지 2%까지 인상 가능성 제시"],
["코스피 5,039.69(+0.59%), 장중 4,800선까지 밀렸다가 회복","기관 2,160억원 순매수, 외국인 9,410억원·개인 1,980억원 순매도","부담 요인: 뉴욕증시 AI 수익성·고금리 우려, 마이크론 실적 경계, 연말 수급","코스닥 732.52(△1.08%), 원/달러 1,350.0원(+5.6원)"],
["코스피 5,010.04(△2.36%)로 5,000선 간신히 방어","외국인 2조8,000억원 순매도, 개인·기관은 순매수","AI 투자 회수 우려와 미국 추가 금리 인상 우려가 겹침","반도체 대형주 약세, 코스닥은 740.52(+0.86%)","이번 주 미 PPI·마이크론 실적이 변동성 변수"],
["유동성비율 100% 의무 대상이 23개사 → 전체 49개 증권사로 확대","유동자산에 할인율, 유동부채에 우발채무를 반영한 '신조정유동성비율' 도입","종투사 등 27년 85% → 29년 100%, 중소형사 27년 75% → 31년 100% 단계 상향","업계 의견 반영해 일부 산정 기준 완화, 27/1/1 시행"],
["중·대형사 지역 법인 대출한도 120억 → 수도권 140억·비수도권 150억원","자산 5조원 이상 대형사 주식 보유한도 자기자본 50% → 100%","레버리지 ETF는 배율을 곱해 보유액 산정(건전성 강화)","1/25까지 입법예고, 내년 상반기 개정 완료 목표"],
["11월 신규취급액 코픽스 3.74%(+0.12%p), 23년 12월 이후 최고","9월부터 3개월 연속 상승, 오름폭은 0.25 → 0.19 → 0.12%p로 축소","잔액기준 3.38%, 신잔액기준 3.02%로 2년 만에 3%대","변동형 주담대 금리 상승으로 이어지는 구조"],
["9월 말 리츠 자산 129.8조원, 17년 말 대비 4배 이상","리츠 수 193개 → 480개","운용 자산은 주택 43.7%, 오피스 34.1%","21~25년 법령 위반 812건 적발, 감독 강화 요구"],
["BTC 4.5만달러대, 사상 최고가 대비 63% 넘게 하락","3.8만~4.1만달러 구간에 2.5억달러 이상 매수 대기 주문","고레버리지·연준 인상·강달러로 저점 재시험 가능성 경고","5.1만달러 회복은 반등 신호, 3.8만달러 이탈은 경계 신호"],
["KB 12/7 조사 서울 매매 +0.04%(전주 0.09%에서 둔화), 전세 +0.13%","강남구 △0.36%로 3년 10개월 만에 최대 하락, 강동·마포 하락 전환","서울 매수우위지수 44.4(△2.5p), 3주 연속 하락·연중 최저"],
["집계 기간 12/11 14시~12/18 14시, 5대 거래소 합산 약 12.3조원","전주 약 20.1조원보다 38.6%(약 7.8조원) 감소","점유율: 업비트 59.2%(△2.4%p), 빗썸 27.3%(+1.8%p), 코인원 9.4%, 디지털엑스 4.1%","고팍스는 11/6부터 입출금·매매 중단으로 집계 제외"],
["업비트·빗썸이 12/18 16시 공지로 CVC·AHT 상장폐지 결정","매매는 27/1/18 15시 종료, 출금은 27/2/17 15시까지","유의종목 지정 한 달여 만의 결정","입금이 막혀 거래소 안팎 가격 차이 확대"],
["리서치알음 IPO 의견 '부정적', 적정 기업가치 965억원 제시","희망공모가 하단 기준 기업가치 1,809억원보다 87.5% 높다는 평가","근거: 11월 해킹으로 약 25억원 유출, 같은 송금업체 한패스를 비교기업에서 제외","공모 640만주 중 구주매출 비중 45.3%","적정 공모가 3,700~4,400원(희망 7,500~10,500원)"],
["케이뱅크, 일본 SBI홀딩스와 스테이블코인 해외송금 MOU(12/14)","SBI신세이은행의 신탁형 엔화 스테이블코인 JPYSC로 송금 구조 검증","유동성 풀에 각국 스테이블코인을 모아 블록체인으로 처리하는 '스왑풀' 방식","목표: SWIFT·중계은행 1~5영업일 → 수 초~수 분, 수수료 절감","국내 스테이블코인 법제화 일정에 맞춰 상용화 검토"],
["한국부동산원 12/14 조사 서울 아파트 매매 △0.10%(전주 △0.05%), 3주 연속 하락","송파 △0.76%·강남 △0.45%·서초 △0.27%, 동남권 △0.44%","노원·도봉 등 강북 중저가 지역은 상승, 강북 14개 구 +0.02%","전세는 +0.06%로 오름폭 축소","원인: 금리 인상, 연말 가계대출 총량 규제, 고점 부담과 보유세 개편"],
["KB 12/14 조사 서울 아파트 매매 △0.02%, 97주 만에 하락 전환","송파 △0.36%·강남 △0.28%·강동 △0.16%·서초 △0.14%","25개 구 중 17곳 상승, 6곳 하락, 2곳 보합","전세 +0.09%, 대출 부담에 매수를 미룬 수요가 임대로 이동","서울 매수우위지수 42.3(△2.1p), 4주 연속 하락"],
["12/18 코스피 5,150.48(△0.06%), 장중 6거래일 만에 5,200 회복 후 소폭 하락","외국인 11거래일 연속 순매도, 마이크론은 호실적에도 시간외 7% 넘게 하락","NH투자증권: 12개월 선행 PBR 0.96배로 일본·신흥국 대비 저평가","새 악재가 없으면 저가 매수 중심의 점진적 반등 예상","위험 요인: AI 투자 지속성 의구심, 미 AI 규제, 추가 긴축 우려"],
["다우 49,574.63(+1.23%), S&P500 7,301.33(+1.46%), 나스닥 24,888.18(+1.92%)","주간 상승률: 다우 +1.2%, S&P500 +3.3%, 나스닥 +5.5%","마이크론 △6.22%, 매출 전망이 시장 기대를 소폭 웃도는 데 그쳐","보안주 강세(지스케일러 +5.78%), 유조선 피격에 따른 유가 상승으로 에너지주도 상승","나스닥은 고점 대비 약 10% 아래, AI 지속성·금리 경로 불확실성은 여전"],
["12/23 미 11월 PCE, 블룸버그 예상 3.7%(10월 3.8%), 근원 3.3%","예상보다 낮으면 금리 인하 기대 회복과 달러 약세 가능성","미 하원 반도체·AI 법안 4건 표결, 통과에 3분의 2 찬성 필요","중국 LPR 1년 3.0%·5년 3.5%로 19개월째 동결 중","앤스로픽 나스닥100 편입, 패시브 매수 약 187억달러 추정"],
["12/17 현대해상 +15.14%, 한화손보 +11.33%, 삼성화재 +8.49% 등 보험주 급등","해약환급금준비금 규모는 지난해 말 53조원","금융위·금감원이 음(-)의 보험부채를 0으로 보는 방안 검토","DB증권: 기존 준비금에 적용 시 주요 손보사 준비금 약 80% 감소 가능","대형 손보사 법인세 부담은 약 4조원으로 추산"],
["신한금융, 10/13 롯데손보 지분 77.04%를 6,933억원에 인수 계약","한국투자금융, 12/11 BNP파리바카디프생명 지분 100% 인수 합의","DB손보, 5월 미국 특종보험사 인수 완료(16억5,000만달러)","삼성화재, 영국 캐노피우스 잔여 지분 인수로 지분 80.6%","3분기 누적 보험사 순이익 10조4,087억원(△7.8%)"],
["4대 금융지주 3분기 누적 순이익 16조9,533억원으로 사상 최대","61개 증권사 3분기 순이익 2조619억원, 전분기 대비 △60.3%","518개 자산운용사 3분기 순이익 1,740억원(△93.5%), 62%가 적자","보험사 1~9월 순이익 10조4,087억원(△7.8%), 생보 △19.5%","한국은행은 올해 기준금리를 2.50%에서 3.25%로 세 차례 인상"],
["12/21 04:59 기준 BTC 46,856.89달러(△0.09%), ETH 1,554.66달러(+0.76%)","전체 가상자산 시가총액 1조7,314억달러","BTC 점유율 54.44%로 소폭 하락","24시간 파생상품 거래대금 3,799.6억달러(△18.79%)","거래 감소는 단기 방향성 베팅이 줄어든 관망세로 해석"],
["BTC는 26년 약 50% 하락, 5만달러를 크게 밑돎","리서치 보고서: 나스닥 상승은 거의 따라가지 못하고 하락은 대부분 반영","나스닥 상승 주에 BTC 평균 △0.2%, 하락 주에 평균 △2%","2월 말 미·이란 전쟁 직후 2주간 약 10% 올랐으나 지속되지 못함","금리·유동성에 민감한 거시 자산처럼 거래된 것이 부진 원인"],
]
NOEMB={12, 15}  # 사이트가 미리보기를 막은 기사(supple.kr, mt.co.kr, fnnews.com)
CATS=["금융", "증권", "부동산", "업계", "가상자산", "해외송금", "해외경제"]
def md(d): m,dd=d.split('/'); return int(m)*100+int(dd)
GH='https://yongbin-cho.github.io/weekly-economic-brief/'
def kk_btn(nid,gh):
    if gh: return '<button type="button" class="sb kk">카카오톡</button>'
    return f'<a class="sb kk" href="{GH}news.html#a{nid}" target="_blank" rel="noopener">카카오톡</a>'
PCJS=r'''<script>{const mq=matchMedia('(min-width:1061px)');const V=document.querySelector('.nview'),F=V.querySelector('.vf'),X=V.querySelector('.vx');
const sel=n=>{document.querySelectorAll('.nw.sel').forEach(x=>x.classList.remove('sel'));n.classList.add('sel');const u=n.dataset.u;
V.querySelector('.vt').textContent=n.dataset.t;V.querySelector('.vs').textContent=n.dataset.s;V.querySelector('.vo').href=u;X.querySelector('.vo2').href=u;
if(n.dataset.emb==='1'){X.hidden=true;F.hidden=false;if(F.getAttribute('src')!==u)F.setAttribute('src',u)}else{F.hidden=true;F.removeAttribute('src');X.hidden=false}
const A=document.querySelector('.nsum');A.querySelector('.ss').textContent=n.dataset.s;A.querySelector('.sl').innerHTML=n.querySelector('.sm').innerHTML};
document.addEventListener('click',e=>{const t=e.target.closest('a.nt');if(!t||!mq.matches)return;e.preventDefault();sel(t.closest('.nw'))});
const first=()=>{if(mq.matches&&!document.querySelector('.nw.sel')){const h=location.hash.match(/^#a(\d+)$/);sel(h&&document.getElementById('a'+h[1])||document.querySelector('.nw'))}};
first();mq.addEventListener('change',first);}</script>
'''
def build(out,gh=False):
    head,rest=out.split('<main class="w">',1)
    scripts=rest[rest.index('<script>'):]
    head=re.sub(r'<div class="w intro">.*?</div></header>','<div class="w intro"><h1 class="tabs"><a class="tb" href="index.html">주간 경제 동향</a><span class="tsep" aria-hidden="true">|</span><span class="tb on" aria-current="page">뉴스</span></h1><p class="ml">12/11~21 주요 기사 · 기사별로 텔레그램·카카오톡 바로 보내기</p></div></header>',head,flags=re.S)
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
                   f'<a class="nt" href="{html.escape(u)}" target="_blank" rel="noopener">{html.escape(t)}</a><p class="nx">{html.escape(s)}</p>'
                   f'<div class="nb"><a class="sb tg" href="{html.escape(tg)}" target="_blank" rel="noopener">텔레그램</a>{kk_btn(nid,gh)}<button type="button" class="sb cp">링크 복사</button></div><ul class="sm" hidden>'+''.join(f'<li>{html.escape(x)}</li>' for x in SUM[nid])+'</ul></article>')
        body+='</div></section>'
    body+=('</div><section class="nview" aria-label="기사 보기"><div class="vh"><div><span class="vs"></span><b class="vt"></b></div><a class="vo" target="_blank" rel="noopener">원문 새 창 ↗</a></div>'
           '<div class="vb"><iframe class="vf" title="기사 원문" referrerpolicy="no-referrer"></iframe><div class="vx" hidden><p>이 언론사는 다른 사이트 안에서 기사를 보여주지 않도록 막아 두었습니다.</p><a class="vo2 sb" target="_blank" rel="noopener">원문 새 창으로 열기</a></div></div></section>'
           '<aside class="nsum" aria-label="AI 요약"><h3>AI 요약</h3><p class="ss"></p><ul class="sl"></ul><p class="sn2">원문을 바탕으로 Claude가 정리한 요약입니다. 정확한 내용은 원문을 확인하십시오.</p></aside></div>')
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
    h=re.sub(r'(<main class="w[^"]*">)',lambda x:x.group(1)+f'<p class="lead">{ml}</p>',h,count=1)
    h=h.replace("document.querySelector('.nv');const f=","document.querySelector('.stk');const f=")
    return h
