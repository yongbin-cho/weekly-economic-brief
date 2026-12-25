# appended to gen2.py output: builds news.html from index.html shell
import re, html, urllib.parse as up
# 그 주(지난주 토요일~이번 주 금요일) 기사만 넣음. 매 업데이트 때 그 주 기사로 갱신하고, 더 중요한 기사가 나오면 교체 (사용자 지정, 26/12/22)
N=[
('12/23', '금융', '한국보험신문', '27년 실손보험료 9.2% 오른다… 올해보다 1.4%p 높아', '생·손보협회 집계 27년 실손보험료 평균 9.2% 인상, 올해 7.8%보다 인상폭 확대.', 'https://www.insnews.co.kr/news/articleView.html?idxno=94621'),
('12/20', '금융', '글로벌이코노믹', '4대 시중은행·지방은행까지 정보 유출…금융위, 22일 5대 금융지주·은행 소집', '은행권 정보 유출이 이어지자 금융위가 22일 5대 지주·은행과 비공개 점검 회의.', 'https://g-enews.com/article/Economy/2026/12/202612201224044382e30fcb1ba8_1'),
('12/22', '금융', '헤럴드경제', '내년 성장률 3.9%…3대 민생에 50조 [27년 경제정책방향]', '정부가 27년 성장률을 3.9%로 전망하고 일자리·서민금융·주거 3대 민생에 50조원 투입.', 'https://biz.heraldcorp.com/article/10977131'),
('12/21', '증권', '한국경제', '현대차 15% 급등·삼성전기 100만원 탈환…기관 1.3조 매수에 코스피 5290선', '현대차그룹주가 로봇 사업 기대에 급등, 기관 대규모 순매수로 코스피 2.72% 상승.', 'https://www.hankyung.com/article/202612213387i'),
('12/22', '증권', '이투데이', '미래기금 여유자금 129.2조 시동…23일 연기금투자풀 계좌 연다', '미래대응기금 여유자금 129.2조원이 12/23부터 위탁운용에 들어가며 주식 목표 비중은 15.2%.', 'https://www.etoday.co.kr/news/view/2664115'),
('12/22', '증권', '뉴스웨이', '모험자본 의무비율 두 배로···금감원, 증권사 투자 인정 범위 확대', '종투사 모험자본 공급 의무비율이 27년 20%로 오르고 벤처 PEF 출자 등 인정 범위도 확대.', 'https://newsway.co.kr/news/view?ud=2026122209552172986'),
('12/21', '업계', '뉴데일리', '저축은행·카드·캐피탈사 95곳, 내년부터 복지 위기가구 발굴 나선다', '저축은행 71곳 등 95개사가 27년 1월부터 대출 거절·연체 고객에게 복지위기 알림 앱 안내.', 'https://biz.newdaily.co.kr/site/data/html/2026/12/21/2026122150199.html'),
('12/21', '업계', '아시아경제', '"맥도날드 22년 납품"…스틱인베, 육가공업체에 700억 투자', '스틱인베스트먼트가 국내 베이컨 1위 에쓰푸드의 영구채 700억원을 크레딧펀드로 인수.', 'https://view.asiae.co.kr/article/2026122116221080824'),
('12/20', '업계', '이투데이', 'ETF, 순자산 400조 간신히 턱걸이…반도체에 웃고 울었다', '상반기 500조원까지 불었던 ETF 순자산이 반도체 조정에 400조원대로 후퇴.', 'https://www.etoday.co.kr/news/view/2663001'),
('12/21', '가상자산', '연합인포맥스', "[가상자산 10대 뉴스] 제도화 더디고 악재 겹치고…길어진 '크립토 윈터'", '빗썸 오지급·거래소 해킹·정보 유출이 겹친 한 해, 두나무·빗썸 3분기 영업적자.', 'https://kbthink.com/news-list/view.html?newsId=20261221075001349'),
('12/23', '가상자산', '블록미디어', '비트코인 ‘양자 공포’ 잦아드나… 앤트로픽 연구 공개에 8% 급등, 4만9000달러 눈앞', '앤트로픽의 양자내성 암호 연구 공개에 양자 해독 우려가 완화되며 비트코인이 하루 8% 급등.', 'https://www.blockmedia.co.kr/archives/1182557'),
('12/20', '해외송금', '이데일리', 'BIS "스테이블코인, 송금·틈새결제 그쳐…토큰화자산 결제는 주로 은행예금"', 'BIS 조사에서 스테이블코인 실결제는 주로 특정 집단의 해외송금에 머문 것으로 나타남.', 'https://edaily.co.kr/News/Read?mediaCodeNo=257&newsId=01233286645680488'),
('12/23', '해외경제', '아주경제', '[뉴욕증시 마감] 美 대중 반도체 규제에 일제히 하락…나스닥 1.08%↓', '대중 반도체 수출통제법 의회 통과와 S&P글로벌의 엔비디아 신용등급 강등에 반도체주 급락.', 'https://www.ajunews.com/view/20261223071959030'),
('12/24', '해외경제', '서울파이낸스', '[뉴욕증시] 미·중 무역 휴전 연장, 고물가에도 환호···엔비디아 4%↑·앤트로픽 11%↑', '미·중 무역휴전 6개월 연장에 3대 지수 상승, 근원 PCE는 3.4%로 3년 만에 최고.', 'https://www.seoulfn.com/news/articleView.html?idxno=646737'),
('12/25', '해외경제', 'SBS', '트럼프 "칩 수출통제 법안에 서명…거부권 행사 않을 것"', '거부권을 시사했던 트럼프가 대중 반도체 수출통제 강화법에 곧 서명하겠다고 밝힘.', 'https://news.sbs.co.kr/news/endPage.do?news_id=N1008909339'),
('12/24', '부동산', '헤럴드경제', '서울 아파트값 하락에…집값전망, 9개월만 최대폭 감소', '12월 주택가격전망지수 106으로 12p 하락, 서울 아파트값 3주 연속 하락 영향.', 'https://biz.heraldcorp.com/article/10978780'),
('12/24', '부동산', '파이낸셜뉴스', '서울 아파트값 4주째 하락…동남권 올해 상승분 다 반납', '부동산원 12/21 기준 서울 아파트값 △0.11%로 4주 연속 하락, 송파·강남·서초 낙폭 커.', 'https://www.fnnews.com/news/202612241044553439'),
('12/25', '가상자산', '블록미디어', '코인베이스 “회사 자금 일부 탈취, 고객 자산 안전” 8000만달러 이상 거래, 시스템 해킹은 부인', '코인베이스가 플랫폼 버그로 회사 자금 일부가 빠져나갔다며 고객 자산은 안전하다고 밝힘.', 'https://www.blockmedia.co.kr/archives/1183762'),
('12/23', '해외송금', '더파워', '센트비, 해외송금 누적 거래액 14조 원...명절·정기 송금 수요 대응 서비스 강화', '센트비가 연말 송금 수요에 맞춰 국가별 수취 방식을 넓히며 누적 거래액 14조원을 알림.', 'https://www.thepowernews.co.kr/view.php?ud=2026122314003270739aeda69934_7'),
]
SUM=[
['생명·손해보험협회 집계, 27년 1~4세대 실손보험료 평균 인상률 약 9.2%', '26년 평균 인상률 7.8%보다 1.4%p 높아 인상폭 확대', '세대별: 1세대 평균 8%대, 2·3·4세대 평균 9%대', '26년엔 1세대 3%대·2세대 5%대·3세대 16%대·4세대 20%대로 세대 간 격차가 컸음', '도수치료 관리급여 지정 등 비급여 관리대책 효과 반영, 실제 인상률은 갱신주기·연령 등에 따라 다름'],
['금융위, 22일 정부서울청사에서 KB·신한·하나·우리·NH농협 지주·은행과 비공개 회의', '4대 시중은행에 이어 지방은행까지 정보 유출 피해', '17일 우리은행 사고로 직원·제휴 신청인 정보 1만4,175건 유출', 'NH농협은행은 10월 해킹 시도가 있었으나 유출은 미확인'],
['정부, 12/22 국무회의에서 27년 경제정책방향 발표, 실질 성장률 3.9% 전망(21년 4.7% 이후 최고)', '26년 성장률은 3.8%로 추정, 정부 전망은 한은(4.1%)보다 0.2%p 낮음', '일자리·서민금융·주거 3대 민생에 50조원 투입, 올해보다 16조원 늘어', '저신용·저소득층 최대 100만원 저리 대출, 소상공인 21만명 채무조정', '사이드카·서킷브레이커 등 시장안정 장치 점검, 필요 시 국고채 긴급 바이백'],
['코스피 5,290.34(+2.72%), 장중 5,305.79까지 상승', '기관 1조2,982억원 순매수, 외국인 4,239억원·개인 9,057억원 순매도', '현대차그룹주가 로봇 사업 기대에 일제히 급등', '코스닥 759.19(+1.64%)'],
['미래대응기금 201.5조원, 여유자금 129.2조원(기존 104.4조원에서 24.8조원 증가)', '증가분은 주로 초과세수 39.4조원, 12/23 위탁 계좌 개설 후 단계적 투입', '중장기 자산 목표 비중: 채권 61.9%, 주식 15.2%, 단기 유동성 22.9%, 목표 수익률 연 4.2%', '전체에 적용하면 주식 약 19.6조원, 채권 약 80조원 규모', '매수 시점·금액은 비공개, 증시 효과는 연초 수급 개선 기대와 채권 유입 기대 하회 전망이 엇갈림'],
['종투사 모험자본 의무 공급비율: 26년 10% → 27년 20% → 28년 25%', '벤처 중심 PEF·증권사 공동 벤처 세컨더리 펀드 투자도 공급 실적으로 인정, 27/1/1 시행', '중견기업·A등급 회사채 투자 인정은 의무액의 30% 한도', '대상 7개사 공급액 1분기 말 9조6,467억원 → 2분기 말 11조6,184억원(+20.4%)', '전년 중소형주 리서치 비중 40% 이상이면 공급액 5% 가산'],
["복지부·금감원, 27년 1월부터 제2금융권 고객에 '복지위기 알림 앱' 안내", '참여: 저축은행 71곳, 카드·캐피탈사 24곳 등 95개사', '대상: 채무조정·대출 거절 고객, 우선 소득·신용 하위 10% 연체자', '신고 시 행정복지센터가 상담 후 생계비·의료비·주거 지원 연계'],
['스틱인베스트먼트, 에쓰푸드 발행 영구사채 700억원 인수(12/21)', '에쓰푸드: 국내 베이컨 시장 점유율 1위, 맥도날드 등에 22년 납품', '투자 근거: 제조 기술력·고객 기반·미국 시장 성장성', '해외 사업 확대·추가 M&A 지원, 향후 상장 추진'],
['국내 ETF 순자산 1/5 300조, 4/15 400조, 5/27 500조원 돌파', '이후 반도체 조정으로 400조원선 간신히 유지', '대표지수·반도체 테마·채권혼합형 모두 반도체 대형주 비중이 커 쏠림 위험', '삼성전자·SK하이닉스 단일종목 레버리지 ETF 4종 합산 15조원대 → 2조원대'],
['연초 빗썸 비트코인 62만개 오지급, 하반기 국내외 거래소 해킹 잇따름', '빗썸(최소 7,159명)·코인원 고객 개인정보 유출', '두나무 3분기 영업손실 35억원, 업비트 출범 후 첫 분기 적자', '빗썸 3분기 영업손실 81억원', '가상자산 과세 29년으로 2년 추가 유예(네 번째 유예)'],
['23일 07:18 기준 비트코인 4만8,858달러, 24시간 +8.19%(트레이딩뷰)', '앤트로픽, 22일(현지) 깃허브에 암호 연구 222건 공개, 양자 공격 대비 지갑 보호 방안 포함', '시장을 누르던 양자 위험 우려 완화 평가, 4만7천달러 돌파 과정에서 30분간 숏 9,600만달러 청산', '1개월 △19%, 연초 대비 △44.42%로 하락 추세는 여전'],
['BIS 보고서: 디지털자산 생태계 밖 스테이블코인 결제 사용은 제한적', '중앙은행 다수가 자국 내 사용이 미미하다고 응답(국내 도매 72%, 국경 간 도매 61%)', '가상자산 거래·DeFi를 빼면 주로 특정 이용자 집단의 해외송금에 활용', '토큰화 자산 결제는 여전히 은행 예금·중앙은행 화폐 중심'],
['22일(현지) 다우 △0.04%, S&P500 7,318.07(△0.42%), 나스닥 24,745.98(△1.08%)', '필라델피아 반도체지수 △4.57%, 엔비디아 △4.60%·AMD △5.80%', 'S&P글로벌, 엔비디아 장기 신용등급 AA→AA- 강등(전망 부정적), 내부통제 중대 결함·수출통제 위반 조사 거론', '하원, 대중 반도체 수출통제 법안 331대 0 가결, 대통령 서명만 남음', 'WTI 84.34달러(+3.3%)로 약 3주 만에 최고, 미국채 10년물 5.01%'],
['23일(현지) 다우 50,106.46(+0.65%), S&P500 7,378.44(+0.82%), 나스닥 25,028.96(+1.14%)', '베선트 재무장관·그리어 USTR, 27/1/10 만료 예정이던 무역휴전을 7/10까지 6개월 연장 발표', '11월 PCE 전년동월비 3.8%(예상 3.7%), 근원 3.4%로 23년 11월 이후 최고', '필라델피아 반도체지수 +1.75%, 엔비디아 +4.36%로 전날 급락 만회', 'WTI 81.29달러(△3.62%), 트럼프 이란 추가 군사행동 당장 계획 없다 발언'],
['트럼프, 24일(현지) NBC 전화 인터뷰에서 대중 반도체 수출통제 강화법에 곧 서명하겠다고 밝힘', '법안이 많은 문제를 낳을 수 있다면서도 거부권은 행사하지 않겠다고 언급', '법안은 상원 20일·하원 21일 반대표 없이 통과', '23일(현지)엔 WSJ에 반도체 시장 추락·대규모 무역전쟁 가능성을 경고하며 거부권을 시사했었음', '의회 재의결 가능성과 미·중 무역휴전 7/10까지 연장도 서명 결정에 영향을 준 것으로 해석'],
['한은 12월 소비자동향: 주택가격전망지수 106, 전월 대비 12p 하락(9개월 만에 최대 낙폭)', '소비자심리지수 102.0(△1.1p), 3개월 연속 하락', '서울 아파트값 12/14 기준 △0.1%, 3주 연속 하락', '1년 기대인플레이션 2.7%(+0.1%p), 금리수준전망 128(+4p)'],
['한국부동산원 12/21 기준 서울 아파트 매매가격 △0.11%, 4주 연속 하락(직전 주 △0.10%)', '송파 △0.73%·강남 △0.46%·서초 △0.31%, 하락 자치구 10곳→12곳으로 늘어', '동남권 올해 누적 변동률 △0.43%로 연간 상승분 모두 반납', '서울 전세는 +0.03%로 오름폭이 전주(+0.06%)의 절반', '부동산원: 관망세 속 일부 선호 단지는 상승, 구축·주요 단지에서 하락 거래'],
['온체인 분석가 MLM: 한 지갑이 수시간 동안 코인베이스에서 약 8,000만달러 규모 자산 인출', '인출 자산은 주로 USDC와 소량의 cbBTC, 이후 ETH 약 3.8만개·DAI 1,870만개로 교환', '코인베이스: 시스템·계정 접근은 없었고 플랫폼 버그로 회사 현금 일부가 빠져나감, 버그는 수정', '고객 자금·운영 영향 없음, 책임자 추적·자금 회수 추진', '정확한 피해액·기술적 원인은 미공개, 인출액 전체가 버그와 관련됐는지는 미확인'],
['센트비, 50여 개국 모바일 해외송금, 누적 거래액 14조원', '누적 수수료 절감액 약 6,500억원, 은행 대비 수수료 최대 90% 낮다고 설명', '15개 언어 고객 상담, 국가별 모바일 지갑 등 수취 방식 지원', '필리핀 25년 12월 현금 송금 유입 약 35.2억달러(+4.2%) 월간 최대', 'IFAD: 25년 중·저소득국 송금 유입 7,286억달러'],
]
IMP=[
'가입자 보험료 부담 확대, 비급여 관리 효과 확인 시 손해율 개선 가능성',
'은행권 보안 투자·내부통제 강화 요구 확대, 제2금융권 점검으로 이어질 가능성',
'서민금융·채무조정 확대로 저축은행 등 서민금융 역할과 부담이 함께 커질 가능성',
'외국인 12거래일 순매도 속 기관 주도 반등, 연말 수급 영향 확대 가능성',
'연초 국내 주식·채권 수급 보강 가능성, 실제 집행 속도는 추가 확인 필요',
'증권사 벤처·중소기업 투자 확대 압력, 위험자산 관리 부담 증가 가능성',
'저축은행의 취약차주 복지 연계 확대, 관련 안내·관리 업무 부담 증가 가능성',
'PEF 크레딧펀드의 영구채 투자 확대, 중견기업 자본 확충 수단 다양화',
'반도체 쏠림 ETF 변동성 확대, 운용사 상품 구성·투자자 위험 관리 과제',
'거래소 실적 악화와 보안 사고로 업계 구조조정·제도화 속도가 관건',
'양자 해독 우려 완화 시 BTC 반등 여지, 거래소 거래대금 회복 여부는 추가 확인 필요',
'스테이블코인 송금은 아직 틈새 수준, 송금시장 영향은 추가 확인 필요',
'AI 반도체 대표주 신용 위험 부각, 국내 반도체주 변동성 확대 가능성',
'무역분쟁 우려 완화는 수출주에 우호적, 근원 물가 부담에 연준 인상 경계는 지속',
'입법 확정 시 국내 반도체·장비 업체 대중 수출 영향 점검 필요',
'집값 기대 약화로 매수 관망 확대, 부동산 PF·담보대출 수요 둔화 가능성',
'강남권 하락 확산 시 담보가치 하락 등 부동산 금융 부담 확대 가능성',
'대형 거래소 보안 사고 재발, 국내 거래소 보안 점검 요구 커질 가능성',
'연말 이주민 송금 성수기 수요 대응, 회사 측 자료로 실적 영향은 추가 확인 필요',
]
NEWS_PERIOD="12/19~25"
NOEMB={16}  # 사이트가 미리보기를 막은 기사 번호(예: supple.kr, mt.co.kr, fnnews.com)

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
