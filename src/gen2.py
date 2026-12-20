import time as _t
BUILD_V=_t.strftime('%m%d%H%M')
# ---- 주차 설정: 새 주로 넘어갈 때 이 두 줄을 바꿉니다 (드롭다운·제목에 반영) ----
WEEK_ID='2026-12-4'
WEEK_LABEL='26년 12월 4주차'
import html
E=html.escape
D=None
COLS=[("전월말","","p"),("전주말","","a"),("21","월",""),("22","화",""),("23","수",""),("24","목",""),("25","금","")]
from decimal import Decimal,ROUND_HALF_UP
def rnd(x,dp): return float(Decimal(str(x)).quantize(Decimal(1).scaleb(-dp),rounding=ROUND_HALF_UP))
def f(v,dp): return '—' if v is None else f"{rnd(v,dp):,.{dp}f}"
def sgn(x,dp,unit=''):
    s=f"{rnd(abs(x),dp):,.{dp}f}{unit}"
    return ('△'+s) if x<0 else ('+'+s if x>0 else s)
def last(vals): return [v for v in vals if v is not None][-1]
def nodata(vals): return vals[1] is None or all(v is None for v in vals[2:])  # 이번 주 종가가 아직 없으면 변동 "—"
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
    u=unit.replace('단위: ','').replace('단위:','').strip()
    return f'<section class="card" id="{id_}"><header class="sh"><span class="sn">{num}</span><h2>{title}<span class="hu">({u})</span></h2></header>{body}</section>'

def summary(t): return f'<p class="sum"><b>주간 요약</b>{t}</p>'

# ---- data (종가) ----
EQ=[("KOSPI","Yahoo Finance",[5221.17,0,5150.48,D,D,D,D,D],1,
 "이번 주 거래 전"),
("KOSDAQ","Yahoo Finance",[736.55,0,746.92,D,D,D,D,D],1,
 "이번 주 거래 전"),
("S&P500","Yahoo Finance",[7344.73,0,7301.33,D,D,D,D,D],1,
 "이번 주 거래 전"),
("NASDAQ","Yahoo Finance",[24479.21,0,24888.18,D,D,D,D,D],1,
 "이번 주 거래 전")]

def eok(x): return None if x is None else round(x/1e8)
FL_RAW={
 "KOSPI 외국인":[2959567167694,0,0,D,D,D,D,D],
 "KOSPI 기관":[-1023683629876,0,0,D,D,D,D,D],
 "KOSDAQ 외국인":[-87190575598,0,0,D,D,D,D,D],
 "KOSDAQ 기관":[288140004430,0,0,D,D,D,D,D]}
FL_R={
 "KOSPI 외국인":"이번 주 거래 전",
 "KOSPI 기관":"이번 주 거래 전",
 "KOSDAQ 외국인":"이번 주 거래 전",
 "KOSDAQ 기관":"이번 주 거래 전"}
for k in FL_RAW: del FL_RAW[k][1]
PREV={ # 12/14~12/18 일별 순매수(원), 다음 금융
 "KOSPI 외국인":[-963790761309,-2808155569817,-888799212872,-425867513916,-291257252657],
 "KOSPI 기관":[413693870786,297395613486,214645914944,841558180869,421967688794],
 "KOSDAQ 외국인":[143959499057,-134011682821,-316482597172,65573296865,72570226107],
 "KOSDAQ 기관":[88167201180,111834512997,-53506752089,92187438479,105120663374]}
FL=[]
for k,v in FL_RAW.items():
    e=[eok(x) for x in v]; e[1]=sum(eok(x) for x in PREV[k]); s=sum(x for x in e[2:] if x is not None)
    FL.append((k,"다음 금융",e,0,"—" if nodata(e) else f"{sgn(s,0)}",s<0,FL_R[k],True))

BD=[("국고채 3Y","한국은행",[3.674,0,3.543,D,D,D,D,D],3,
 "이번 주 거래 전"),
("국고채 10Y","한국은행",[3.841,0,3.677,D,D,D,D,D],3,
 "이번 주 거래 전"),
("국고채 30Y","한국은행",[3.887,0,3.886,D,D,D,D,D],3,
 "이번 주 거래 전"),
("미국채 3Y","미 재무부",[4.74,0,4.82,D,D,D,D,D],2,
 "이번 주 거래 전"),
("미국채 10Y","미 재무부",[4.93,0,4.98,D,D,D,D,D],2,
 "이번 주 거래 전")]
FX=[("원/달러","한국은행",[1324.8,0,1338.1,D,D,D,D,D],1,
 "이번 주 거래 전"),
("WTI","Yahoo Finance",[82.40,0,81.25,D,D,D,D,D],1,
 "이번 주 거래 전"),
("국제 금","Yahoo Finance",[3665.80,0,3677.90,D,D,D,D,D],1,
 "이번 주 거래 전")]

for L in (EQ,BD,FX):
    for r in L: del r[2][1]
CR=[("BTC","Yahoo Finance",[59535.66,D,45973.85,D,D,D,D,D],0,"이번 주 집계 전"),
("USDT 시가총액","CoinGecko",[1735.19,D,D,D,D,D,D,D],1,"이번 주 집계 전"),
("USDC 시가총액","CoinGecko",[691.30,D,D,D,D,D,D,D],1,"이번 주 집계 전")]
for r in CR: del r[2][1]
def pct_rows(rows,kind):
    out=[]
    for name,src,vals,dp,reason in rows:
        if nodata(vals): out.append(row(name,src,vals,dp,'—',False,E(reason))); continue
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
    ch=0 if nodata(vals) else {'pct':wk_pct(vals),'bp':(lv-vals[1])*100,'won':lv-vals[1]}[kind]
    txt='—' if nodata(vals) else sgn(ch,1,{'pct':'%','bp':'bp','won':'원'}[kind])
    kpi+=f'<div class="k{" kdn" if ch<0 else (" kup" if ch>0 else "")}"><div class="kt">{lab}<span>{dt}</span></div><div class="kv">{f(lv,dp)}{suf}</div><div class="kb"><b>{txt}</b><i>전주말 대비</i>{spark(vals,ch<0)}</div></div>'

css=open('style2.css').read()
import chartlib as _cl; _per=_cl.per('주간')
out=f'''<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><script>try{{if(sessionStorage.getItem('wbTheme')==='dark')document.documentElement.dataset.theme='dark'}}catch(e){{}}</script><meta name="viewport" id="vp" content="width=device-width,initial-scale=1">
<title>주간 경제 동향 · {WEEK_LABEL}</title>
<meta name="claude:search" content="26년 12월 4주차 주간 경제 동향 브리핑. 주식·수급·채권·환율·원자재·가상자산·거시·서울 부동산·주요 일정·금융업 동향을 일자별 종가 표와 주간변동, 지표별 변동 사유로 정리. 흰 바탕 카드와 첫 열 고정 표로 구성된 주간 마켓 모니터 형식.">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Nanum+Myeongjo:wght@400;700;800&display=swap">
<style>{css}</style></head><body>
<header class="top"><div class="w bar"><span class="brand">{_per}</span><span class="mid"><select id="wkSel" aria-label="주차 선택"><option value="{WEEK_ID}" selected>{WEEK_LABEL}</option></select></span><span class="acts"><button id="viewBtn" type="button">PC</button><button id="themeBtn" type="button">DARK</button></span></div>
<div class="w intro"><h1 class="tabs"><span class="tb on" aria-current="page">주간 경제 동향</span><span class="tsep" aria-hidden="true">|</span><a class="tb" href="news.html">뉴스</a></h1><p class="ml">종가 기준 · 변동은 전주말(12/18) 종가 대비</p></div></header>
<nav class="nv"><div class="w"><a href="#kpi">핵심 요약</a><a href="#sec-equities">주식</a><a href="#sec-flows">수급</a><a href="#sec-bonds">채권</a><a href="#sec-fx">환율·원자재</a><a href="#sec-crypto">가상자산</a><a href="#sec-macro">거시</a><a href="#sec-realestate">부동산</a><a href="#sec-schedule">일정</a><a href="#sec-finance">업권별 동향</a></div></nav>
<main class="w">
<section id="kpi" class="kg">{kpi}</section>
<p class="basis">이번 주(12/21~25) 종가는 아직 없어 "—" 표시 · 전주말은 국내 12/18(금), 미국 12/18(현지) 종가 · 스테이블코인 전주말(12/18) 시가총액은 확인하지 못해 "—" 표시 · 12/25 휴장</p>
{sec("sec-equities","01","주식시장","단위: pt, %",table(eq_rows,"전주말<br>대비")+summary("이번 주 거래 전으로 전주말(12/18) 종가만 표시. 전주(12/14~18)는 미국 반도체주 반등에 KOSPI +1.7%, S&P500 +3.3%로 마감."))}
{sec("sec-flows","02","국내 증시 수급","단위: 억원",table(fl_rows,"12/21~25<br>누적").replace("전주말<span></span>","전주말<span>12/14~18 누적</span>",1)+summary("이번 주 거래 전. 전주말 열은 12/14~18 누적으로, 코스피에서 외국인 5조3,780억원 순매도, 기관 2조1,893억원 순매수."))}
{sec("sec-bonds","03","채권시장","단위: %, bp",table(bd_rows,"전주말<br>대비")+summary("이번 주 거래 전으로 전주말(12/18) 금리만 표시. 국고채 10Y 3.677%, 미국채 10Y 4.98%."))}
{sec("sec-fx","04","환율·원자재","단위: 원, $/bbl, $/oz",table(fx_rows,"전주말<br>대비")+summary("이번 주 거래 전으로 전주말(12/18) 종가만 표시. 원/달러 1,338.1원, WTI 81.3달러, 국제 금 3,677.9달러."))}
{sec("sec-crypto","05","가상자산","단위: $, 억달러",table(cr_rows,"전주말<br>대비")+summary("이번 주 집계 전으로 BTC는 전주말(12/18) 종가 45,974달러만 표시. 스테이블코인 시가총액은 12/18 값 확인 전."))}
<section class="card" id="sec-macro"><header class="sh"><span class="sn">06</span><h2>거시경제<span class="hu">(%, bp)</span></h2></header>
<div class="mg">
<div class="m"><span class="ml2">한국 기준금리</span><b>3.25%</b><span class="mc up">+25bp</span><small>11/26 인상</small></div>
<div class="m"><span class="ml2">미국 기준금리</span><b>4.25%</b><span class="mc up">+25bp</span><small>12/10 인상 · 목표범위 상단</small></div>
<div class="m"><span class="ml2">한국 CPI 전년동월비</span><b>2.7%</b><small>11월</small></div>
<div class="m"><span class="ml2">미국 CPI 전년동월비</span><b>3.7%</b><small>11월</small></div>
</div></section>
<section class="card" id="sec-realestate"><header class="sh"><span class="sn">07</span><h2>서울 아파트 시장<span class="hu">(%, p)</span></h2><span class="su">12/14 조사 기준</span></header>
<div class="tw"><table class="s re"><thead><tr><th class="c0">지표</th><th>한국부동산원</th><th>KB부동산</th><th class="rh">변동 사유</th></tr></thead><tbody>
<tr><th scope="row">매매가격 <em>전주비</em></th><td class="dn">△0.10%</td><td class="dn">△0.02%</td><td class="rs">금리 인상·연말 대출 총량 규제로 매수심리 위축, 강남3구 급락(부동산원 송파 △0.76%)</td></tr>
<tr><th scope="row">전세가격 <em>전주비</em></th><td class="up">+0.06%</td><td class="up">+0.09%</td><td class="rs">대출 부담에 매수를 미룬 수요가 전세로 이동</td></tr>
<tr><th scope="row">매수우위지수 <em>기준 100</em></th><td>—</td><td>42.3 <span class="dn">(△2.1p)</span></td><td class="rs">금리·세금 부담에 매수심리 위축, 4주 연속 하락</td></tr>
</tbody></table></div><p class="note">매수우위지수는 KB부동산만 집계 · KB 서울 매매는 97주 만에 하락 전환</p></section>
<section class="card" id="sec-schedule"><header class="sh"><span class="sn">08</span><h2>주요 일정·이벤트<span class="hu">(한국시간 기준)</span></h2></header>
<div class="tw"><table class="s ev"><colgroup><col style="width:64px"><col style="width:104px"><col style="width:170px"><col><col></colgroup><thead><tr><th class="c0">국가</th><th>일시</th><th>발표</th><th>결과</th><th>영향</th></tr></thead><tbody><tr><th scope="row" rowspan="4">한국</th><td class="dt">12/21</td><td class="ev">12월 1~20일 수출</td><td>발표 예정</td><td>—</td></tr><tr><td class="dt">12/22 06:00</td><td class="ev">11월 생산자물가(잠정)</td><td>발표 예정</td><td>—</td></tr><tr><td class="dt">12/23 11:00</td><td class="ev">한국은행 금융안정보고서</td><td>발표 예정</td><td>—</td></tr><tr><td class="dt">12/24 06:00</td><td class="ev">12월 소비자동향조사</td><td>발표 예정</td><td>—</td></tr><tr><th scope="row" rowspan="4">미국</th><td class="dt">12/22 06:00경</td><td class="ev">하원 반도체·AI 법안 4건 표결</td><td>통과에 3분의 2 찬성 필요</td><td>—</td></tr><tr><td class="dt">12/23(현지)</td><td class="ev">11월 PCE 물가 · 3분기 GDP 확정치</td><td>발표 예정, PCE 예상 3.7%(근원 3.3%)</td><td>—</td></tr><tr><td class="dt">12/23(현지)</td><td class="ev">12월 컨퍼런스보드 소비자신뢰</td><td>발표 예정</td><td>—</td></tr><tr><td class="dt">12/24(현지)</td><td class="ev">11월 신규주택판매</td><td>발표 예정, 증시 오후 1시 조기 폐장</td><td>—</td></tr><tr><th scope="row" rowspan="1">유럽</th><td class="dt">12/22</td><td class="ev">12월 유로존 소비자기대지수</td><td>발표 예정</td><td>—</td></tr><tr><th scope="row" rowspan="1">일본</th><td class="dt">12/25</td><td class="ev">12월 도쿄 소비자물가</td><td>발표 예정</td><td>—</td></tr><tr><th scope="row" rowspan="1">중국</th><td class="dt">12/21 10:00</td><td class="ev">12월 대출우대금리(LPR)</td><td>발표 예정, 직전 1년 3.0%·5년 3.5%</td><td>—</td></tr></tbody></table></div></section>
<section class="card" id="sec-finance"><header class="sh"><span class="sn">09</span><h2>업권별 주요 동향</h2></header>
<div class="tw"><table class="s ev"><colgroup><col style="width:88px"><col><col></colgroup><thead><tr><th class="c0">업권</th><th>주요 뉴스</th><th>업계 영향</th></tr></thead><tbody><tr><th scope="row">보험</th><td>당국, 해약환급금준비금 제도 개선 검토(준비금 53조원)</td><td>배당 재원 확대 기대에 12/17 현대해상 +15.1% 등 보험주 급등</td></tr><tr><th scope="row">증권</th><td>유동성비율 규제 전 49개 증권사로 확대(27년 1월 시행)</td><td>채무보증 많은 중소형사 유동성 확보 부담 증가</td></tr><tr><th scope="row">자산운용</th><td>삼성운용 ETF 점유율 39.0%로 1위 격차 확대</td><td>ETF 대형사 쏠림 심화, 배당·인컴형 상품 경쟁</td></tr><tr><th scope="row">저축은행</th><td>지역대출 한도 상향·대형사 주식한도 2배, 레버리지 투자 규제</td><td>대출·투자 여력 확대, 고위험 상품 투자는 제약</td></tr><tr><th scope="row">리츠</th><td>리츠 자산 130조원 돌파, 5년간 법령 위반 812건</td><td>시장 확대 속 감독 강화 압력</td></tr><tr><th scope="row">PE</th><td>홈플러스 사태로 차입한도 축소 입법, MBK 등 일본 투자 확대</td><td>국내 규제 강화로 해외·반도체 소부장 투자 이동</td></tr><tr><th scope="row">은행</th><td>코픽스 3.74%로 2년 11개월 만에 최고, 예금금리 인상 경쟁</td><td>대출금리 상승 압력, 예대금리차 축소</td></tr><tr><th scope="row">가상자산</th><td>5대 거래소 주간 거래대금 12.3조원(△38.6%), 2종 상장폐지</td><td>거래 위축 지속, 업비트 점유율 59.2%(△2.4%p)</td></tr><tr><th scope="row">해외송금</th><td>외국환거래법 개정 시행, 이나인페이 해킹에 IPO 27년 1월 연기</td><td>한패스 송금 증가, 은행권 스테이블코인 송금 준비로 경쟁 재편</td></tr></tbody></table></div></section>
</main>
<footer class="w">출처: Yahoo Finance(주가지수·원자재·BTC) · CoinGecko(스테이블코인 시가총액) · 한국은행 ECOS(국고채·원/달러 15:30 종가·기준금리·CPI) · FRED(미국채·연방기금금리·CPI) · 다음 금융(투자자별 매매) · 한국부동산원·KB부동산 · 주요 언론 보도<br>증감 표기: 증가(+)는 빨간색, 감소(△)는 파란색으로 표시</footer>
<script>{{const n=document.querySelector('.nv');const f=()=>document.documentElement.style.setProperty('--navh',n.offsetHeight+'px');f();addEventListener('resize',f);}}</script>
<script>{{const r=document.documentElement,b=document.getElementById('themeBtn');if(r.dataset.theme==='dark')b.textContent='LIGHT';b.addEventListener('click',()=>{{const d=r.dataset.theme!=='dark';r.dataset.theme=d?'dark':'light';b.textContent=d?'LIGHT':'DARK';try{{sessionStorage.setItem('wbTheme',r.dataset.theme)}}catch(e){{}}}});}}</script>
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
