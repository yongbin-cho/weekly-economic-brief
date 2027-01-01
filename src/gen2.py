import time as _t
BUILD_V=_t.strftime('%m%d%H%M')
# ---- 주차 설정: 새 주로 넘어갈 때 이 두 줄을 바꿉니다 (드롭다운·제목에 반영) ----
WEEK_ID='2026-12-5'
WEEK_LABEL='26년 12월 5주차'
import html
E=html.escape
D=None
COLS=[("전월말","","p"),("전주말","","a"),("28","월",""),("29","화",""),("30","수",""),("31","목",""),("1/1","금","")]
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
EQ=[("KOSPI","Yahoo Finance",[5221.17,D,5246.43,5139.09,5238.44,5177.80,D,D],1,
 "12/28 수출통제법 발효 확정·양도세 회피 매도에 △2.0%, 12/30 미 반도체주 약세·메모리 피크아웃 우려에 △1.2%"),
("KOSDAQ","Yahoo Finance",[736.55,D,737.23,737.70,761.80,779.11,D,D],1,
 "12/29~30 바이오·2차전지 저가 매수와 순환매에 이틀 연속 상승(+3.3%, +2.3%)"),
("S&P500","Yahoo Finance",[7344.73,D,7430.93,7418.97,7393.40,7331.44,7265.61,D],1,
 "쿠바 공습·CXMT 경쟁 우려에 이어 12/31 미 이란 재공습 검토 보도에 유가·금리 급등, 4일 연속 하락"),
("NASDAQ","Yahoo Finance",[24479.21,D,25187.15,25090.63,24936.33,24729.82,24493.17,D],1,
 "대중 수출통제법 발효 임박에 반도체주 약세, 12/31 유가·금리 급등에 △1.0%")]

def eok(x): return None if x is None else round(x/1e8)
FL_RAW={  # [전월말 열, (삭제), 전주말 자리(PREV 합계로 대체), 12/28~1/1] — 마감 시황 기사
 "KOSPI 외국인":[2959567167694,0,0,525600000000,-419500000000,-246090000000,D,D],
 "KOSPI 기관":[-1023683629876,0,0,1701200000000,-91800000000,-919430000000,D,D],
 "KOSDAQ 외국인":[-87190575598,0,0,192300000000,214100000000,80090000000,D,D],
 "KOSDAQ 기관":[288140004430,0,0,177600000000,48600000000,213400000000,D,D]}
FL_R={
 "KOSPI 외국인":"12/29~30 순매도, 12/30 반도체 대형주 차익실현·리밸런싱 매도",
 "KOSPI 기관":"12/28 1조7,012억원 순매수 후 12/30 반도체주 차익실현·리밸런싱 매도",
 "KOSDAQ 외국인":"12/29~30 바이오·2차전지 저가 매수와 순환매",
 "KOSDAQ 기관":"12/29~30 외국인과 함께 바이오·2차전지 매수"}
for k in FL_RAW: del FL_RAW[k][1]
PREV={ # 12/21~12/24 일별 순매수(원, 마감 시황 기사 기준, 12/25 휴장)
 "KOSPI 외국인":[-469300000000,-1143500000000,6900000000,-406700000000],
 "KOSPI 기관":[1301500000000,4600000000,958300000000,1544200000000],
 "KOSDAQ 외국인":[-102600000000,-151000000000,-87300000000,34300000000],
 "KOSDAQ 기관":[128500000000,-149900000000,-53600000000,-50700000000]}
FL=[]
for k,v in FL_RAW.items():
    e=[eok(x) for x in v]; e[1]=sum(eok(x) for x in PREV[k]); s=sum(x for x in e[2:] if x is not None)
    FL.append((k,"다음 금융",e,0,"—" if nodata(e) else f"{sgn(s,0)}",s<0,FL_R[k],True))

BD=[("국고채 3Y","한국은행",[3.674,D,3.456,3.470,3.511,3.511,D,D],3,
 "12/28 레벨 부담·12/29 상승(원인 미확인), 12/30 외국인 선물 매수에 보합"),
("국고채 10Y","한국은행",[3.841,D,3.642,3.627,3.688,3.681,D,D],3,
 "12/29 상승(원인 기사 미확인) 후 12/30 외국인 국채선물 매수에 소폭 하락"),
("국고채 30Y","한국은행",[3.887,D,3.853,3.865,3.964,3.935,D,D],3,
 "12/29 장기물 중심 상승(원인 기사 미확인), 12/30 일부 되돌림"),
("미국채 3Y","미 재무부",[4.74,D,4.85,4.85,4.86,4.84,5.00,D],2,
 "12/31 미 이란 재공습 검토 보도에 유가 급등, 연준 추가 인상 우려 확대"),
("미국채 10Y","미 재무부",[4.93,D,5.04,5.04,5.07,5.06,5.21,D],2,
 "12/31 미 이란 재공습 검토 보도에 유가 급등, 물가·추가 인상 우려에 5.2%대"),
("미국채 30Y","미 재무부",[5.31,D,5.43,5.44,5.46,5.47,5.58,D],2,
 "12/29 입찰 부진에 오른 뒤 12/31 이란발 유가 급등에 추가 상승")]
FX=[("원/달러","한국은행",[1324.8,D,1335.4,1335.8,1330.3,1333.0,D,D],1,
 "12/29 2주 만의 최저 후 12/30 FOMC 의사록 경계 속 달러 강세에 반등"),
("WTI","Yahoo Finance",[82.40,D,80.93,79.89,78.93,76.36,80.87,D],1,
 "12/30 원유 재고 급증에 △3.3% 후 12/31 미 이란 재공습 검토 보도에 +5.9%"),
("국제 금","Yahoo Finance",[3665.80,D,3646.70,3603.10,3564.20,3533.60,3596.70,D],1,
 "연준 의사록 추가 인상 지지·달러 강세에 12/30까지 하락, 12/31 +1.8% 반등(원인 보도 미확인)")]

for L in (EQ,BD,FX):
    for r in L: del r[2][1]
CR=[("BTC","Yahoo Finance",[59535.66,D,49856.13,48965.03,48033.1,49938.2,49322.44,D],0,"12/29까지 지정학 불확실성·미국채 10Y 5% 돌파에 약세, 12/30 +4.0% 반등 후 12/31 △1.2%(원인 보도 미확인)"),
("USDT 시가총액","CoinGecko",[1735.19,D,1698.42,1692.10,D,D,D,D],1,"소폭 감소(별도 원인 보도 없음), 12/29 열은 CoinGecko 확인 후 반영"),
("USDC 시가총액","CoinGecko",[691.30,D,692.94,692.23,D,D,D,D],1,"보합(별도 원인 보도 없음), 12/29 열은 CoinGecko 확인 후 반영")]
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
KPI=[("KOSPI","12/30",EQ[0],'pct',1,''),("S&P500","12/31",EQ[2],'pct',1,''),("국고채 10Y","12/30",BD[1],'bp',3,'%'),
     ("미국채 10Y","12/31",BD[4],'bp',2,'%'),("원/달러","12/30",FX[0],'won',1,''),("WTI","12/31",FX[1],'pct',1,'')]
kpi=''
for lab,dt,r,kind,dp,suf in KPI:
    vals=r[2]; lv=last(vals)
    ch=0 if nodata(vals) else {'pct':wk_pct(vals),'bp':(lv-vals[1])*100,'won':lv-vals[1]}[kind]
    txt='—' if nodata(vals) else sgn(ch,1,{'pct':'%','bp':'bp','won':'원'}[kind])
    assert txt==CHG[lab],(lab,txt,CHG[lab])  # 카드와 표 변동값 일치 확인
    kpi+=f'<div class="k{" kdn" if ch<0 else (" kup" if ch>0 else "")}"><div class="kt">{lab}<span>{dt}</span></div><div class="kv">{f(lv,dp)}{suf}</div><div class="kb"><b>{txt}</b><i>전주말 대비</i>{spark(vals,ch<0)}</div></div>'

# ---- 주간 요약 문장: 시장 숫자는 반드시 자리표시자로 씀 (T() 설명 참고) ----
SUM_EQ="KOSPI는 12/28 수출통제법 발효 확정·대주주 양도세 회피 매도에 급락한 뒤 12/29 반등했으나, 12/30 미 반도체주 약세와 메모리 피크아웃 우려로 다시 내려 주간 [[KOSPI]]. KOSDAQ은 바이오·2차전지 저가 매수와 순환매에 주간 [[KOSDAQ]]. 미국은 쿠바 공습·중국 CXMT 경쟁 우려에 이어 12/31 미국의 이란 재공습 검토 보도로 유가·금리가 급등해 4일 연속 하락, 주간 S&P500 [[S&P500]], NASDAQ [[NASDAQ]]."
SUM_FL="이번 주 코스피 외국인 [[KOSPI 외국인:s]], 기관 [[KOSPI 기관:s]]. 개인은 12/28 대주주 양도세 회피 매도로 2조1,605억원 순매도 후 12/29 5,429억원, 12/30 1조1,406억원 순매수. 코스닥은 외국인 [[KOSDAQ 외국인:s]], 기관 [[KOSDAQ 기관:s]]."
SUM_BD="국고채는 12/29 전 구간 금리가 오른 뒤 12/30 외국인 국채선물 매수에 장기물 중심으로 내려 주간 3Y [[국고채 3Y]], 10Y [[국고채 10Y]]. 미국채 10Y는 12/31 미국의 이란 재공습 검토 보도에 유가가 급등하고 연준 추가 인상 우려가 커져 [[미국채 10Y:v]]%(주간 [[미국채 10Y]])로 마감."
SUM_FX="원/달러는 12/29 장중 2주 만의 최저까지 내린 뒤 12/30 FOMC 의사록 경계감 속 달러 강세에 [[원/달러:v]]원(주간 [[원/달러]]). WTI는 12/30 미 원유 재고 급증에 내렸다가 12/31 미국의 이란 재공습 검토 보도에 5.9% 급등해 주간 [[WTI]]. 금은 연준 의사록에서 추가 인상 지지가 확인되고 달러가 강세를 보여 12/30까지 내렸다가 12/31 1.8% 반등해 주간 [[국제 금]]."
SUM_CR="BTC는 쿠바 공습에 따른 지정학 불확실성과 미국채 10Y 5% 돌파로 12/29까지 내렸다가, 12/30 연준 매파 의사록에도 4.0% 반등한 뒤 12/31 1.2% 내려 [[BTC:v]]달러(주간 [[BTC]], 12/30~31 등락 원인 보도는 미확인). 12/28 기준 USDT 시가총액 [[USDT 시가총액:v]]억달러, USDC [[USDC 시가총액:v]]억달러."
# ---- 맨 위 '이번 주 핵심' 3줄: 시장 숫자는 같은 자리표시자 사용 ----
TOP3=["미 대중 반도체 수출통제법 발효 임박·메모리 피크아웃 우려에 KOSPI [[KOSPI]], NASDAQ [[NASDAQ]]",
      "미 이란 재공습 검토 보도에 유가 급등, 미국채 10Y [[미국채 10Y]] 올라 [[미국채 10Y:v]]%",
      "AI 메모리 수요에 12월 반도체 수출 258.5% 급증, 26년 수출 첫 1조 달러 돌파"]
# 사용자 지정(26/12/22): 핵심 3줄·업권별 동향·뉴스는 지표 업데이트 때마다 그 주 기사로 함께 갱신, 더 중요한 기사가 나오면 교체.
# 새 주 첫 업데이트 전 등 쓸 내용이 없을 때만 TOP3=[] → 박스 유지, "—" 세 줄 표시
_t3=[T(x) for x in TOP3] if TOP3 else ['—','—','—']
top3='<section class="t3" id="top3" aria-label="이번 주 핵심"><b>이번 주 핵심</b><ol>'+''.join(f'<li>{x}</li>' for x in _t3)+'</ol></section>'
TOPA='#top3'
# ---- 업권별 주요 동향: 그 주 기사로 지표 업데이트 때마다 갱신, 더 중요한 기사가 나오면 교체 (사용자 지정, 26/12/22) ----
# 주중(최종본 전)에는 FIN을 빈 dict로 두면 업권 9행이 모두 "—"로 표시됨
FIN_ORDER=['보험','증권','자산운용','저축은행','리츠','PE','은행','가상자산','해외송금']
FIN={'보험':('해약환급금준비금 규제 완화, 보험사 묶인 돈 39조원 풀려(12/28)','26년 결산부터 적용, 상장 보험사 배당 재개 가능성'),
     '증권':('코스피 연간 +22.9%로 폐장, 외국인 232.6조원 순매도(12/30)','외국인 이탈 속 개인·기관 수급 의존, 새해 수급 확인 필요'),
     '자산운용':('ETF 순자산 413.5조원, 연간 39.2% 증가(12/30)','평균 수익률 0.34%로 저조, 성과 개선 과제'),
     '저축은행':('저축은행 특별계정 27년 말까지 1년 연장(12/29)','남은 결손 1.5조원 해소 때까지 업계 예보료 전액 투입 지속'),
     '리츠':('리츠협회, 공제회 출자 리츠 대기업집단 합산 제외 건의(12/27)','공제회 리츠 신규 투자 중단·지분 매각, 자금 위축 가능성'),
     'PE':('대동 인수전에 인도 타페·미 PEF 플래티넘 참여(12/27)','EV 1.5조원대 회생 M&A, 외국계 PEF 참여 확대'),
     '은행':('국내은행 1~3분기 이자이익 48.4조원, 8.2% 증가(12/28)','이자이익 최대 속 연체율 상승, 건전성 관리 부담'),
     '가상자산':('디지털자산기본법 연내 처리 어려울 전망(12/27)','거래소 지분 20% 제한·스테이블코인 발행 주체 이견 지속'),
     '해외송금':('금융위, 블록체인 송금·결제 망분리 특례 추진(12/29)','스테이블코인 송금은 제외, 핀테크 적용 여부 확인 필요')}
fin_rows=''.join(f'<tr><th scope="row">{k}</th><td>{E(FIN.get(k,("—","—"))[0])}</td><td>{E(FIN.get(k,("—","—"))[1])}</td></tr>' for k in FIN_ORDER)
css=open('style2.css').read()
import chartlib as _cl; _per=_cl.per('주간')
out=f'''<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><script>try{{if(sessionStorage.getItem('wbTheme')==='dark')document.documentElement.dataset.theme='dark'}}catch(e){{}}</script><meta name="viewport" id="vp" content="width=device-width,initial-scale=1">
<title>주간 경제 동향 · {WEEK_LABEL}</title>
<meta name="claude:search" content="26년 12월 5주차 주간 경제 동향 브리핑. 주식·수급·채권·환율·원자재·가상자산·거시·서울 부동산·주요 일정·금융업 동향을 일자별 종가 표와 주간변동, 지표별 변동 사유로 정리. 흰 바탕 카드와 첫 열 고정 표로 구성된 주간 마켓 모니터 형식.">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Nanum+Myeongjo:wght@400;700;800&display=swap">
<style>{css}</style></head><body>
<header class="top"><div class="w bar"><span class="brand">{_per}</span><span class="mid"><select id="wkSel" aria-label="주차 선택"><option value="{WEEK_ID}" selected>{WEEK_MENU}</option></select></span><span class="acts"><button id="viewBtn" type="button">PC</button><button id="themeBtn" type="button">DARK</button></span></div>
<div class="w intro"><h1 class="tabs"><span class="tb on" aria-current="page">주간 경제 동향</span><span class="tsep" aria-hidden="true">|</span><a class="tb" href="news.html">뉴스</a></h1><p class="ml">종가 기준 · 변동은 전주말(12/24) 종가 대비</p></div></header>
<nav class="nv"><div class="w"><a href="{TOPA}">핵심 요약</a><a href="#sec-equities">주식</a><a href="#sec-flows">수급</a><a href="#sec-bonds">채권</a><a href="#sec-fx">환율·원자재</a><a href="#sec-crypto">가상자산</a><a href="#sec-macro">거시</a><a href="#sec-realestate">부동산</a><a href="#sec-schedule">일정</a><a href="#sec-finance">업권별 동향</a></div></nav>
<main class="w">
{top3}
<section id="kpi" class="kg">{kpi}</section>
<p class="basis">국내 지표는 12/30(수) 올해 마지막 거래일 종가, 미국 지표는 12/31(현지) 종가까지 반영 · 12/31 국내 연말 휴장, 1/1 국내·미국 휴장 · BTC는 12/31(UTC)까지(12/28은 NimbusCalc, 12/29·30은 CoinGlass 일별 종가, 12/31은 Yahoo 일별 종가(Admiral Markets 인용), 전주말 열은 12/25) · USDT·USDC 시가총액은 12/28까지</p>
{sec("sec-equities","01","주식시장","단위: pt, %",table(eq_rows,"전주말<br>대비")+summary(T(SUM_EQ)))}
{sec("sec-flows","02","국내 증시 수급","단위: 억원",table(fl_rows,"12/28~1/1<br>누적").replace("전주말<span></span>","전주말<span>12/21~24 누적</span>",1)+summary(T(SUM_FL)))}
{sec("sec-bonds","03","채권시장","단위: %, bp",table(bd_rows,"전주말<br>대비")+summary(T(SUM_BD)))}
{sec("sec-fx","04","환율·원자재","단위: 원, $/bbl, $/oz",table(fx_rows,"전주말<br>대비")+summary(T(SUM_FX)))}
{sec("sec-crypto","05","가상자산","단위: $, 억달러",table(cr_rows,"전주말<br>대비")+summary(T(SUM_CR)))}
<section class="card" id="sec-macro"><header class="sh"><span class="sn">06</span><h2>거시경제<span class="hu">(%, bp)</span></h2></header>
<div class="mg">
<div class="m"><span class="ml2">한국 기준금리</span><b>3.25%</b><span class="mc up">+25bp</span><small>11/26 인상</small></div>
<div class="m"><span class="ml2">미국 기준금리</span><b>4.25%</b><span class="mc up">+25bp</span><small>12/10 인상 · 목표범위 상단</small></div>
<div class="m"><span class="ml2">한국 CPI 전년동월비</span><b>2.9%</b><small>12월</small></div>
<div class="m"><span class="ml2">미국 CPI 전년동월비</span><b>3.7%</b><small>11월</small></div>
</div></section>
<section class="card" id="sec-realestate"><header class="sh"><span class="sn">07</span><h2>서울 아파트 시장<span class="hu">(%, p)</span></h2><span class="su">부동산원 12/28·KB 12/21 조사 기준</span></header>
<div class="tw"><table class="s re"><thead><tr><th class="c0">지표</th><th>한국부동산원</th><th>KB부동산</th><th class="rh">변동 사유</th></tr></thead><tbody>
<tr><th scope="row">매매가격 <em>전주비</em></th><td class="dn">△0.08%</td><td class="dn">△0.02%</td><td class="rs">관망세 속 일부 재건축·대단지 하락 거래, 부동산원 5주 연속 하락(낙폭 축소)</td></tr>
<tr><th scope="row">전세가격 <em>전주비</em></th><td>0.00%</td><td class="up">+0.11%</td><td class="rs">부동산원은 선호 단지 상승과 일부 단지 하락이 상쇄돼 99주 만에 보합</td></tr>
<tr><th scope="row">매수우위지수 <em>기준 100</em></th><td>—</td><td>40.2 <span class="dn">(△2.1p)</span></td><td class="rs">집값 하락세에 매수 심리 위축, 5주 연속 하락</td></tr>
</tbody></table></div><p class="note">매수우위지수는 KB부동산만 집계</p></section>
<section class="card" id="sec-schedule"><header class="sh"><span class="sn">08</span><h2>주요 일정·이벤트<span class="hu">(한국시간 기준)</span></h2></header>
<div class="tw"><table class="s ev"><colgroup><col style="width:64px"><col style="width:104px"><col style="width:170px"><col><col></colgroup><thead><tr><th class="c0">국가</th><th>일시</th><th>발표</th><th>결과</th><th>영향</th></tr></thead><tbody><tr><th scope="row" rowspan="4">한국</th><td class="dt">12/28</td><td class="ev">결산배당 매수·대주주 양도세 회피 매도 시한</td><td>대주주 기준 종목당 50억원 유지, 개인 2조1,605억원 순매도</td><td>KOSPI △2.0%(수출통제법 악재 겹침)</td></tr><tr><td class="dt">12/30</td><td class="ev">올해 증시 마지막 거래일</td><td>KOSPI 5,177.80, 연간 +22.9%(1/4 10시 개장)</td><td>—</td></tr><tr><td class="dt">12/31</td><td class="ev">12월 소비자물가</td><td>전년동월비 2.9%, 근원 3.0%로 4개월 만에 3%대</td><td>—</td></tr><tr><td class="dt">1/1</td><td class="ev">12월·연간 수출입동향</td><td>12월 수출 1,413억달러(+103.3%), 반도체 +258.5%</td><td>—</td></tr><tr><th scope="row" rowspan="4">미국</th><td class="dt">12/27(현지)</td><td class="ev">트럼프, 반도체 수출통제법 서명 없이 발효 허용</td><td>서명·거부권 모두 안 해 1/1 전후 자동 발효 전망</td><td>12/28 SK하이닉스 △3.7%, KOSPI △2.0%</td></tr><tr><td class="dt">12/28(현지)</td><td class="ev">미국, 쿠바 아바나 군사시설 공습</td><td>정밀폭탄 32발로 항구 인근 창고 4곳 타격</td><td>NASDAQ △0.4%, 원/달러 장 마감 후 1,340원 돌파</td></tr><tr><td class="dt">12/31 04:00</td><td class="ev">12월 FOMC 의사록 공개</td><td>거의 모든 참석자 추가 인상 적절, 일부 50bp 검토</td><td>달러 유로 대비 22개월 최고, 금 5주 만의 최저</td></tr><tr><td class="dt">12/31(현지)</td><td class="ev">미, 이란 재공습 검토 보도(NYT)</td><td>대규모 군사행동 재개 검토, 최종 결정은 아직</td><td>WTI +5.9%, 미국채 10Y 5.21%, S&amp;P500 △0.9%</td></tr></tbody></table></div></section>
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
