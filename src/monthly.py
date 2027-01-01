# 월간 경제 동향 페이지 생성 (monthly.html)
# 주간 화면과 같은 디자인(style2.css)을 쓰고, 열은 전년말·전월말·그달 주차별 금요일·월말 종가
import html, os, re
import chartlib
from decimal import Decimal, ROUND_HALF_UP
E = html.escape
D = None

MONTH_ID = '2026-12'
MONTH_LABEL = '26년 12월'
MONTHS = [('2026-12', '26년 12월 (진행 중)'), ('2026-11', '26년 11월')]   # 선택 상자 목록 (최신이 위)
FINAL = False                # 이 달 화면이 확정본인지 (달이 끝나 핵심 3줄을 쓴 뒤 True)
DEFAULT_MONTH = '2026-12'    # '월간' 탭을 열면 기본으로 보여 줄 달 = 진행 중인 달(없으면 가장 최근 확정된 달) — 사용자 지정 26/12/24
ASOF = '12/30'   # 달 진행 중: 가장 최근 반영 거래일 (BTC는 BTC_ASOF)
BTC_ASOF = '12/31'   # 드롭다운 목록 (최신이 위)

COLS = [("전년말", "25/12/30", "p"), ("전월말", "11/30", "a"),
        ("12/4", "1주", ""), ("12/11", "2주", ""), ("12/18", "3주", ""), ("12/24", "4주", ""), ("12/31", "월말", "")]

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

def last(v): return [x for x in v if x is not None][-1]   # 달 진행 중: 아직 없는 열(None)은 건너뜀
def chg(kind, v):
    a, b = v[1], last(v)
    if kind == 'pct': return sgn((b / a - 1) * 100, 1, '%')
    if kind == 'bp': return sgn((b - a) * 100, 1, 'bp')
    if kind == 'won': return sgn(b - a, 1, '원')

# ---- 데이터: [전년말, 전월말(11/30), 12/4, 12/11, 12/18, 12/24, 월말] — 아직 없는 열은 D(None) ----
EQ = [("KOSPI", "Yahoo Finance", [4214.17, 5221.17, 5241.55, 5064.32, 5150.48, 5246.43, D], 1,
       "WSJ 오픈AI 매출 정체 보도 등 AI 수익성 우려에 12/4·12/11 5%대 급락"),
      ("KOSDAQ", "Yahoo Finance", [925.47, 736.55, 711.39, 707.88, 746.92, 737.23, D], 1,
       "12/15 유가 하락에 물가 부담 완화, 보안주·2차전지 강세"),
      ("S&P500", "Yahoo Finance", [6845.50, 7344.73, 7297.07, 7066.17, 7301.33, 7430.93, D], 1,
       "연준 인상·AI 자금조달 우려에 하락 후 마이크론-애플 공급계약에 반등"),
      ("NASDAQ", "Yahoo Finance", [23241.99, 24479.21, 24186.78, 23587.96, 24888.18, 25187.15, D], 1,
       "12/17 마이크론-애플 공급계약에 반도체주 급반등")]
BD = [("국고채 3Y", "한국은행", [2.952, 3.674, 3.741, 3.555, 3.543, 3.456, D], 3,
       "12/9 한은 단순매입·증시 급락에 안전자산 선호"),
      ("국고채 10Y", "한국은행", [3.385, 3.841, 3.929, 3.642, 3.677, 3.642, D], 3,
       "한은 단순매입에 10년물 중심 매수, 12/17~18 미 금리·유가 상승에 반등"),
      ("국고채 30Y", "한국은행", [3.257, 3.887, 4.023, 3.801, 3.886, 3.853, D], 3,
       "주요국 장기금리 하락 후 미 장기금리 상승에 되돌림"),
      ("미국채 3Y", "미 재무부", [3.55, 4.74, 4.81, 4.72, 4.82, 4.85, D], 2,
       "11월 근원 PPI 예상 상회로 추가 긴축 우려"),
      ("미국채 10Y", "미 재무부", [4.18, 4.93, 5.01, 4.88, 4.98, 5.04, D], 2,
       "근원 CPI 둔화로 하락 후 근원 PPI 예상 상회로 반등")]
FX = [("원/달러", "한국은행", [1439.0, 1324.8, 1322.7, 1327.7, 1338.1, 1335.4, D], 1,
       "연준 추가 인상 전망에 강달러, 외국인 주식 매도"),
      ("WTI", "Yahoo Finance", [57.42, 82.40, 83.15, 77.20, 81.25, 80.93, D], 1,
       "호르무즈 유조선 피격에 급등 후 이스라엘 정권 교체로 긴장 완화"),
      ("국제 금", "Yahoo Finance", [4341.10, 3665.80, 3783.30, 3743.70, 3677.90, 3646.70, D], 1,
       "12/9까지 오른 뒤 연준 추가 인상 전망·강달러에 상승폭 반납")]
CR = [("BTC", "Yahoo Finance", [87508.83, 59535.66, 45358.29, 46930.45, 45702.83, 49187.50, D], 0,
       "NSA 양자내성암호 전환 권고에 암호 해독 공포, 12/3~4 급락")]

core_rows = [row(*EQ[0][:4], chg('pct', EQ[0][2]), EQ[0][4]), row(*EQ[2][:4], chg('pct', EQ[2][2]), EQ[2][4]),
             row(*BD[1][:4], chg('bp', BD[1][2]), BD[1][4]), row(*BD[4][:4], chg('bp', BD[4][2]), BD[4][4]),
             row(*FX[0][:4], chg('won', FX[0][2]), FX[0][4]), row(*FX[1][:4], chg('pct', FX[1][2]), FX[1][4]),
             row(*FX[2][:4], chg('pct', FX[2][2]), FX[2][4]), row(*CR[0][:4], chg('pct', CR[0][2]), CR[0][4])]
# ---- 맨 위 '이번 달 핵심' 3줄: 숫자는 표 데이터에서 계산 ----
_g = lambda rows, name: next(r for r in rows if r[0] == name)[2]
# 달 진행 중에도 매일 갱신: 그날까지 가장 중요한 3가지로 교체, 월말 최종 업데이트 때 확정 (사용자 지정 26/12/27)
TOP3 = lambda: [
    f"오픈AI 매출 정체 등 AI 수익성 우려에 12/4·12/11 5%대 급락 후 반등, KOSPI {chg('pct', _g(EQ, 'KOSPI'))}",
    f"연준 인상(4.25%)·근원 PCE 3년래 최고에 미국채 10Y {chg('bp', _g(BD, '미국채 10Y'))}, 한은 단순매입에 국고채 10Y {chg('bp', _g(BD, '국고채 10Y'))}",
    f"NSA 양자내성암호 권고에 BTC 12/3~4 △22.9%(월간 {chg('pct', _g(CR, 'BTC'))}), 서울 아파트값 부동산원·KB 모두 하락 전환"]
_TOP3_NOV = lambda: [
    f"미 중간선거 후 AI 규제 우려·AI주 투매에 KOSPI {chg('pct', _g(EQ, 'KOSPI'))}, S&P500 {chg('pct', _g(EQ, 'S&P500'))}",
    f"나스닥 급락에 안전자산 선호, 한은 인상에도 국고채 10Y {chg('bp', _g(BD, '국고채 10Y'))}",
    f"미·이란 종전 기대에 WTI {chg('pct', _g(FX, 'WTI'))}, 금리 인상 우려에 BTC {chg('pct', _g(CR, 'BTC'))}"]
MSUM = ''  # 달 진행 중
_MSUM_NOV = '코스피는 미 중간선거 후 AI 규제 우려와 외국인 매도로 △8.9%. 국고채는 한은 인상에도 위험회피로 하락했고, WTI는 종전 기대에 약 21% 급락, BTC도 △23.1%.'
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
_d = lambda v: COLS[max(i for i, x in enumerate(v) if x is not None)][0]   # 카드 날짜 = 마지막으로 채워진 열
for lab, r, kind, dp, suf in KPI:
    v = r[2]; t = chg(kind, v); cls = ' kdn' if t.startswith('△') else (' kup' if t.startswith('+') else '')
    kpi += (f'<div class="k{cls}"><div class="kt">{E(lab)}<span>{_d(v)}</span></div><div class="kv">{f(last(v), dp)}{suf}</div>'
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

EVENTS = [("한국", "12/4", "코스피 급락", "5,241.55(△5.01%), WSJ 오픈AI 매출 정체 보도", "외국인 매도에 양 시장 매도 사이드카 발동"),
          ("미국", "12/2(현지)", "NSA 양자내성암호 전환 권고", "양자컴퓨터의 암호 해독 우려 확산", "BTC 12/3~4 △22.9%, 4만5천달러대로 급락"),
          ("미국", "12/10 04:00", "FOMC 기준금리", "4.00~4.25%(+25bp, 만장일치), 27년 2회 인상 시사", "추가 긴축 경계에 12/10 뉴욕증시 급락"),
          ("미국", "12/10 22:30", "11월 소비자물가(CPI)", "전년동월비 3.7%(예상 부합), 근원 2.9%", "근원 둔화에 미국채 10Y 4.88%로 하락(12/11)"),
          ("미국", "12/15 22:30", "11월 생산자물가(PPI)", "근원 +0.4%(예상 +0.2%), 전년동월비 5.7%", "근원 물가 부담에 뉴욕증시 하락"),
          ("미국", "12/21(현지)", "하원, 대중 반도체 수출통제법 가결", "331대 0, 상원 이어 통과해 대통령 서명만 남음", "12/22 KOSPI △2.2%, SK하이닉스 △5.2%"),
          ("일본", "12/18 12시경", "일본은행(BOJ) 기준금리", "1.25→1.50%(+25bp), 95년 이후 최고", "시장이 98% 선반영해 엔화·금리 영향 제한")]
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
KD = [("11/30",5221.17),("12/1",5284.58),("12/2",5348.86),("12/3",5518.27),("12/4",5241.55),("12/7",5223.94),("12/8",5328.41),("12/9",5260.88),("12/10",5351.09),("12/11",5064.32),("12/14",5131.24),("12/15",5010.04),("12/16",5039.69),("12/17",5153.66),("12/18",5150.48),("12/21",5290.34),("12/22",5173.41),("12/23",5223.44),("12/24",5246.43),("12/28",5139.09),("12/29",5238.44),("12/30",5177.80)]
SD = [("11/30",7344.73),("12/1",7404.20),("12/2",7401.26),("12/3",7405.98),("12/4",7297.07),("12/7",7222.54),("12/8",7257.08),("12/9",7258.07),("12/10",7046.57),("12/11",7066.17),("12/14",6984.58),("12/15",6893.46),("12/16",6974.08),("12/17",7196.60),("12/18",7301.33),("12/21",7349.16),("12/22",7318.07),("12/23",7378.44),("12/24",7430.93),("12/28",7418.97),("12/29",7393.40),("12/30",7331.44),("12/31",7265.61)]
WD = [("11/30",82.40),("12/1",86.41),("12/2",86.99),("12/3",84.36),("12/4",83.15),("12/7",81.59),("12/8",82.29),("12/9",82.01),("12/10",81.91),("12/11",77.20),("12/14",77.52),("12/15",76.08),("12/16",78.34),("12/17",81.51),("12/18",81.25),("12/21",81.67),("12/22",84.34),("12/23",81.29),("12/24",80.93),("12/28",79.89),("12/29",78.93),("12/30",76.36),("12/31",80.87)]
GD = [("11/30",3665.80),("12/1",3627.70),("12/2",3679.50),("12/3",3770.90),("12/4",3783.30),("12/7",3784.80),("12/8",3797.10),("12/9",3801.80),("12/10",3745.80),("12/11",3743.70),("12/14",3689.60),("12/15",3738.10),("12/16",3638.80),("12/17",3734.60),("12/18",3677.90),("12/21",3635.90),("12/22",3607.30),("12/23",3618.60),("12/24",3646.70),("12/28",3603.10),("12/29",3564.20),("12/30",3533.60),("12/31",3596.70)]
BD_ = [("11/30",59535.66),("12/1",59621.58),("12/2",58867.99),("12/3",52760.89),("12/4",45358.29),("12/5",43018.34),("12/6",46408.95),("12/7",47403.43),("12/8",47297.52),("12/9",50420.13),("12/10",46876.63),("12/11",46930.45),("12/12",47602.06),("12/13",47585.77),("12/14",45696.64),("12/15",44234.39),("12/16",43988.54),("12/17",44772.54),("12/18",45702.83),("12/19",47046.84),("12/20",46406.33),("12/21",44984.32),("12/22",47983.52),("12/23",46998.79),("12/24",49187.50),("12/25",49856.13),("12/26",49297.64),("12/27",49236.99),("12/28",48965.03),("12/29",48033.1),("12/30",49938.2),("12/31",49322.44)]
WK = ["11/30","12/4","12/11","12/18","12/24"]   # 달 진행 중: 지나간 주만
WKT = list(zip(WK, ["전월말", "1주", "2주", "3주", "4주"]))   # 그래프 값 옆 시점 이름
def wk(series): return list(zip(WK, [series[2][1]] + series[2][2:]))   # [전월말, 주차별 마지막 거래일, …]
CH = [
 chartlib.chart("KOSPI", "pt", KD, [
  ("12/3","up","12/3 5,518.27 (+3.2%)","미 에너지 인프라 법안에 전력기기·반도체 강세"),
  ("12/4","dn","12/4 △5.0%","WSJ 오픈AI 매출 정체 보도에 AI 수익성 우려"),
  ("12/11","dn","12/11 △5.4%","엔비디아 공시 지연·오픈AI 매출 부진 등 AI 악재"),
  ("12/17","up","12/17 +2.3%","마이크론-애플 공급계약에 미 반도체주 급반등")], dp=0, every=3, bar_label="전월말 대비 등락률", base='first', marks=WKT),
 chartlib.chart("S&P500", "pt, 현지 날짜", SD, [
  ("12/10","dn","12/10 △2.9%","연준 인상(12/9)·AI 인프라 자금조달 우려"),
  ("12/17","up","12/17 +3.2%","마이크론-애플 공급계약·대중 반도체 수출 기대")], dp=0, every=3, bar_label="전월말 대비 등락률", base='first', marks=WKT),
 chartlib.chart("국고채 10Y", "%, 주말 종가", wk(BD[1]), [
  ("12/11","dn","12/11 3.642% (주간 △28.7bp)","한은 국고채 단순매입에 10년물 중심 매수"),
  ("12/18","up","12/18 3.677%","미 장기금리 5% 근접·국제유가 반등")], dp=3, every=1, bar_label="전월말 대비 변동폭", base='first', mode='bp', marks=WKT),
 chartlib.chart("미국채 10Y", "%, 주말 종가", wk(BD[4]), [
  ("12/11","dn","12/11 4.88% (주간 △13bp)","FOMC 후 11월 근원 CPI 둔화(전월비 0.2%)"),
  ("12/18","up","12/18 4.98% (주간 +10bp)","11월 근원 PPI 예상 상회로 추가 긴축 우려"),
  ("12/24","up","12/24 5.04% (주간 +6bp)","근원 PCE 3년래 최고에 연준 추가 인상 우려")], dp=2, every=1, bar_label="전월말 대비 변동폭", base='first', mode='bp', marks=WKT),
 chartlib.chart("원/달러", "원, 주말 종가", wk(FX[0]), [
  ("12/18","up","12/18 1,338.1원 (전월말 대비 +13.3원)","연준 추가 인상 전망에 강달러, 외국인 주식 매도")], dp=1, every=1, bar_label="전월말 대비 변동폭", base='first', mode='won', marks=WKT),
 chartlib.chart("WTI", "$/bbl", WD, [
  ("12/1","up","12/1 +4.9%","호르무즈 해협 유조선 기뢰 피격에 공급 차질 우려"),
  ("12/11","dn","12/11 △5.7%","이스라엘 정권 교체·미 하원 대이란 결의로 긴장 완화"),
  ("12/30","dn","12/30 △3.3%","미 원유 재고 500만배럴 급증에 공급과잉 우려"),
  ("12/31","up","12/31 +5.9%","미 이란 재공습 검토 보도에 공급 차질 우려 재부각")], dp=1, every=3, bar_label="전월말 대비 등락률", base='first', marks=WKT),
 chartlib.chart("국제 금", "$/oz", GD, [
  ("12/16","dn","12/16 △2.7%","연준 추가 인상 전망·강달러"),
  ("12/30","dn","12/30 3,534 (월중 최저)","연준 의사록서 추가 인상 지지 확인, 달러 강세")], dp=0, every=3, bar_label="전월말 대비 등락률", base='first', marks=WKT),
 chartlib.chart("BTC", "$", BD_, [
  ("12/4","dn","12/3~4 △22.9%","NSA 양자내성암호 전환 권고에 암호 해독 공포"),
  ("12/21","dn","12/21 전월말 대비 △24.4%","현물 ETF 유출 지속·이란발 긴장에 위험회피"),
  ("12/22","up","12/22 +6.7%","앤트로픽 양자내성 암호 연구 공개에 양자 해독 우려 완화")], dp=0, every=4, bar_label="전월말 대비 등락률", base='first', marks=WKT)]
import macro
macsec = macro.month_cards()   # 월간: 기준금리·CPI 카드
flowsec = chartlib.section("sec-flow", "01", "주요 지표 추이", "", CH)
import realestate
resec = realestate.weekly_section("03", MONTH_ID, ev_sale=[("12/14", "dn", "12/14 △0.10%", "강남3구 하락 확대·매수심리 둔화, 3년 8개월 만에 최대 낙폭")],
                                  kb_ev_sale=[("12/14", "dn", "12/14 △0.02% (97주 만에 하락)", "세제 개정안 통과·기준금리 인상 부담에 송파·강남 하락")],
                                  note_extra=" · 12/28 기준분은 KB 발표 후 함께 반영")

css = open('style2.css').read()
_t3 = TOP3()   # 진행 중에도 그날까지 가장 중요한 3가지를 보여 줌
top3 = '<section class="t3" id="top3" aria-label="이번 달 핵심"><b>이번 달 핵심</b><ol>' + ''.join(f'<li>{E(x)}</li>' for x in _t3) + '</ol></section>'
TOPA = '#top3'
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
<div class="w intro"><h1 class="tabs"><span class="tb on" aria-current="page">월간 경제 동향</span></h1><p class="ml">종가 기준 · 변동은 전월말(11/30) 종가 대비</p></div></header>
<nav class="nv"><div class="w"><a href="{TOPA}">핵심 요약</a><a href="#sec-flow">주요 지표</a><a href="#sec-macro">거시</a><a href="#sec-realestate">부동산</a><a href="#sec-schedule">일정</a></div></nav>
<main class="w">
{top3}
<section id="kpi" class="kg">{kpi}</section>
<p class="basis">일별 그래프는 국내 {ASOF}(수), 미국 12/31(현지) 종가까지 반영(BTC는 {BTC_ASOF}, 12/28은 NimbusCalc, 12/29·30은 CoinGlass, 12/31은 Yahoo 일별 종가) · 표·카드는 4주 마지막 거래일(12/24) 기준 · '이번 달 핵심' 포함 달이 끝날 때까지 매일 갱신</p>
{flowsec}
{macsec}
{resec}
<section class="card" id="sec-schedule"><header class="sh"><span class="sn">04</span><h2>주요 일정·이벤트<span class="hu">(한국시간 기준)</span></h2></header>
<div class="tw"><table class="s ev"><colgroup><col style="width:64px"><col style="width:104px"><col style="width:170px"><col><col></colgroup><thead><tr><th class="c0">국가</th><th>일시</th><th>내용</th><th>결과</th><th>영향</th></tr></thead><tbody>{ev}</tbody></table></div></section>
</main>
<footer class="w">출처: Yahoo Finance(주가지수·원자재·BTC) · 한국은행(국고채·원/달러 15:30 종가·기준금리) · 미 재무부(미국채) · 연준 · 국가데이터처 · 미 노동통계국 · 주요 언론 보도<br>증감 표기: 증가(+)는 빨간색, 감소(△)는 파란색</footer>
'''
# 주간 화면의 공통 스크립트(nav 높이·테마·PC 보기)를 그대로 가져옴
wk = open('index.html').read()
scripts = re.findall(r'<script>\{const n=document\.querySelector\(\'\.(?:nv|stk)\'\).*?</script>|<script>\{const r=document\.documentElement,b=document\.getElementById\(\'themeBtn\'\).*?</script>|<script>\{const v=document\.getElementById\(\'vp\'\).*?</script>', wk, flags=re.S)
sel = ("<script>{const s=document.getElementById('wkSel');s.addEventListener('change',()=>{const m=s.value;"
       "location.href=m==='" + DEFAULT_MONTH + "'?'monthly.html':'months/'+m+'/index.html'})}</script>")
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
