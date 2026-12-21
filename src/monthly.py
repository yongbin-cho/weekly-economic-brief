# 월간 경제 동향 페이지 생성 (monthly.html)
# 주간 화면과 같은 디자인(style2.css)을 쓰고, 열은 전년말·전월말·그달 주차별 금요일·월말 종가
import html, os, re
import chartlib
from decimal import Decimal, ROUND_HALF_UP
E = html.escape
D = None

MONTH_ID = '2026-11'
MONTH_LABEL = '26년 11월'
MONTHS = [('2026-11', '26년 11월')]   # 드롭다운 목록 (최신이 위)

COLS = [("전년말", "25/12/30", "p"), ("전월말", "10/30", "a"),
        ("11/6", "1주", ""), ("11/13", "2주", ""), ("11/20", "3주", ""), ("11/27", "4주", ""), ("11/30", "월말", "")]

def rnd(x, dp): return float(Decimal(str(x)).quantize(Decimal(1).scaleb(-dp), rounding=ROUND_HALF_UP))
def f(v, dp): return '—' if v is None else f"{rnd(v, dp):,.{dp}f}"
def sgn(x, dp, unit=''):
    s = f"{rnd(abs(x), dp):,.{dp}f}{unit}"
    return ('△' + s) if x < 0 else ('+' + s if x > 0 else s)

def row(name, src, vals, dp, chg, reason):
    tds = ''.join(f'<td class="n {k or "t"}">{f(v, dp)}</td>' for (_, _, k), v in zip(COLS, vals))
    c = ' dn' if chg.startswith('△') else (' up' if chg.startswith('+') else '')
    return (f'<tr><th scope="row">{E(name)}<small>{E(src)}</small></th>{tds}'
            f'<td class="n chg{c}">{E(chg)}</td><td class="rs">{E(reason)}</td></tr>')

def table(rows):
    h = '<div class="tw"><table class="ts"><colgroup><col class="w0">' + '<col class="wn">' * 7 + '<col class="wc"><col class="wr"></colgroup><thead><tr><th class="c0">지표</th>'
    for d, w, k in COLS: h += f'<th class="{k or "t"}">{d}<span>{w}</span></th>'
    return h + '<th>전월말<br>대비</th><th class="rh">변동 사유</th></tr></thead><tbody>' + ''.join(rows) + '</tbody></table></div>'

def sec(id_, num, title, unit, body):
    hu = f'<span class="hu">({unit})</span>' if unit else ''
    return f'<section class="card" id="{id_}"><header class="sh"><span class="sn">{num}</span><h2>{title}{hu}</h2></header>{body}</section>'

def summary(t): return f'<p class="sum"><b>월간 요약</b>{t}</p>'

def chg(kind, v):
    a, b = v[1], v[-1]
    if kind == 'pct': return sgn((b / a - 1) * 100, 1, '%')
    if kind == 'bp': return sgn((b - a) * 100, 1, 'bp')
    if kind == 'won': return sgn(b - a, 1, '원')

# ---- 데이터: [전년말, 전월말(10/30), 11/6, 11/13, 11/20, 11/27, 11/30] ----
EQ = [("KOSPI", "Yahoo Finance", [4214.17, 5730.74, 5059.69, 5290.53, 4869.96, 4915.68, 5221.17], 1,
       "미 반도체주 폭락에 11/6(△6.02%)·11/25(△6.16%) 급락, 외국인 매도 지속"),
      ("KOSDAQ", "Yahoo Finance", [925.47, 724.38, 644.27, 699.66, 645.68, 708.99, 736.55], 1,
       "기관 2.6조원 저점 매수(로봇·2차전지), 월말 반등으로 상승 전환"),
      ("S&P500", "Yahoo Finance", [6845.50, 7580.07, 7376.86, 7561.67, 6910.39, 7297.49, 7344.73], 1,
       "AI 투자 수익성 우려에 11/20 △3.7%, 고점 대비 10% 넘게 조정"),
      ("NASDAQ", "Yahoo Finance", [23241.99, 25437.00, 24579.43, 25136.27, 22617.73, 24129.50, 24479.21], 1,
       "11/20 엔비디아 △14%에 △5.28% 폭락, 연간 상승분 한때 반납")]
BD = [("국고채 3Y", "금융투자협회", [2.952, 3.715, 3.613, 3.759, 3.642, 3.685, 3.674], 3,
       "한은 11/26 인상에도 나스닥 급락발 안전자산 선호로 하락"),
      ("국고채 10Y", "금융투자협회", [3.385, 4.008, 3.853, 4.001, 3.857, 3.832, 3.841], 3,
       "외국인 국채선물 순매수, 장기물 중심 강세"),
      ("국고채 30Y", "금융투자협회", [3.257, 4.156, 3.971, 4.074, 4.000, 3.900, 3.887], 3,
       "주요국 장기금리 하락, 초장기물 강세 두드러짐"),
      ("미국채 3Y", "미 재무부", [3.55, 4.65, 4.59, 4.92, 4.65, 4.72, 4.74], 2,
       "10월 CPI 예상 상회(전월비 0.4%), 12월 인상 기대에 상승"),
      ("미국채 10Y", "미 재무부", [4.18, 4.94, 4.86, 5.15, 4.92, 4.94, 4.93], 2,
       "11/13 5.15%까지 오른 뒤 위험회피로 되돌림")]
FX = [("원/달러", "서울외환시장", [1439.0, 1334.3, 1356.6, 1336.7, 1336.2, 1337.9, 1324.8], 1,
       "월초 증시 급락에 1,356원까지 오른 뒤 월말 네고·한은 인상에 하락"),
      ("WTI", "Yahoo Finance·NYMEX", [57.42, 104.12, 90.83, 88.56, 83.98, 83.08, 82.40], 1,
       "중동 원유 수출 지속·IEA 공급과잉 전망, 20년 3월 이후 최대 월간 낙폭"),
      ("국제 금", "Yahoo Finance", [4341.10, 3898.90, 4074.90, 3886.30, 3515.40, 3639.60, 3665.80], 1,
       "연준 추가 인상 기대·달러 강세, 3개월 연속 월간 하락")]
CR = [("BTC", "Yahoo Finance", [87508.83, 77434.75, 75746.93, 68249.27, 58798.98, 59866.37, 59535.66], 0,
       "현물 ETF 사상 최대 월간 유출·금리 인상 우려, 11/20 6만달러 붕괴")]

core_rows = [row(*EQ[0][:4], chg('pct', EQ[0][2]), EQ[0][4]), row(*EQ[2][:4], chg('pct', EQ[2][2]), EQ[2][4]),
             row(*BD[1][:4], chg('bp', BD[1][2]), BD[1][4]), row(*BD[4][:4], chg('bp', BD[4][2]), BD[4][4]),
             row(*FX[0][:4], chg('won', FX[0][2]), FX[0][4]), row(*FX[1][:4], chg('pct', FX[1][2]), FX[1][4]),
             row(*FX[2][:4], chg('pct', FX[2][2]), FX[2][4]), row(*CR[0][:4], chg('pct', CR[0][2]), CR[0][4])]
# ---- 맨 위 '이번 달 핵심' 3줄: 숫자는 표 데이터에서 계산 ----
_g = lambda rows, name: next(r for r in rows if r[0] == name)[2]
TOP3 = lambda: [
    f"미 중간선거 후 AI 규제 우려·AI주 투매에 KOSPI {chg('pct', _g(EQ, 'KOSPI'))}, S&P500 {chg('pct', _g(EQ, 'S&P500'))}",
    f"나스닥 급락에 안전자산 선호, 한은 인상에도 국고채 10Y {chg('bp', _g(BD, '국고채 10Y'))}",
    f"미·이란 종전 기대에 WTI {chg('pct', _g(FX, 'WTI'))}, 금리 인상 우려에 BTC {chg('pct', _g(CR, 'BTC'))}"]
MSUM = '코스피는 미 중간선거 후 AI 규제 우려와 외국인 매도로 △8.9%. 국고채는 한은 인상에도 위험회피로 하락했고, WTI는 종전 기대에 약 21% 급락, BTC도 △23.1%.'
eq_rows = [row(n, s, v, dp, chg('pct', v), r) for n, s, v, dp, r in EQ]
bd_rows = [row(n, s, v, dp, chg('bp', v), r) for n, s, v, dp, r in BD]
fx_rows = [row(*FX[0][:4], chg('won', FX[0][2]), FX[0][4])] + [row(n, s, v, dp, chg('pct', v), r) for n, s, v, dp, r in FX[1:]]
cr_rows = [row(n, s, v, dp, chg('pct', v), r) for n, s, v, dp, r in CR]

def spark(vals):
    xs = [v for v in vals[1:] if v is not None]; lo, hi = min(xs), max(xs); r = (hi - lo) or 1; n = len(xs)
    pts = ' '.join(f'{2 + 56 * i / (n - 1):.1f},{22 - 20 * (x - lo) / r:.1f}' for i, x in enumerate(xs))
    return f'<svg viewBox="0 0 60 24" aria-hidden="true"><polyline points="{pts}"/></svg>'

KPI = [("KOSPI", EQ[0], 'pct', 1, ''), ("S&P500", EQ[2], 'pct', 1, ''), ("국고채 10Y", BD[1], 'bp', 3, '%'),
       ("미국채 10Y", BD[4], 'bp', 2, '%'), ("원/달러", FX[0], 'won', 1, ''), ("WTI", FX[1], 'pct', 1, '')]
kpi = ''
for lab, r, kind, dp, suf in KPI:
    v = r[2]; t = chg(kind, v); cls = ' kdn' if t.startswith('△') else (' kup' if t.startswith('+') else '')
    kpi += (f'<div class="k{cls}"><div class="kt">{E(lab)}<span>11/30</span></div><div class="kv">{f(v[-1], dp)}{suf}</div>'
            f'<div class="kb"><b>{t}</b><i>전월말 대비</i>{spark(v)}</div></div>')

# 외국인 상장주식 순매도 (금감원, 결제일 기준, 억원)
def fl(v): return '—' if v is None else sgn(v, 0)
def flc(v): return '' if v is None else (' dn' if v < 0 else ' up')
FLOW = [("외국인 합계", [-191160, -259780, -199210], "9월부터 3개월 연속 순매도, 누적 65조150억원"),
        ("코스피 외국인", [None, None, -180360], "SK하이닉스·삼성전자 등 반도체 대형주 집중 매도"),
        ("코스닥 외국인", [None, None, -18840], "같은 기간 기관은 코스닥 저점 매수")]
flow = ('<div class="tw"><table class="s re"><thead><tr><th class="c0">구분</th><th>9월</th><th>10월</th><th>11월</th><th class="rh">내용</th></tr></thead><tbody>'
        + ''.join(f'<tr><th scope="row">{E(n)}<small>금융감독원</small></th>' + ''.join(f'<td class="n{flc(x)}">{fl(x)}</td>' for x in v) + f'<td class="rs">{E(r)}</td></tr>' for n, v, r in FLOW)
        + '</tbody></table></div><p class="note">결제일 기준 상장주식 순매수 · 한국거래소 매매일 기준으로는 11월 코스피 외국인 11조6,647억원 순매도</p>')

EVENTS = [("한국", "11/6", "코스피 급락", "5,059.69(△6.02%), 미 반도체주 폭락 여파", "안전자산 선호에 국고 3년물 6개월래 최저"),
          ("미국", "11/10 22:30", "10월 소비자물가(CPI)", "전월비 0.4%·근원 0.3%, 예상 상회", "연준 12월 인상 기대 강화, 미 증시 하락·국채금리 상승"),
          ("미국", "11/20(현지)", "나스닥 급락", "△5.28%, 엔비디아 △14%, 연간 상승분 반납", "11/23 코스피 △3.3%, BTC 6만달러 붕괴"),
          ("한국", "11/26", "금통위 기준금리", "3.00→3.25%(+25bp), 올해 성장률 전망 3.9%", "한미 금리차 0.75%p로 축소"),
          ("국제", "11/30(현지)", "유가 월간 마감", "WTI 82.40달러, 월간 △20.9%(6년 8개월래 최대)", "미 11월 물가 휘발유 △8.6%로 상승세 둔화")]
ev = ''
i = 0
while i < len(EVENTS):
    c = EVENTS[i][0]; n = 1
    while i + n < len(EVENTS) and EVENTS[i + n][0] == c: n += 1
    for j in range(n):
        _, dt, nm, res, imp = EVENTS[i + j]
        head = f'<th scope="row" rowspan="{n}">{c}</th>' if j == 0 else ''
        ev += f'<tr>{head}<td class="dt">{dt}</td><td class="ev">{E(nm)}</td><td>{E(res)}</td><td>{E(imp)}</td></tr>'
    i += n

# ---- 지표 흐름과 주요 사건 (일별 종가, 기사 근거) ----
KD = [("10/30",5730.74),("11/2",5859.08),("11/3",5648.79),("11/4",5683.80),("11/5",5383.80),("11/6",5059.69),("11/9",5018.85),("11/10",5239.13),("11/11",5375.36),("11/12",5342.73),("11/13",5290.53),("11/16",5100.50),("11/17",4968.48),("11/18",5067.44),("11/19",5137.89),("11/20",4869.96),("11/23",4708.54),("11/24",5006.03),("11/25",4697.51),("11/26",4711.21),("11/27",4915.68),("11/30",5221.17)]
SD = [("10/30",7580.07),("11/2",7541.40),("11/3",7568.92),("11/4",7688.62),("11/5",7353.73),("11/6",7376.86),("11/9",7549.94),("11/10",7520.93),("11/11",7619.38),("11/12",7592.40),("11/13",7561.67),("11/16",7416.59),("11/17",7340.53),("11/18",7323.63),("11/19",7175.83),("11/20",6910.39),("11/23",7237.17),("11/24",7201.09),("11/25",7182.78),("11/27",7297.49),("11/30",7344.73)]
WD = [("10/30",104.12),("11/2",96.46),("11/3",96.09),("11/4",88.12),("11/5",90.52),("11/6",90.83),("11/9",86.85),("11/10",86.04),("11/11",86.53),("11/12",88.74),("11/13",88.56),("11/16",85.72),("11/17",86.01),("11/18",83.26),("11/19",83.21),("11/20",83.98),("11/23",80.17),("11/24",82.05),("11/25",83.68),("11/27",83.08),("11/30",82.40)]
GD = [("10/30",3898.90),("11/2",3969.60),("11/3",3940.40),("11/4",4073.00),("11/5",4113.50),("11/6",4074.90),("11/9",4114.50),("11/10",4030.20),("11/11",4000.50),("11/12",3885.30),("11/13",3886.30),("11/16",3853.00),("11/17",3864.20),("11/18",3741.90),("11/19",3685.50),("11/20",3515.40),("11/23",3651.40),("11/24",3561.90),("11/25",3535.80),("11/27",3639.60),("11/30",3665.80)]
BD_ = [("10/31",77434.75),("11/1",78248.45),("11/2",76677.30),("11/3",77345.05),("11/4",80405.29),("11/5",75942.13),("11/6",75746.93),("11/7",75747.58),("11/8",74584.65),("11/9",75223.15),("11/10",73720.12),("11/11",73964.47),("11/12",71342.97),("11/13",68249.27),("11/14",64128.05),("11/15",65305.06),("11/16",64855.84),("11/17",64893.95),("11/18",62987.27),("11/19",61901.82),("11/20",58798.98),("11/21",60094.09),("11/22",61161.91),("11/23",61210.98),("11/24",59747.77),("11/25",60378.20),("11/26",60494.71),("11/27",59866.37),("11/28",59321.42),("11/29",59959.48),("11/30",59535.66)]
WK = ["10/30","11/6","11/13","11/20","11/27","11/30"]
WKT = list(zip(WK, ["전월말", "1주", "2주", "3주", "4주", "월말"]))   # 그래프 값 옆 시점 이름
def wk(series): return list(zip(WK, [series[2][1]] + series[2][2:]))   # [전월말, 주차별 금요일, 월말]
CH = [
 chartlib.chart("KOSPI", "pt", KD, [
  ("11/6","dn","11/4~6 △11.0%","미 중간선거 민주당 압승에 AI 데이터센터 지연 우려"),
  ("11/10","up","11/10 +4.4%","미 반도체지수 6% 반등, 이란 추가 공습 우려 완화로 유가 급락"),
  ("11/23","dn","11/20~23 △8.4%","미 AI주 투매로 나스닥 △5.28%, 국내 반도체주 동반 급락"),
  ("11/24","up","11/24 +6.3%","젠슨 황 엔비디아 복귀에 미 증시 급등, 5,000선 회복"),
  ("11/25","dn","11/25 △6.2%","미 AI주 약세에 삼성전자 △9.9%·SK하이닉스 △11%"),
  ("11/30","up","11/30 +6.2%","증안펀드 20조원 확대 추진에 미 기술주 급등 겹쳐")], dp=0, every=5, bar_label="전월말 대비 등락률", base='first', marks=WKT),
 chartlib.chart("S&P500", "pt, 현지 날짜", SD, [
  ("11/5","dn","11/5 △4.4%","중간선거 후 AI 데이터센터 규제 우려에 기술주 급락"),
  ("11/20","dn","11/20 △3.7%","AI 투자 수익성 우려에 AI주 투매, 고점 대비 10% 조정"),
  ("11/23","up","11/23 +4.7%","젠슨 황 복귀 발표에 엔비디아 +34%, 기술주 급반등")], dp=0, every=5, bar_label="전월말 대비 등락률", base='first', marks=WKT),
 chartlib.chart("국고채 10Y", "%, 주말 종가", wk(BD[1]), [
  ("11/13","up","11/13 4.001%","미 국채금리 급등 등 주요국 금리 상승, 외국인 선물 매도"),
  ("11/30","dn","11월 △16.7bp","나스닥 급락에 안전자산 선호, 한은 인상에도 금리 하락")], dp=3, every=1, bar_label="전월말 대비 변동폭", base='first', mode='bp', marks=WKT),
 chartlib.chart("미국채 10Y", "%, 주말 종가", wk(BD[4]), [
  ("11/13","up","11/13 5.15%","10월 CPI 예상 상회(전월비 0.4%)·연준 인사 빅스텝 발언"),
  ("11/20","dn","11/20 4.92% (주간 △23bp)","AI주 투매로 주식 급락, 안전자산인 국채로 자금 이동")], dp=2, every=1, bar_label="전월말 대비 변동폭", base='first', mode='bp', marks=WKT),
 chartlib.chart("원/달러", "원, 주말 종가", wk(FX[0]), [
  ("11/6","up","11/6 1,356.6원 (+22.3원)","미 중간선거 후 AI 규제 우려에 증시 급락, 위험회피 확산"),
  ("11/30","dn","11/30 1,324.8원","증안펀드 확대 기대에 증시 급반등, 위험선호 회복")], dp=1, every=1, bar_label="전월말 대비 변동폭", base='first', mode='won', marks=WKT),
 chartlib.chart("WTI", "$/bbl", WD, [
  ("11/4","dn","11/4 △8.3%","미·이란 종전 기대에 원유 공급 차질 우려 해소"),
  ("11/30","dn","11월 △20.9%","전쟁 중에도 중동 원유 수출 지속, 공급과잉 우려")], dp=1, every=5, bar_label="전월말 대비 등락률", base='first', marks=WKT),
 chartlib.chart("국제 금", "$/oz", GD, [
  ("11/20","dn","11/20 △4.6% (14개월래 최저)","10월 FOMC 의사록, 거의 모든 위원 추가 인상 지지"),
  ("11/30","dn","11월 △6.0%","연준 추가 인상 기대에 달러 강세, 금 매력 약화")], dp=0, every=5, bar_label="전월말 대비 등락률", base='first', marks=WKT),
 chartlib.chart("BTC", "$", BD_, [
  ("11/14","dn","11/14 △6.0%","연준 금리 인상 우려에 위험자산 매도 확산"),
  ("11/20","dn","11/20 6만달러 붕괴","미 AI주 투매·금리 인상 우려에 현물 ETF 대규모 유출"),
  ("11/30","dn","11월 △23.1%","연준 인상 우려·AI주 약세에 현물 ETF 62억달러 유출")], dp=0, every=7, bar_label="전월말 대비 등락률", base='first', marks=[("10/31", "전월말")] + WKT[1:])]
import macro
macsec = macro.month_cards()   # 월간: 기준금리·CPI 카드
flowsec = chartlib.section("sec-flow", "01", "주요 지표 추이", "", CH)

css = open('style2.css').read()
top3 = '<section class="t3" id="top3" aria-label="이번 달 핵심"><b>이번 달 핵심</b><ol>' + ''.join(f'<li>{E(x)}</li>' for x in TOP3()) + '</ol></section>'
ver = open('gh/version.txt').read().strip() if os.path.exists('gh/version.txt') else '0'
vc = ("<script>{const V='" + ver + "';try{fetch('version.txt?t='+Date.now(),{cache:'no-store'}).then(r=>r.ok?r.text():'').then(t=>{t=(t||'').trim();"
      "if(t&&t!==V&&new URLSearchParams(location.search).get('v')!==t)location.replace(location.pathname+'?v='+t+location.hash)}).catch(()=>{})}catch(e){}}</script>")
opts = ''.join(f'<option value="{m}"{" selected" if m == MONTH_ID else ""}>{E(l)}</option>' for m, l in MONTHS)

out = f'''<!DOCTYPE html><html lang="ko"><head>{vc}<meta charset="utf-8"><script>try{{if(sessionStorage.getItem('wbTheme')==='dark')document.documentElement.dataset.theme='dark'}}catch(e){{}}</script><meta name="viewport" id="vp" content="width=device-width,initial-scale=1">
<title>월간 경제 동향 · {MONTH_LABEL}</title>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Nanum+Myeongjo:wght@400;700;800&display=swap">
<style>{css}</style></head><body>
<header class="top"><div class="w bar"><span class="brand">{chartlib.per("월간")}</span><span class="mid"><select id="wkSel" aria-label="월 선택">{opts}</select></span><span class="acts"><button id="viewBtn" type="button">PC</button><button id="themeBtn" type="button">DARK</button></span></div>
<div class="w intro"><h1 class="tabs"><span class="tb on" aria-current="page">월간 경제 동향</span></h1><p class="ml">종가 기준 · 변동은 전월말(10/30, BTC는 10/31) 종가 대비</p></div></header>
<nav class="nv"><div class="w"><a href="#top3">핵심 요약</a><a href="#sec-flow">주요 지표</a><a href="#sec-macro">거시</a><a href="#sec-schedule">일정</a></div></nav>
<main class="w">
{top3}
<section id="kpi" class="kg">{kpi}</section>
<p class="basis">11/30(월) 종가 기준(미국은 현지 날짜) · 주차 열은 그 주 금요일 종가 · 전년말은 국내 25/12/30, 미국 25/12/31</p>
{flowsec}
{macsec}
<section class="card" id="sec-schedule"><header class="sh"><span class="sn">03</span><h2>주요 일정·이벤트<span class="hu">(한국시간 기준)</span></h2></header>
<div class="tw"><table class="s ev"><colgroup><col style="width:64px"><col style="width:104px"><col style="width:170px"><col><col></colgroup><thead><tr><th class="c0">국가</th><th>일시</th><th>내용</th><th>결과</th><th>영향</th></tr></thead><tbody>{ev}</tbody></table></div></section>
</main>
<footer class="w">출처: Yahoo Finance(주가지수·원자재·BTC) · 금융투자협회(국고채) · 서울외환시장(원/달러 15:30 종가) · 미 재무부(미국채) · 한국은행 · 연준 · 국가데이터처 · 미 노동통계국 · 주요 언론 보도<br>국고채 10/30 값과 30Y 11/27 값은 발표된 월간·일간 변동폭으로 역산 · 증감 표기: 증가(+)는 빨간색, 감소(△)는 파란색</footer>
'''
# 주간 화면의 공통 스크립트(nav 높이·테마·PC 보기)를 그대로 가져옴
wk = open('index.html').read()
scripts = re.findall(r'<script>\{const n=document\.querySelector\(\'\.(?:nv|stk)\'\).*?</script>|<script>\{const r=document\.documentElement,b=document\.getElementById\(\'themeBtn\'\).*?</script>|<script>\{const v=document\.getElementById\(\'vp\'\).*?</script>', wk, flags=re.S)
sel = ("<script>{const s=document.getElementById('wkSel');s.addEventListener('change',()=>{const m=s.value;"
       "location.href=m==='" + MONTHS[0][0] + "'?'monthly.html':'months/'+m+'/index.html'})}</script>")
out += ''.join(scripts) + sel + '</body></html>'
from news_add import restack
out = restack(out)   # 제목 탭을 바로가기 줄과 함께 상단 고정 (주간과 동일)
# 모바일 카드 보기용 칸 이름(data-l): 주간 post.py와 같은 방식
from bs4 import BeautifulSoup
soup = BeautifulSoup(out, 'html.parser')
for tb in soup.select('table'):
    hs = []
    for th in tb.select('thead th'):
        sp = th.find('span'); main = (th.find(string=True, recursive=False) or '').strip()
        lab = th.get_text(' ', strip=True) if th.find('br') else (f"{main}({sp.get_text()})" if sp and sp.get_text() else main)
        hs.append(lab or th.get_text(' ', strip=True))
    for tr in tb.select('tbody tr'):
        cells = tr.find_all(['th', 'td'], recursive=False); off = len(hs) - len(cells)
        for i, c in enumerate(cells):
            if c.name == 'td': c['data-l'] = hs[i + off] if 0 <= i + off < len(hs) else ''
open('monthly.html', 'w').write(str(soup))
print('monthly.html', len(scripts), 'scripts')
