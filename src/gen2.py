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
EQ=[("KOSPI","Yahoo Finance",[5221.17,5064.32,5150.48,5290.34,5173.41,5223.44,5246.43,D],1,
 "12/22 미 대중 반도체 수출통제법 가결에 급락 후 미래대응기금 유입 기대·미·중 무역휴전 연장 속 기관 매수에 반등"),
("KOSDAQ","Yahoo Finance",[736.55,707.88,746.92,759.19,744.27,740.53,737.23,D],1,
 "12/22 미 반도체 수출통제 우려에 장비주 약세, 이후 반도체 소부장주 약세로 3거래일 연속 하락"),
("S&P500","Yahoo Finance",[7344.73,7066.17,7301.33,7349.16,7318.07,7378.44,7430.93,D],1,
 "12/22 엔비디아 신용등급 강등에 하락 후 미·중 무역휴전 6개월 연장에 12/23~24 이틀 연속 상승"),
("NASDAQ","Yahoo Finance",[24479.21,23587.96,24888.18,25017.28,24745.98,25028.96,25187.15,D],1,
 "12/22 수출통제법·엔비디아 강등에 급락 후 무역휴전 연장에 반도체·기술주 반등")]

def eok(x): return None if x is None else round(x/1e8)
FL_RAW={  # [전월말 열, (삭제), 전주말 자리(PREV 합계로 대체), 12/21~25] — 12/21은 마감 시황 기사
 "KOSPI 외국인":[2959567167694,0,0,-469300000000,-1143500000000,6900000000,-406700000000,D],
 "KOSPI 기관":[-1023683629876,0,0,1301500000000,4600000000,958300000000,1544200000000,D],
 "KOSDAQ 외국인":[-87190575598,0,0,-102600000000,-151000000000,-87300000000,34300000000,D],
 "KOSDAQ 기관":[288140004430,0,0,128500000000,-149900000000,-53600000000,-50700000000,D]}
FL_R={
 "KOSPI 외국인":"반도체 수출통제법·미 추가 긴축 경계에 순매도, 12/23 14거래일 만에 순매수 후 12/24 다시 매도",
 "KOSPI 기관":"12/23 미래대응기금 운용 개시 후 이틀 연속 대규모 순매수(12/24 1조5,442억원)",
 "KOSDAQ 외국인":"12/21~23 순매도 후 12/24 소폭 순매수(원인 기사 미확인)",
 "KOSDAQ 기관":"12/21 순매수 후 12/22~24 순매도(원인 기사 미확인)"}
for k in FL_RAW: del FL_RAW[k][1]
PREV={ # 12/14~12/18 일별 순매수(원, 12/18 확정치)
 "KOSPI 외국인":[-963790761309,-2808155569817,-888799212872,-425867513916,-267500000000],
 "KOSPI 기관":[413693870786,297395613486,214645914944,841558180869,444000000000],
 "KOSDAQ 외국인":[143959499057,-134011682821,-316482597172,65573296865,79400000000],
 "KOSDAQ 기관":[88167201180,111834512997,-53506752089,92187438479,103800000000]}
FL=[]
for k,v in FL_RAW.items():
    e=[eok(x) for x in v]; e[1]=sum(eok(x) for x in PREV[k]); s=sum(x for x in e[2:] if x is not None)
    FL.append((k,"다음 금융",e,0,"—" if nodata(e) else f"{sgn(s,0)}",s<0,FL_R[k],True))

BD=[("국고채 3Y","한국은행",[3.674,3.555,3.543,3.528,3.475,3.463,3.456,D],3,
 "12/22 반도체 수출통제법발 증시 급락에 안전자산 선호, 미래대응기금 채권 수급 기대 더해져 하락"),
("국고채 10Y","한국은행",[3.841,3.642,3.677,3.671,3.651,3.660,3.642,D],3,
 "12/22 증시 급락에 안전자산 선호, 12/24 미래대응기금 수급 기대에 하락"),
("국고채 30Y","한국은행",[3.887,3.801,3.886,3.873,3.825,3.862,3.853,D],3,
 "12/22 반도체 수출통제법발 증시 급락에 안전자산 선호로 하락"),
("미국채 3Y","미 재무부",[4.74,4.72,4.82,4.86,4.85,4.86,4.85,D],2,
 "근원 PCE 3년래 최고 속 연준 1월 추가 인상 베팅"),
("미국채 10Y","미 재무부",[4.93,4.88,4.98,5.02,5.02,5.03,5.04,D],2,
 "근원 PCE 3년래 최고에 긴축 우려, 2주 만에 5% 재돌파"),
("미국채 30Y","미 재무부",[5.31,5.26,5.37,5.41,5.41,5.42,5.43,D],2,
 "근원 PCE 3년래 최고에 긴축 우려, 장기물 약세")]
FX=[("원/달러","한국은행",[1324.8,1327.7,1338.1,1332.4,1339.3,1338.9,1335.4,D],1,
 "12/21 반도체 기업 달러 매도 후 12/22 증시 급락에 상승, 이후 1,330원대 등락"),
("WTI","Yahoo Finance",[82.40,77.20,81.25,81.67,84.34,81.29,80.93,D],1,
 "12/22 중동 충돌 격화에 3주 만에 최고 후 트럼프 '이란 추가 공격 당장 계획 없음'에 반락"),
("국제 금","Yahoo Finance",[3665.80,3743.70,3677.90,3635.90,3607.30,3618.60,3646.70,D],1,
 "연준 추가 인상 베팅에 12/22까지 3거래일 하락 후 12/24 달러 약세·미·중 무역휴전 연장에 반등")]

for L in (EQ,BD,FX):
    for r in L: del r[2][1]
CR=[("BTC","Yahoo Finance",[59535.66,D,45702.83,44984.32,47983.52,46998.79,49187.50,49856.13],0,"12/22 앤트로픽 양자내성 암호 연구 공개로 양자 해독 우려 완화, 12/24 미·중 무역휴전 연장·유가 하락에 반등"),
("USDT 시가총액","CoinGecko",[1735.19,D,1700.54,1700.50,1697.68,1697.81,1698.56,1698.42],1,"보합(별도 원인 보도 없음)"),
("USDC 시가총액","CoinGecko",[691.30,D,691.91,690.93,688.73,685.46,692.45,692.94],1,"보합(별도 원인 보도 없음)")]
for r in CR: del r[2][1]
# ---- 주차 선택 상자의 "(진행 중)" 표시 (사용자 지정 26/12/27): 그 주 금요일 칸이 모두 채워질 때까지 자동으로 붙고, 다 채워지면 자동으로 빠짐 ----
# 금요일이 휴장이면 그 시장(KR 국내·US 미국)의 지표는 비어 있어도 완료로 봄. 가상자산은 휴장일에도 채워야 완료. 금요일 휴장이 새로 생기면 여기에 추가
FRI_CLOSED={'2026-12-25':'KR US','2027-01-01':'KR US','2027-03-26':'US','2027-06-18':'US','2027-12-24':'US','2027-12-31':'KR'}
def week_friday(wid):  # 주차는 목요일이 속한 달 기준: N번째 목요일의 다음 날
    import datetime as dt
    y,m,n=map(int,wid.split('-')); d=dt.date(y,m,1)
    return (d+dt.timedelta((3-d.weekday())%7+7*(n-1)+1)).isoformat()
def week_missing():  # 아직 안 채워진 금요일 지표 이름
    closed=FRI_CLOSED.get(week_friday(WEEK_ID),'').split()
    KR=('KOSPI','KOSDAQ','국고채','원/달러')
    rows=[(r[0],r[2]) for L in (EQ,BD,FX) for r in L]+list(FL_RAW.items())
    return [n for n,v in rows if v[-1] is None and ('KR' if n.startswith(KR) else 'US') not in closed]+[r[0] for r in CR if r[2][-1] is None]
WEEK_MENU=WEEK_LABEL+(' (진행 중)' if week_missing() else '')
CHG={}; LV={}; FLP={}; FLS={}  # 표에서 계산한 변동·수준 값 — 요약 문장은 이 값만 끌어다 씀
def pct_rows(rows,kind):
    out=[]
    for name,src,vals,dp,reason in rows:
        LV[name]=f(last(vals[1:]),dp) if any(v is not None for v in vals[1:]) else '—'
        if nodata(vals): out.append(row(name,src,vals,dp,'—',False,E(reason))); CHG[name]='—'; continue
        if kind=='pct': ch=wk_pct(vals); txt=sgn(ch,1,'%')
        elif kind=='bp': ch=(last(vals)-vals[1])*100; txt=sgn(ch,1,'bp')
        elif kind=='won': ch=last(vals)-vals[1]; txt=sgn(ch,1,'원')
        elif kind=='usd': ch=last(vals)-vals[1]; txt=sgn(ch,1,'억달러')
        out.append(row(name,src,vals,dp,txt,ch<0,E(reason))); CHG[name]=txt
    return out

fx_rows=pct_rows(FX[:1],'won')+pct_rows(FX[1:],'pct')
cr_rows=pct_rows(CR[:1],'pct')+pct_rows(CR[1:],'usd')
eq_rows=pct_rows(EQ,'pct'); bd_rows=pct_rows(BD,'bp')
fl_rows=[row(n,s,v,dp,t,neg,E(r),True) for n,s,v,dp,t,neg,r,_ in FL]
def jo(x):  # 억원 → '5조3,780억원'
    a=abs(x); return (f"{a//10000}조{a%10000:,}억원" if a%10000 else f"{a//10000}조원") if a>=10000 else f"{a:,}억원"
def flw(x): return jo(x)+(' 순매도' if x<0 else ' 순매수')
for n,_s,v,dp,t,neg,r,_ in FL:
    CHG[n]=t; FLP[n]=flw(v[1]); w=[x for x in v[2:] if x is not None]; FLS[n]=flw(sum(w)) if w else '—'
import re as _re2
def T(t):
    """요약 문장의 자리표시자를 표 계산값으로 바꿈. 숫자를 손으로 적지 않으므로 카드·표·요약이 항상 같은 값을 씀.
    [[지표]]=전주말 대비 변동(예: △2.0%), [[지표:v]]=표의 마지막 값, [[수급항목:s]]=이번 주 누적(예: 5조3,780억원 순매도),
    [[수급항목:p]]=전주말 열 누적. 없는 이름을 쓰면 빌드가 멈춤."""
    def g(m):
        k,o=m.group(1),m.group(2)
        return {'v':LV,'p':FLP,'s':FLS}[o][k] if o else CHG[k]
    return E(_re2.sub(r'\[\[([^\]:]+)(?::(v|p|s))?\]\]',g,t))

def spark(vals,neg):
    xs=[v for v in vals if v is not None]; lo,hi=min(xs),max(xs); r=(hi-lo) or 1; n=len(xs)
    pts=' '.join(f'{2+56*i/(n-1):.1f},{22-20*(x-lo)/r:.1f}' for i,x in enumerate(xs))
    return f'<svg viewBox="0 0 60 24" aria-hidden="true"><polyline points="{pts}"/></svg>'
KPI=[("KOSPI","12/24",EQ[0],'pct',1,''),("S&P500","12/24",EQ[2],'pct',1,''),("국고채 10Y","12/24",BD[1],'bp',3,'%'),
     ("미국채 10Y","12/24",BD[4],'bp',2,'%'),("원/달러","12/24",FX[0],'won',1,''),("WTI","12/24",FX[1],'pct',1,'')]
kpi=''
for lab,dt,r,kind,dp,suf in KPI:
    vals=r[2]; lv=last(vals)
    ch=0 if nodata(vals) else {'pct':wk_pct(vals),'bp':(lv-vals[1])*100,'won':lv-vals[1]}[kind]
    txt='—' if nodata(vals) else sgn(ch,1,{'pct':'%','bp':'bp','won':'원'}[kind])
    assert txt==CHG[lab],(lab,txt,CHG[lab])  # 카드와 표 변동값 일치 확인
    kpi+=f'<div class="k{" kdn" if ch<0 else (" kup" if ch>0 else "")}"><div class="kt">{lab}<span>{dt}</span></div><div class="kv">{f(lv,dp)}{suf}</div><div class="kb"><b>{txt}</b><i>전주말 대비</i>{spark(vals,ch<0)}</div></div>'

# ---- 주간 요약 문장: 시장 숫자는 반드시 자리표시자로 씀 (T() 설명 참고) ----
SUM_EQ="KOSPI는 12/22 미 하원의 대중 반도체 수출통제법 가결에 급락했으나 12/23 미래대응기금 운용 개시로 유입 기대가 커진 가운데 기관 매수가 들어오며 반등, 주간 [[KOSPI]]. 미국은 미·중 무역휴전 6개월 연장에 12/23~24 이틀 연속 올라 S&P500 [[S&P500]], NASDAQ [[NASDAQ]]."
SUM_FL="12/21~24 코스피에서 외국인은 [[KOSPI 외국인:s]], 기관은 [[KOSPI 기관:s]]. 코스닥은 외국인 [[KOSDAQ 외국인:s]], 기관 [[KOSDAQ 기관:s]]."
SUM_BD="국고채는 12/22 반도체 수출통제법발 증시 급락에 안전자산 선호가 커지며 하락(3Y [[국고채 3Y]], 10Y [[국고채 10Y]]). 미국채 10Y는 근원 PCE가 3년래 최고를 기록하며 연준 추가 인상 전망이 커져 12/24 [[미국채 10Y:v]]%."
SUM_FX="원/달러는 [[원/달러:v]]원([[원/달러]]). WTI는 12/22 중동 충돌 격화에 3주 만에 최고였다가 12/23 트럼프의 이란 추가 공격 계획 부인에 반락해 [[WTI]], 금은 연준 추가 인상 베팅에 하락했다가 12/24 달러 약세에 반등, 주간 [[국제 금]]."
SUM_CR="BTC는 12/22 앤트로픽의 양자내성 암호 연구 공개로 양자 해독 우려가 줄고 12/24 미·중 무역휴전 연장에 위험선호가 살아나며 주간 [[BTC]]. 12/25 기준 USDT 시가총액 [[USDT 시가총액:v]]억달러, USDC [[USDC 시가총액:v]]억달러."
# ---- 맨 위 '이번 주 핵심' 3줄: 시장 숫자는 같은 자리표시자 사용 ----
TOP3=["미 대중 반도체 수출통제법 가결에 12/22 KOSPI △2.2%, 미래기금 유입 기대에 반등, 주간 [[KOSPI]]",
      "연준 추가 인상 전망에 미국채 10Y [[미국채 10Y:v]]%로 5% 재돌파, 근원 PCE 3.4%로 3년래 최고",
      "미·중 무역휴전 7/10까지 6개월 연장에 12/23~24 상승, S&P500 주간 [[S&P500]]"]
# 사용자 지정(26/12/22): 핵심 3줄·업권별 동향·뉴스는 지표 업데이트 때마다 그 주 기사로 함께 갱신, 더 중요한 기사가 나오면 교체.
# 새 주 첫 업데이트 전 등 쓸 내용이 없을 때만 TOP3=[] → 박스 유지, "—" 세 줄 표시
_t3=[T(x) for x in TOP3] if TOP3 else ['—','—','—']
top3='<section class="t3" id="top3" aria-label="이번 주 핵심"><b>이번 주 핵심</b><ol>'+''.join(f'<li>{x}</li>' for x in _t3)+'</ol></section>'
TOPA='#top3'
# ---- 업권별 주요 동향: 그 주 기사로 지표 업데이트 때마다 갱신, 더 중요한 기사가 나오면 교체 (사용자 지정, 26/12/22) ----
# 주중(최종본 전)에는 FIN을 빈 dict로 두면 업권 9행이 모두 "—"로 표시됨
FIN_ORDER=['보험','증권','자산운용','저축은행','리츠','PE','은행','가상자산','해외송금']
FIN={'보험':('27년 실손보험료 평균 9.2% 인상 확정(12/23)','올해 7.8%보다 확대, 1세대 8%대·2~4세대 9%대 인상'),
     '증권':('금감원, 종투사 모험자본 의무비율 27년 20%로 상향(12/22)','벤처 PEF 등 인정 범위 확대, 28년 25%로 추가 상향'),
     '자산운용':('ETF 순자산 400조원 턱걸이, 반도체 조정 여파(12/20)','단일종목 레버리지 4종 15조원대→2조원대로 급감'),
     '저축은행':('27년부터 저축은행 71곳 복지 위기가구 발굴 참여(12/21)','대출 거절·연체 고객에 복지 연계, 취약차주 관리 강화'),
     '리츠':('이번 주 특이 동향 없음','—'),
     'PE':('스틱인베, 에쓰푸드 영구채 700억원 인수(12/21)','크레딧펀드 투자 확대, 중견기업 자본 확충 수단 다양화'),
     '은행':('해킹 잇따라 금융위, 22일 5대 지주·은행 소집(12/20)','정보 유출 은행 10곳, 보안·내부통제 강화 압박'),
     '가상자산':('두나무·빗썸 3분기 영업적자, 크립토 윈터 장기화(12/21)','업비트 출범 후 첫 분기 적자, 해킹·규제 부담 지속'),
     '해외송금':('센트비, 해외송금 누적 거래액 14조원 공개(12/23)','연말 송금 성수기 대응, 실적 영향은 추가 확인 필요')}
fin_rows=''.join(f'<tr><th scope="row">{k}</th><td>{E(FIN.get(k,("—","—"))[0])}</td><td>{E(FIN.get(k,("—","—"))[1])}</td></tr>' for k in FIN_ORDER)
css=open('style2.css').read()
import chartlib as _cl; _per=_cl.per('주간')
out=f'''<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><script>try{{if(sessionStorage.getItem('wbTheme')==='dark')document.documentElement.dataset.theme='dark'}}catch(e){{}}</script><meta name="viewport" id="vp" content="width=device-width,initial-scale=1">
<title>주간 경제 동향 · {WEEK_LABEL}</title>
<meta name="claude:search" content="26년 12월 4주차 주간 경제 동향 브리핑. 주식·수급·채권·환율·원자재·가상자산·거시·서울 부동산·주요 일정·금융업 동향을 일자별 종가 표와 주간변동, 지표별 변동 사유로 정리. 흰 바탕 카드와 첫 열 고정 표로 구성된 주간 마켓 모니터 형식.">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Nanum+Myeongjo:wght@400;700;800&display=swap">
<style>{css}</style></head><body>
<header class="top"><div class="w bar"><span class="brand">{_per}</span><span class="mid"><select id="wkSel" aria-label="주차 선택"><option value="{WEEK_ID}" selected>{WEEK_MENU}</option></select></span><span class="acts"><button id="viewBtn" type="button">PC</button><button id="themeBtn" type="button">DARK</button></span></div>
<div class="w intro"><h1 class="tabs"><span class="tb on" aria-current="page">주간 경제 동향</span><span class="tsep" aria-hidden="true">|</span><a class="tb" href="news.html">뉴스</a></h1><p class="ml">종가 기준 · 변동은 전주말(12/18) 종가 대비</p></div></header>
<nav class="nv"><div class="w"><a href="{TOPA}">핵심 요약</a><a href="#sec-equities">주식</a><a href="#sec-flows">수급</a><a href="#sec-bonds">채권</a><a href="#sec-fx">환율·원자재</a><a href="#sec-crypto">가상자산</a><a href="#sec-macro">거시</a><a href="#sec-realestate">부동산</a><a href="#sec-schedule">일정</a><a href="#sec-finance">업권별 동향</a></div></nav>
<main class="w">
{top3}
<section id="kpi" class="kg">{kpi}</section>
<p class="basis">국내 지표는 12/24(목) 종가, 미국 지표는 12/24(현지) 종가까지 반영 · 12/25 성탄절 휴장 · BTC는 12/25(UTC)까지 · USDT·USDC 시가총액은 12/25까지</p>
{sec("sec-equities","01","주식시장","단위: pt, %",table(eq_rows,"전주말<br>대비")+summary(T(SUM_EQ)))}
{sec("sec-flows","02","국내 증시 수급","단위: 억원",table(fl_rows,"12/21~25<br>누적").replace("전주말<span></span>","전주말<span>12/14~18 누적</span>",1)+summary(T(SUM_FL)))}
{sec("sec-bonds","03","채권시장","단위: %, bp",table(bd_rows,"전주말<br>대비")+summary(T(SUM_BD)))}
{sec("sec-fx","04","환율·원자재","단위: 원, $/bbl, $/oz",table(fx_rows,"전주말<br>대비")+summary(T(SUM_FX)))}
{sec("sec-crypto","05","가상자산","단위: $, 억달러",table(cr_rows,"전주말<br>대비")+summary(T(SUM_CR)))}
<section class="card" id="sec-macro"><header class="sh"><span class="sn">06</span><h2>거시경제<span class="hu">(%, bp)</span></h2></header>
<div class="mg">
<div class="m"><span class="ml2">한국 기준금리</span><b>3.25%</b><span class="mc up">+25bp</span><small>11/26 인상</small></div>
<div class="m"><span class="ml2">미국 기준금리</span><b>4.25%</b><span class="mc up">+25bp</span><small>12/10 인상 · 목표범위 상단</small></div>
<div class="m"><span class="ml2">한국 CPI 전년동월비</span><b>2.7%</b><small>11월</small></div>
<div class="m"><span class="ml2">미국 CPI 전년동월비</span><b>3.7%</b><small>11월</small></div>
</div></section>
<section class="card" id="sec-realestate"><header class="sh"><span class="sn">07</span><h2>서울 아파트 시장<span class="hu">(%, p)</span></h2><span class="su">부동산원·KB 12/21 조사 기준</span></header>
<div class="tw"><table class="s re"><thead><tr><th class="c0">지표</th><th>한국부동산원</th><th>KB부동산</th><th class="rh">변동 사유</th></tr></thead><tbody>
<tr><th scope="row">매매가격 <em>전주비</em></th><td class="dn">△0.11%</td><td class="dn">△0.02%</td><td class="rs">관망세 속 강남권 고가·구축 단지 하락 거래, 부동산원 4주·KB 2주 연속 하락</td></tr>
<tr><th scope="row">전세가격 <em>전주비</em></th><td class="up">+0.03%</td><td class="up">+0.11%</td><td class="rs">상승 지속, 부동산원 오름폭 절반 축소·KB는 확대(원인 보도 미확인)</td></tr>
<tr><th scope="row">매수우위지수 <em>기준 100</em></th><td>—</td><td>40.2 <span class="dn">(△2.1p)</span></td><td class="rs">집값 하락세에 매수 심리 위축, 5주 연속 하락</td></tr>
</tbody></table></div><p class="note">매수우위지수는 KB부동산만 집계</p></section>
<section class="card" id="sec-schedule"><header class="sh"><span class="sn">08</span><h2>주요 일정·이벤트<span class="hu">(한국시간 기준)</span></h2></header>
<div class="tw"><table class="s ev"><colgroup><col style="width:64px"><col style="width:104px"><col style="width:170px"><col><col></colgroup><thead><tr><th class="c0">국가</th><th>일시</th><th>발표</th><th>결과</th><th>영향</th></tr></thead><tbody><tr><th scope="row" rowspan="3">한국</th><td class="dt">12/21</td><td class="ev">12월 1~20일 수출</td><td>788.6억달러(전년동기비 +83.5%) 사상 최대, 반도체 +237.3%</td><td>—</td></tr><tr><td class="dt">12/22</td><td class="ev">27년 경제정책방향 발표</td><td>성장률 3.9% 전망, 3대 민생에 50조원 투입</td><td>—</td></tr><tr><td class="dt">12/23</td><td class="ev">미래대응기금 여유자금 위탁운용 개시</td><td>여유자금 129.2조원, 주식 목표 비중 15.2%</td><td>개시일 KOSPI +1.0%, 기관 9,583억원 순매수</td></tr><tr><th scope="row" rowspan="5">미국</th><td class="dt">12/20~21(현지)</td><td class="ev">상·하원, 대중 반도체 수출통제 강화법 가결</td><td>하원 331대 0 가결, 대통령 서명만 남음</td><td>12/22 KOSPI △2.2%, SK하이닉스 △5.2%</td></tr><tr><td class="dt">12/22(현지)</td><td class="ev">S&amp;P글로벌, 엔비디아 신용등급 강등</td><td>AA→AA-, 내부통제 중대 결함·수출통제 위반 조사</td><td>엔비디아 △4.6%, 필라델피아 반도체지수 △4.6%</td></tr><tr><td class="dt">12/23 22:30</td><td class="ev">11월 개인소비지출(PCE) 물가</td><td>전년동월비 3.8%(예상 3.7%), 근원 3.4% 3년래 최고</td><td>CME 1월 인상 확률 83→85%로 상승</td></tr><tr><td class="dt">12/23(현지)</td><td class="ev">미·중 무역휴전 6개월 연장</td><td>27/1/10 만료→7/10까지, 현 관세 수준 유지</td><td>뉴욕 3대 지수 상승, NASDAQ +1.1%</td></tr><tr><td class="dt">12/24(현지)</td><td class="ev">트럼프, 반도체 수출통제법 서명 의사</td><td>NBC 인터뷰서 거부권 행사 않겠다고 밝힘</td><td>—</td></tr></tbody></table></div></section>
<section class="card" id="sec-finance"><header class="sh"><span class="sn">09</span><h2>업권별 주요 동향</h2></header>
<div class="tw"><table class="s ev"><colgroup><col style="width:88px"><col><col></colgroup><thead><tr><th class="c0">업권</th><th>주요 뉴스</th><th>업계 영향</th></tr></thead><tbody>{fin_rows}</tbody></table></div></section>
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
out=out.replace('</body></html>',_wm.script(_wm.update(WEEK_ID,WEEK_MENU))+'</body></html>')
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
