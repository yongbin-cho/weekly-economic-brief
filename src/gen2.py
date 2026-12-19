import time as _t
BUILD_V=_t.strftime('%m%d%H%M')
# ---- 주차 설정: 새 주로 넘어갈 때 이 두 줄을 바꿉니다 (드롭다운·제목에 반영) ----
WEEK_ID='2026-12-3'
WEEK_LABEL='26년 12월 3주차'
import html
E=html.escape
D=None
COLS=[("전월말","","p"),("전주말","","a"),("14","월",""),("15","화",""),("16","수",""),("17","목",""),("18","금","")]
from decimal import Decimal,ROUND_HALF_UP
def rnd(x,dp): return float(Decimal(str(x)).quantize(Decimal(1).scaleb(-dp),rounding=ROUND_HALF_UP))
def f(v,dp): return '—' if v is None else f"{rnd(v,dp):,.{dp}f}"
def sgn(x,dp,unit=''):
    s=f"{rnd(abs(x),dp):,.{dp}f}{unit}"
    return ('△'+s) if x<0 else ('+'+s if x>0 else s)
def last(vals): return [v for v in vals if v is not None][-1]
def wk_pct(vals): return (last(vals)/vals[1]-1)*100

def row(name,src,vals,dp,chg_txt,neg,reason,flow=False):
    tds=''
    for (d,w,k),v in zip(COLS,vals):
        if flow and v is not None:
            txt=sgn(v,0); c=' dn' if v<0 else (' up' if v>0 else '')
        else:
            txt=f(v,dp); c=''
        tds+=f'<td class="n {k or "t"}{c}">{txt}</td>'
    return (f'<tr><th scope="row">{E(name)}<small>{E(src)}</small></th>{tds}'
            f'<td class="n chg{" dn" if chg_txt.startswith("△") else (" up" if chg_txt.startswith("+") else "")}">{E(chg_txt)}</td><td class="rs">{reason}</td></tr>')

def table(rows,chg_label):
    h='<div class="tw"><table class="ts"><colgroup><col class="w0">'+'<col class="wn">'*7+'<col class="wc"><col class="wr"></colgroup><thead><tr><th class="c0">지표</th>'
    for d,w,k in COLS: h+=f'<th class="{k or "t"}">{d}<span>{w}</span></th>'
    h+=f'<th>{chg_label}</th><th class="rh">변동 사유</th></tr></thead><tbody>'+''.join(rows)+'</tbody></table></div>'
    return h

def sec(id_,num,title,unit,body):
    return f'<section class="card" id="{id_}"><header class="sh"><span class="sn">{num}</span><h2>{title}</h2><span class="su">{unit}</span></header>{body}</section>'

def summary(t): return f'<p class="sum"><b>주간 요약</b>{t}</p>'

# ---- data (종가) ----
EQ=[("KOSPI","Yahoo Finance",[5221.17,5241.55,5064.32,5131.24,5010.04,5039.69,5153.66,5150.48],1,
 "AI 투자 불확실성·미 추가 금리인상 우려로 급락 후 미 반도체 공급계약 호재로 AI 우려 완화"),
("KOSDAQ","Yahoo Finance",[736.55,711.39,707.88,734.17,740.52,732.52,743.46,746.92],1,
 "유가 하락에 따른 물가 부담 완화, 보안주(해킹 사고)·2차전지(비중국 공급망 재편) 강세"),
("S&P500","Yahoo Finance",[7344.73,7297.07,7066.17,6984.58,6893.46,6974.08,7196.60,7301.33],1,
 "마이크론-애플 공급계약·대중 반도체 수출 기대로 AI 투자 우려 완화"),
("NASDAQ","Yahoo Finance",[24479.21,24186.78,23587.96,23308.75,23106.43,23448.50,24420.18,24888.18],1,
 "러트닉 상무장관 청문회 후 기술주 반등·마이크론 실적 기대로 반도체 급등")]

def eok(x): return round(x/1e8)
FL_RAW={
 "KOSPI 외국인":[2959567167694,-1010333375887,-2659931440641,-963790761309,-2808155569817,-888799212872,-425867513916,-291257252657],
 "KOSPI 기관":[-1023683629876,565736202257,-517784782608,413693870786,297395613486,214645914944,841558180869,421967688794],
 "KOSDAQ 외국인":[-87190575598,122565878377,-231938004365,143959499057,-134011682821,-316482597172,65573296865,72570226107],
 "KOSDAQ 기관":[288140004430,-433952026815,-130914125072,88167201180,111834512997,-53506752089,92187438479,105120663374]}
FL_R={
 "KOSPI 외국인":"AI 투자 불확실성·미 추가 금리인상 우려에 따른 위험회피",
 "KOSPI 기관":"급락에 따른 저가 매수",
 "KOSDAQ 외국인":"12/16 AI·고금리 우려로 매도, 12/17~18 미 반도체 반등에 매수 전환",
 "KOSDAQ 기관":"주초 저가 매수, 12/17~18 미 반도체 반등"}
for k in FL_RAW: del FL_RAW[k][1]
PREV={ # 12/7~12/11 일별 순매수(원), 다음 금융
 "KOSPI 외국인":[-594590348014,-1057935298473,-912612805449,-550130282228,-2659931440641],
 "KOSPI 기관":[-303403459723,290990330127,-377190506041,100763507828,-517784782608],
 "KOSDAQ 외국인":[-90901250459,-94382036532,-96196331215,41831720816,-231938004365],
 "KOSDAQ 기관":[-148640309163,88252268500,79538932426,40793723865,-130914125072]}
FL=[]
for k,v in FL_RAW.items():
    e=[eok(x) for x in v]; e[1]=sum(eok(x) for x in PREV[k]); s=sum(e[2:])
    FL.append((k,"다음 금융",e,0,f"{sgn(s,0)}",s<0,FL_R[k],True))

BD=[("국고채 3Y","한국은행",[3.674,3.741,3.555,3.558,3.531,3.475,3.510,3.543],3,
 "12/15~16 증시 급락에 안전자산 선호 → 12/17~18 미 국채금리·유가 상승"),
("국고채 10Y","한국은행",[3.841,3.929,3.642,3.623,3.588,3.573,3.645,3.677],3,
 "미 장기금리 5% 근접·국제유가 반등"),
("국고채 30Y","한국은행",[3.887,4.023,3.801,3.782,3.778,3.799,3.863,3.886],3,
 "미 장기금리 상승·유가 반등으로 장기물 약세"),
("미국채 3Y","미 재무부",[4.74,4.81,4.72,4.70,4.66,4.70,4.81,4.82],2,
 "주초 위험회피로 하락, 근원 PPI 예상 상회로 일부 반등"),
("미국채 10Y","미 재무부",[4.93,5.01,4.88,4.86,4.84,4.90,4.99,4.98],2,
 "11월 근원 PPI 예상 상회(+0.4%)로 추가 긴축 우려")]
FX=[("원/달러","한국은행",[1324.8,1322.7,1327.7,1322.3,1344.4,1350.0,1344.8,1338.1],1,
 "외국인 주식 대규모 순매도·연준 추가 인상 가능성(강달러)"),
("WTI","Yahoo Finance",[82.40,83.15,77.20,77.52,76.08,78.34,81.51,81.25],1,
 "미 원유재고 깜짝 감소·중동 유조선 피격"),
("국제 금","Yahoo Finance",[3665.80,3783.30,3743.70,3689.60,3738.10,3638.80,3734.60,3677.90],1,
 "연준 금리 인상 전망·강달러")]

for L in (EQ,BD,FX):
    for r in L: del r[2][1]
CR=[("BTC","Yahoo Finance",[59535.66,D,46930.45,45696.64,44234.39,43988.54,44772.54,45973.85],0,"연준 추가 인상 우려 속 롱 포지션 연쇄 청산"),
("USDT 시가총액","CoinGecko",[1735.19,D,1718.00,1717.91,1717.10,1715.65,1715.09,D],1,"가상자산 약세 속 환매 지속(10~11월 사상 최대 감소 흐름 연장)"),
("USDC 시가총액","CoinGecko",[691.30,D,694.75,696.12,689.84,691.25,692.30,D],1,"가상자산 약세 속 환매로 소폭 감소")]
for r in CR: del r[2][1]
def pct_rows(rows,kind):
    out=[]
    for name,src,vals,dp,reason in rows:
        if kind=='pct': ch=wk_pct(vals); txt=sgn(ch,1,'%')
        elif kind=='bp': ch=(last(vals)-vals[1])*100; txt=sgn(ch,1,'bp')
        elif kind=='won': ch=last(vals)-vals[1]; txt=sgn(ch,1,'원')
        elif kind=='usd': ch=last(vals)-vals[1]; txt=sgn(ch,1,'억달러')
        out.append(row(name,src,vals,dp,txt,ch<0,E(reason)))
    return out

fx_rows=pct_rows(FX[:1],'won')+pct_rows(FX[1:],'pct')
cr_rows=pct_rows(CR[:1],'pct')+pct_rows(CR[1:],'usd')
eq_rows=pct_rows(EQ,'pct'); bd_rows=pct_rows(BD,'bp')
fl_rows=[row(n,s,v,dp,t,neg,E(r),True) for n,s,v,dp,t,neg,r,_ in FL]

def spark(vals,neg):
    xs=[v for v in vals if v is not None]; lo,hi=min(xs),max(xs); r=(hi-lo) or 1; n=len(xs)
    pts=' '.join(f'{2+56*i/(n-1):.1f},{22-20*(x-lo)/r:.1f}' for i,x in enumerate(xs))
    return f'<svg viewBox="0 0 60 24" aria-hidden="true"><polyline points="{pts}"/></svg>'
KPI=[("KOSPI","12/18",EQ[0],'pct',1,''),("S&P500","12/18",EQ[2],'pct',1,''),("국고채 10Y","12/18",BD[1],'bp',3,'%'),
     ("미국채 10Y","12/18",BD[4],'bp',2,'%'),("원/달러","12/18",FX[0],'won',1,''),("WTI","12/18",FX[1],'pct',1,'')]
kpi=''
for lab,dt,r,kind,dp,suf in KPI:
    vals=r[2]; lv=last(vals)
    ch={'pct':wk_pct(vals),'bp':(lv-vals[1])*100,'won':lv-vals[1]}[kind]
    txt=sgn(ch,1,{'pct':'%','bp':'bp','won':'원'}[kind])
    kpi+=f'<div class="k{" dn" if ch<0 else (" kup" if ch>0 else "")}"><div class="kt">{lab}<span>{dt}</span></div><div class="kv">{f(lv,dp)}{suf}</div><div class="kb"><b>{txt}</b><i>전주말 대비</i>{spark(vals,ch<0)}</div></div>'

css=open('style2.css').read()
out=f'''<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><script>try{{if(localStorage.getItem('wbTheme')==='dark')document.documentElement.dataset.theme='dark'}}catch(e){{}}</script><meta name="viewport" id="vp" content="width=device-width,initial-scale=1">
<title>주간 경제 동향 · {WEEK_LABEL}</title>
<meta name="claude:search" content="2026년 12월 3주차 주간 경제 동향 브리핑. 주식·수급·채권·환율·원자재·가상자산·거시·서울 부동산·주요 일정·금융업 동향을 일자별 종가 표와 주간변동, 지표별 변동 사유로 정리. 흰 바탕 카드와 첫 열 고정 표로 구성된 주간 마켓 모니터 형식.">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Nanum+Myeongjo:wght@400;700;800&display=swap">
<style>{css}</style></head><body>
<header class="top"><div class="w bar"><span class="brand">주간 경제 동향</span><span class="mid"><select id="wkSel" aria-label="주차 선택"><option value="{WEEK_ID}" selected>{WEEK_LABEL}</option></select></span><span class="acts"><button id="viewBtn" type="button">PC</button><button id="themeBtn" type="button">DARK</button></span></div>
<div class="w intro"><h1 class="tabs"><span class="tb on" aria-current="page">주간 경제 동향</span><span class="tsep" aria-hidden="true">|</span><a class="tb" href="news.html">뉴스</a></h1><p class="ml">종가 기준 · 변동은 전주말(12/11) 종가 대비</p></div></header>
<nav class="nv"><div class="w"><a href="#kpi">핵심 요약</a><a href="#sec-equities">주식</a><a href="#sec-flows">수급</a><a href="#sec-bonds">채권</a><a href="#sec-fx">환율·원자재</a><a href="#sec-crypto">가상자산</a><a href="#sec-macro">거시</a><a href="#sec-realestate">부동산</a><a href="#sec-schedule">일정</a><a href="#sec-finance">업권별 동향</a></div></nav>
<main class="w">
<section id="kpi" class="kg">{kpi}</section>
<p class="basis">국내 지표는 12/18(금) 종가, 미국 지표는 12/18(현지) 종가까지 반영 · 스테이블코인 12/18 시가총액은 집계 전으로 "—" 표시</p>
{sec("sec-equities","01","주식시장","단위: pt, %",table(eq_rows,"전주말<br>대비")+summary("국내외 증시는 주초 AI 투자 불확실성과 연준 추가 긴축 우려로 하락했으나, 12/16~17 미국 반도체주 급반등과 국내 기관 매수에 힘입어 모두 주간 상승으로 마감."))}
{sec("sec-flows","02","국내 증시 수급","단위: 억원(순매수)",table(fl_rows,"12/14~18<br>누적").replace("전주말<span></span>","전주말<span>12/7~11 누적</span>",1)+summary("코스피에서 외국인은 주간 5조3,780억원을 순매도했고 기관은 2조1,893억원을 순매수해 지수를 방어. 코스닥은 기관 순매수(+3,438억원)가 상승을 이끌었음."))}
{sec("sec-bonds","03","채권시장","단위: %, bp",table(bd_rows,"전주말<br>대비")+summary("국고채는 12/15~16 위험회피로 하락했다가 12/17~18 미 금리·유가 상승에 반등. 단기물(3Y △1.2bp)보다 장기물(10Y +3.5bp, 30Y +8.5bp) 상승폭이 커짐."))}
{sec("sec-fx","04","환율·원자재","단위: 원, $/bbl, $/oz",table(fx_rows,"전주말<br>대비")+summary("원/달러는 외국인 주식 매도에 12/16 1,350원까지 올랐다가 1,338.1원으로 마감(+10.4원). WTI는 +5.6% 반등, 금은 △0.2% 약세."))}
{sec("sec-crypto","05","가상자산","단위: $, 억달러",table(cr_rows,"전주말<br>대비")+summary("BTC는 긴축 우려 속 △4.6% 하락. 스테이블코인 시가총액은 USDT 1,715억달러(△2.9억달러), USDC 692억달러(△2.5억달러)로 소폭 감소."))}
<section class="card" id="sec-macro"><header class="sh"><span class="sn">06</span><h2>거시경제</h2><span class="su">출처: 한국은행, FRED</span></header>
<div class="mg">
<div class="m"><span class="ml2">한국 기준금리</span><b>3.25%</b><span class="mc up">+25bp</span><small>11월 인상</small></div>
<div class="m"><span class="ml2">미국 기준금리</span><b>4.25%</b><span class="mc up">+25bp</span><small>12/10 인상 · 목표범위 상단</small></div>
<div class="m"><span class="ml2">한국 CPI 전년비</span><b>2.7%</b><small>11월</small></div>
<div class="m"><span class="ml2">미국 CPI 전년비</span><b>3.7%</b><small>11월</small></div>
</div></section>
<section class="card" id="sec-realestate"><header class="sh"><span class="sn">07</span><h2>서울 아파트 시장</h2><span class="su">12/7 조사 기준</span></header>
<div class="tw"><table class="s re"><thead><tr><th class="c0">지표</th><th>한국부동산원</th><th>KB부동산</th><th class="rh">변동 사유</th></tr></thead><tbody>
<tr><th scope="row">매매가격 <em>전주비</em></th><td class="dn">△0.05%</td><td class="up">+0.04%</td><td class="rs">강남권 하락이 한강벨트로 확산, 매수 관망(KB는 강남3구 약세로 오름폭 축소)</td></tr>
<tr><th scope="row">전세가격 <em>전주비</em></th><td class="up">+0.10%</td><td class="up">+0.13%</td><td class="rs">입주 감소·재건축 이주로 수급 불균형, 외곽 중심 상승</td></tr>
<tr><th scope="row">매수우위지수 <em>기준 100</em></th><td>—</td><td>44.4 <span class="dn">(△2.5p)</span></td><td class="rs">집값 하락 전환에 매수 심리 위축</td></tr>
</tbody></table></div><p class="note">매수우위지수는 KB부동산만 집계 · 12/14 조사분은 이번 작업에서 확인하지 못해 12/7 조사분으로 표시</p></section>
<section class="card" id="sec-schedule"><header class="sh"><span class="sn">08</span><h2>주요 경제일정</h2><span class="su">한국시간 기준</span></header>
<div class="tw"><table class="s ev"><colgroup><col style="width:64px"><col style="width:104px"><col style="width:170px"><col><col></colgroup><thead><tr><th class="c0">국가</th><th>일시</th><th>발표</th><th>결과</th><th>영향</th></tr></thead><tbody><tr><th scope="row" rowspan="2">한국</th><td class="dt">12/16</td><td class="ev">11월 고용동향</td><td>취업자 +9.4만명(5개월 만에 최소), 청년 고용률 43.2%로 31개월 연속 하락</td><td>숙박음식·도소매·건설 부진으로 내수 고용 둔화 확인</td></tr><tr><td class="dt">12/17</td><td class="ev">12월 최근 경제동향(그린북)</td><td>수출·투자 중심 '견조한 성장세' 유지, 소비 개선세는 주춤. 11월 수출 +100.2%</td><td>반도체 수출 호조와 내수 부진의 양극화 진단</td></tr><tr><th scope="row" rowspan="3">미국</th><td class="dt">12/15 22:30</td><td class="ev">11월 생산자물가(PPI)</td><td>전월비 △0.1%(예상 부합), 근원 +0.4%(예상 +0.2%), 전년비 5.7%</td><td>근원 물가 압력에 긴축 장기화 우려 → 12/15 뉴욕증시 하락, 금값 2주 최저, 국내 외국인 매도 확대</td></tr><tr><td class="dt">12/16</td><td class="ev">11월 소매판매 · 12월 S&P PMI(예비)</td><td>소매판매 전월과 같음(보합), 기업활동 증가세는 9개월 만에 가장 둔화</td><td>경기 신호 엇갈렸으나 반도체주 반등으로 증시 상승</td></tr><tr><td class="dt">12/18 06:00</td><td class="ev">마이크론 분기 실적</td><td>사상 최대 실적 발표, 다만 시간외 주가 한때 7% 넘게 하락</td><td>12/18 코스피 5,200 터치 후 하락 전환, 반도체주 차익실현</td></tr><tr><th scope="row" rowspan="2">유럽</th><td class="dt">12/17 21:00</td><td class="ev">영란은행(BOE) 기준금리</td><td>4.00% 동결(5대4), 4명은 4.25% 인상 주장. 이르면 27/2 추가 인상 가능성 언급</td><td>파운드화 약세</td></tr><tr><td class="dt">12/17 22:15</td><td class="ev">유럽중앙은행(ECB) 기준금리</td><td>예금금리 2.50→2.75%(+25bp, 올해 세 번째 인상), 12/23 적용. 에너지발 물가 대응, 27년 물가 전망 상향</td><td>예상에 부합해 유로화는 큰 변동 없음, 글로벌 긴축 기조 재확인</td></tr><tr><th scope="row" rowspan="1">일본</th><td class="dt">12/18 12시경</td><td class="ev">일본은행(BOJ) 기준금리</td><td>1.25→1.50%(+25bp, 7대2), 95년 이후 최고. 연 3회 인상은 89년 이후 처음, 추가 인상 시사</td><td>시장이 98% 반영한 결정으로 예상에 부합, 글로벌 긴축 흐름 동참</td></tr><tr><th scope="row" rowspan="1">중국</th><td class="dt">12/15</td><td class="ev">11월 실물지표</td><td>소매판매 +0.5%(예상 0.7~0.8%), 산업생산 +4.6%(예상 5.0%), 1~11월 고정자산투자 △8.9%</td><td>내수 부진 재확인, 지도부는 27년 내수 진작을 최우선 과제로 제시하며 추가 부양 시사</td></tr></tbody></table></div></section>
<section class="card" id="sec-finance"><header class="sh"><span class="sn">09</span><h2>업권별 주요 동향</h2></header>
<div class="tw"><table class="s ev"><colgroup><col style="width:88px"><col><col></colgroup><thead><tr><th class="c0">업권</th><th>주요 뉴스</th><th>업계 영향</th></tr></thead><tbody><tr><th scope="row">보험</th><td>내년 실손보험료 8~10% 인상 검토, 예보료율 인상안에 업계 반발</td><td>신규 가입자 보험료 부담 확대, 예보료 추가 부담 우려</td></tr><tr><th scope="row">증권</th><td>유동성비율 규제 전 49개 증권사로 확대(27/1/1 시행)</td><td>채무보증 많은 중소형사 유동성 확보 부담 증가</td></tr><tr><th scope="row">자산운용</th><td>삼성운용 ETF 점유율 39.0%로 1위 격차 확대</td><td>ETF 대형사 쏠림 심화, 배당·인컴형 상품 경쟁</td></tr><tr><th scope="row">저축은행</th><td>지역대출 한도 상향·대형사 주식한도 2배, 레버리지 투자 규제 강화 입법예고</td><td>대출·투자 여력 확대, 고위험 상품 투자는 제약</td></tr><tr><th scope="row">리츠</th><td>리츠 자산 130조원 돌파, 5년간 법령 위반 812건</td><td>시장 확대 속 감독 강화 압력</td></tr><tr><th scope="row">PE</th><td>홈플러스 사태 여파로 차입한도 축소 등 규제 입법, MBK 등 일본 투자 확대</td><td>국내 규제 강화로 해외·반도체 소부장 투자 이동</td></tr><tr><th scope="row">은행</th><td>코픽스 3.74%로 2년 11개월 만에 최고, 예금금리 인상 경쟁</td><td>대출금리 상승 압력, 예대금리차 축소</td></tr><tr><th scope="row">가상자산</th><td>국내 5대 거래소 주간 거래대금 약 12.3조원(전주비 △38.6%), 업비트·빗썸 CVC·AHT 상장폐지 결정</td><td>거래 위축 지속, 업비트 점유율 59.2%(△2.4%p)·빗썸 27.3%(+1.8%p)</td></tr><tr><th scope="row">해외송금</th><td>외국환거래법 개정 시행(12/3)으로 소액해외송금·PG 등을 해외지급결제업무로 통합, 이나인페이 해킹(약 25억원) 반영해 IPO 27년 1월로 연기, 케이뱅크·SBI 스테이블코인 송금 MOU</td><td>업무 범위 확대와 경쟁 재편: 한패스 12월 일평균 송금건수 전월비 두 자릿수 증가, 은행권 스테이블코인 송금 진입 준비</td></tr></tbody></table></div></section>
</main>
<footer class="w">출처: Yahoo Finance(주가지수·원자재·BTC) · CoinGecko(스테이블코인 시가총액) · 한국은행 ECOS(국고채·원/달러 15:30 종가·기준금리·CPI) · FRED(미국채·연방기금금리·CPI) · 다음 금융(투자자별 매매) · 한국부동산원·KB부동산 · 주요 언론 보도<br>증감 표기: 증가(+)는 빨간색, 감소(△)는 파란색으로 표시</footer>
<script>{{const n=document.querySelector('.nv');const f=()=>document.documentElement.style.setProperty('--navh',n.offsetHeight+'px');f();addEventListener('resize',f);}}</script>
<script>{{const r=document.documentElement,b=document.getElementById('themeBtn');if(r.dataset.theme==='dark')b.textContent='LIGHT';b.addEventListener('click',()=>{{const d=r.dataset.theme!=='dark';r.dataset.theme=d?'dark':'light';b.textContent=d?'LIGHT':'DARK';try{{localStorage.setItem('wbTheme',r.dataset.theme)}}catch(e){{}}}});}}</script>
<script>{{const v=document.getElementById('vp'),b=document.getElementById('viewBtn'),r=document.documentElement;
const small=()=>screen.width<=1060||(matchMedia('(pointer:coarse)').matches&&Math.min(screen.width,screen.height)<=1060);
const mq=[];for(const sh of document.styleSheets){{let rs;try{{rs=sh.cssRules}}catch(e){{continue}}for(const ru of rs){{if(ru.media&&/max-width/.test(ru.media.mediaText))mq.push([ru,ru.media.mediaText])}}}}
const fit=()=>{{const pc=r.classList.contains('pcview');document.body.style.zoom=pc&&innerWidth<1280?String(innerWidth/1280):''}};
addEventListener('resize',fit);
const set=pc=>{{v.setAttribute('content',pc?'width=1280':'width=device-width,initial-scale=1');for(const [ru,t] of mq)ru.media.mediaText=pc?'not all':t;b.textContent=pc?'MOBILE':'PC';r.classList.toggle('pcview',pc);try{{sessionStorage.setItem('pcview',pc?'1':'0')}}catch(e){{}}setTimeout(fit,50)}};
if(small()){{r.classList.add('smalldev');let pc=false;try{{pc=sessionStorage.getItem('pcview')==='1'}}catch(e){{}}if(pc)set(true);
b.addEventListener('click',()=>{{set(!r.classList.contains('pcview'));scrollTo(0,0)}})}}}}</script>
</body></html>'''
import weeks_menu as _wm
out=out.replace('</body></html>',_wm.script(_wm.update(WEEK_ID,WEEK_LABEL))+'</body></html>')
from news_add import restack as _rs
open('index.html','w').write(_rs(out).replace('href="news.html"','href="news.html?v='+BUILD_V+'"'))
print(len(out))
from news_add import build, go_page
import os, re as _re
open('news.html','w').write(_rs(build(out)).replace('href="index.html"','href="index.html?v='+BUILD_V+'"'))
os.makedirs('gh',exist_ok=True)
gh_index=out
open('gh/news.html','w').write(_rs(build(out,gh=True)).replace('href="index.html"','href="index.html?v='+BUILD_V+'"'))
open('gh/go.html','w').write(go_page())
open('gh/version.txt','w').write(BUILD_V)
_vc="<script>{const V='"+BUILD_V+"';try{fetch('version.txt?t='+Date.now(),{cache:'no-store'}).then(r=>r.ok?r.text():'').then(t=>{t=(t||'').trim();if(t&&t!==V&&new URLSearchParams(location.search).get('v')!==t)location.replace(location.pathname+'?v='+t+location.hash)}).catch(()=>{})}catch(e){}}</script>"
for _f in ('gh/news.html',):
    _h=open(_f).read().replace('<head>','<head>'+_vc,1); open(_f,'w').write(_h)
if not os.path.exists('gh/config.js'):
    open('gh/config.js','w').write("// 카카오 개발자 사이트의 JavaScript 키를 따옴표 안에 넣으세요\nwindow.KAKAO_JS_KEY = '';\n")
