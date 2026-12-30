# 연간 경제 동향 페이지 생성 (annual.html) — 주간·월간과 같은 디자인
import html, os, re
from decimal import Decimal, ROUND_HALF_UP
import chartlib
E = html.escape

YEAR_ID = '2026'
YEAR_LABEL = '26년'
YEARS = [('2026', '26년 (진행 중)')]   # 연도 선택 목록 (최신이 위)
ASOF = '12/30'
COLS = [("전년말", "25년", "p"), ("3월말", "", ""), ("6월말", "", ""), ("9월말", "", ""), ("10월말", "", ""), ("11월말", "", ""), (ASOF, "현재", "")]

def rnd(x, dp): return float(Decimal(str(x)).quantize(Decimal(1).scaleb(-dp), rounding=ROUND_HALF_UP))
def f(v, dp): return '—' if v is None else f"{rnd(v, dp):,.{dp}f}"
def sgn(x, dp, unit=''):
    s = f"{rnd(abs(x), dp):,.{dp}f}{unit}"
    return ('△' + s) if x < 0 else ('+' + s if x > 0 else s)

# 월말 종가: [25년말, 1월 … 11월, 12/18]
M = ['전년말', '1월', '2월', '3월', '4월', '5월', '6월', '7월', '8월', '9월', '10월', '11월', ASOF]
LAST = {'BTC': '12/29', '미국채 3Y': '12/29', '미국채 10Y': '12/29'}   # 현재 값이 ASOF보다 이른 지표의 실제 기준일
LB = lambda k: LAST.get(k, ASOF)
S = {
 "KOSPI":   ("Yahoo Finance", 1, 'pct', [4214.17, 5224.36, 6244.13, 5052.46, 6598.87, 8476.15, 8476.48, 6595.45, 6820.02, 6838.04, 5730.74, 5221.17, 5177.80]),
 "S&P500":  ("Yahoo Finance", 1, 'pct', [6845.50, 6939.03, 6878.88, 6528.52, 7209.01, 7580.06, 7499.36, 7489.72, 7686.14, 7651.54, 7580.07, 7344.73, 7331.44]),
 "국고채 10Y": ("금융투자협회", 3, 'bp', [3.385, 3.607, 3.446, 3.879, 3.923, 4.068, 4.091, 4.261, 4.313, 4.407, 4.008, 3.841, 3.681]),
 "미국채 3Y": ("미 재무부", 2, 'bp', [3.55, 3.60, 3.39, 3.81, 3.91, 4.06, 4.15, 4.34, 4.40, 5.00, 4.65, 4.74, 4.86]),
 "미국채 10Y": ("미 재무부", 2, 'bp', [4.18, 4.26, 3.97, 4.30, 4.40, 4.45, 4.44, 4.75, 4.75, 5.29, 4.94, 4.93, 5.07]),
 "원/달러":  ("서울외환시장", 1, 'won', [1439.0, 1439.5, 1439.7, 1530.1, 1483.3, 1507.9, 1549.4, 1424.0, 1368.6, 1352.8, 1334.3, 1324.8, 1333.0]),
 "WTI":     ("Yahoo Finance·NYMEX", 1, 'pct', [57.42, 65.21, 67.02, 101.38, 105.07, 87.36, 69.50, 84.67, 85.76, 90.42, 104.12, 82.40, 76.36]),
 "국제 금":  ("Yahoo Finance", 1, 'pct', [4341.10, 4745.10, 5247.90, 4647.60, 4629.60, 4593.00, 4038.50, 4107.00, 4481.50, 4186.70, 3898.90, 3665.80, 3533.60]),
 "BTC":     ("Yahoo Finance", 0, 'pct', [87508.83, 78621.12, 66995.86, 68233.31, 76304.32, 73579.69, 58558.86, 62813.75, 78548.63, 83553.85, 77434.75, 59535.66, 48120.09]),
}
PICK = [0, 3, 6, 9, 10, 11, 12]   # 표에 보일 열
REASON = {
 "KOSPI": "상반기 AI 반도체 랠리로 9,385까지 오른 뒤 7월 폭락, 11월 AI 규제 우려로 추가 하락",
 "S&P500": "10/6 사상 최고 후 11월 AI 투자 우려로 10% 조정, 전년말 대비로는 상승",
 "국고채 10Y": "이란 전쟁발 물가 압력과 한은 연속 인상에 9월 말 4.41%까지 상승",
 "미국채 3Y": "연준이 9월·12월 두 차례 인상하며 단기 금리 상승",
 "미국채 10Y": "유가발 물가 불안·연준 인상에 9월 말 5.29%까지 상승",
 "원/달러": "이란 전쟁 고유가에 6월 말 1,549원까지 오른 뒤 7월 달러 공급 확대로 급락",
 "WTI": "이란 전쟁으로 3~4월·10월 100달러 넘었다가 11월 종전 기대에 급락",
 "국제 금": "1/29 사상 최고 후 연준 인상·달러 강세에 하락 전환",
 "BTC": "9월 이후 바이낸스 해킹·현물 ETF 유출·금리 인상 우려로 급락",
}

def chg(kind, v):
    a, b = v[0], v[-1]
    if kind == 'won': return sgn(b - a, 1, '원')
    return sgn((b / a - 1) * 100, 1, '%') if kind == 'pct' else sgn((b - a) * 100, 1, 'bp')

rows = ''
for name, (src, dp, kind, v) in S.items():
    c = chg(kind, v); cl = ' dn' if c.startswith('△') else (' up' if c.startswith('+') else '')
    tds = ''.join(f'<td class="n {COLS[j][2] or "t"}">{f(v[i], dp)}</td>' for j, i in enumerate(PICK))
    rows += f'<tr><th scope="row">{E(name)}<small>{E(src)}</small></th>{tds}<td class="n chg{cl}">{E(c)}</td><td class="rs">{E(REASON[name])}</td></tr>'
table = ('<div class="tw"><table class="ts"><colgroup><col class="w0">' + '<col class="wn">' * 7 + '<col class="wc"><col class="wr"></colgroup><thead><tr><th class="c0">지표</th>'
         + ''.join(f'<th class="{k or "t"}">{d}<span>{w}</span></th>' for d, w, k in COLS)
         + '<th>전년말<br>대비</th><th class="rh">한 해 흐름</th></tr></thead><tbody>' + rows + '</tbody></table></div>')

def spark(vals):
    lo, hi = min(vals), max(vals); r = (hi - lo) or 1; n = len(vals)
    return '<svg viewBox="0 0 60 24" aria-hidden="true"><polyline points="' + ' '.join(f'{2+56*i/(n-1):.1f},{22-20*(x-lo)/r:.1f}' for i, x in enumerate(vals)) + '"/></svg>'
kpi = ''
for lab, dp, suf in (("KOSPI", 1, ''), ("S&P500", 1, ''), ("국고채 10Y", 3, '%'), ("미국채 10Y", 2, '%'), ("원/달러", 1, ''), ("WTI", 1, '')):
    src, _, kind, v = S[lab]; t = chg(kind, v); cl = ' kdn' if t.startswith('△') else (' kup' if t.startswith('+') else '')
    kpi += f'<div class="k{cl}"><div class="kt">{E(lab)}<span>{LB(lab)}</span></div><div class="kv">{f(v[-1], dp)}{suf}</div><div class="kb"><b>{t}</b><i>전년말 대비</i>{spark(v)}</div></div>'

P = lambda k: list(zip(M[:-1] + [LB(k)], S[k][3]))
MK = lambda k: [(m, m) for m in M[:-1] + [LB(k)]]
QM = ['전년말', '3월', '6월', '9월', ASOF]
MM = [(m, m) for m in M]   # 전년말·1~12월 모든 시점 값과 시점 이름
CH = [
 chartlib.chart("KOSPI", "pt", P("KOSPI"), [
  ("3월", "dn", "3월 △19.1%", "미·이스라엘의 이란 공격으로 전쟁 발발, 유가 급등"),
  ("5월", "up", "5/26 첫 8,000", "AI 반도체 랠리, 5월 KRX 반도체지수 +31%"),
  ("6월", "up", "6/19 장중 최고 9,385", "미 반도체지수 6% 급등, 상반기 코스피 +101%"),
  ("7월", "dn", "7월 △22.2%", "중국 CXMT 상장 흥행에 반도체 투매, 이틀 연속 서킷브레이커"),
  ("11월", "dn", "11월 △8.9%", "중간선거 후 AI 규제 우려, 외국인 순매도 확대")], dp=0, every=1, bar_label="전월말 대비 등락률", marks=MM),
 chartlib.chart("S&P500", "pt", P("S&P500"), [
  ("3월", "dn", "3월 △5.1%", "이란 전쟁 발발에 유가 급등, 인플레이션 우려 확산"),
  ("10월", "up", "10/6 최고 7,819", "AI주 강세와 국채금리 하락에 사상 최고"),
  ("11월", "dn", "11월 고점 대비 △10%", "AI 투자 수익성 우려에 중간선거 후 규제 우려 겹쳐")], dp=0, every=1, bar_label="전월말 대비 등락률", marks=MM),
 chartlib.chart("국고채 10Y", "%", P("국고채 10Y"), [
  ("3월", "up", "3월 +43.3bp", "이란 전쟁 유가 급등에 물가 우려, 금리 인상 기대 확산"),
  ("9월", "up", "9월 말 4.41%", "미·이란 충돌 재확대로 유가 급등, 미국채 10Y 5% 돌파"),
  ("10월", "dn", "10월 △39.9bp", "유가 100달러 하회, WGBI 편입 자금 등 외국인 매수 확대")], dp=3, every=1, bar_label="전월말 대비 변동폭", mode='bp', marks=MM),
 chartlib.chart("미국채 10Y", "%", P("미국채 10Y"), [
  ("2월", "dn", "2월 △29.0bp", "고용·소비 지표 부진에 연준 인하 기대 확산"),
  ("9월", "up", "9월 +54.0bp", "유가발 물가 급등에 3년 2개월 만에 연준 인상"),
  (LB("미국채 10Y"), "up", "12/9 연준 추가 인상", "물가 여전히 높아 긴축 지속")], dp=2, every=1, bar_label="전월말 대비 변동폭", mode='bp', marks=MK("미국채 10Y")),
 chartlib.chart("원/달러", "원", P("원/달러"), [
  ("3월", "up", "3월 +90.4원", "이란 전쟁 고유가·달러 강세에 1,530원, 17년 만에 최고"),
  ("6월", "up", "6월 말 1,549.4원", "외국인 주식 순매도와 엔화 약세에 1,550원 육박"),
  ("7월", "dn", "7월 △125.4원", "SK하이닉스 ADR 달러 유입·한은 인상에 금융위기 후 최대 하락")], dp=1, every=1, bar_label="전월말 대비 변동폭", mode='won', marks=MM),
 chartlib.chart("WTI", "$/bbl", P("WTI"), [
  ("3월", "up", "3월 +51.3%", "이란 전쟁 발발로 호르무즈 해협 원유 공급 차질"),
  ("6월", "dn", "6월 △20.4%", "미·이란 종전 합의, 호르무즈 통항 재개로 공급 정상화"),
  ("10월", "up", "10월 104달러", "중동 분쟁 확산 우려에 공급 불안 재부각"),
  ("11월", "dn", "11월 △20.9%", "종전 기대에 전쟁 중에도 중동 수출 지속, 공급과잉")], dp=1, every=1, bar_label="전월말 대비 등락률", marks=MM),
 chartlib.chart("국제 금", "$/oz", P("국제 금"), [
  ("1월", "dn", "1/29 최고 후 1/30 △9%", "매파 워시 연준 의장 지명에 달러 반등, 차익실현 매물"),
  ("6월", "dn", "6월 △12.1%", "중동 긴장 완화 속 연준 인상 기대·달러 강세"),
  ("11월", "dn", "9~11월 연속 하락", "연준 인상과 추가 인상 기대에 달러 강세")], dp=0, every=1, bar_label="전월말 대비 등락률", marks=MK("국제 금")),
 chartlib.chart("BTC", "$", P("BTC"), [
  ("10월", "dn", "10월 △7.3%", "바이낸스 63억달러 해킹에 가상자산 투자심리 급랭"),
  ("11월", "dn", "11월 △23.1%", "연준 인상 우려·AI주 약세에 현물 ETF 62억달러 유출"),
  (LB("BTC"), "dn", "12월 4만달러대", "AI 발전에 암호체계 붕괴 우려 확산, 4만달러대 추락")], dp=0, every=1, bar_label="전월말 대비 등락률", marks=MK("BTC"))]
import macro
macsec = macro.charts(ASOF, 4.25)
flowsec = chartlib.section("sec-flow", "01", "주요 지표 추이", "", CH)
import realestate
resec = realestate.monthly_section("03", 0, 12, "전년말", {"3월", "7월", "11월"}, {"6월"}, ({"3월", "10월"}, {"6월"}))

EVENTS = [("국제", "1/29~30", "금값 최고 후 급락", "1/29 5,595달러, 1/30 매파 워시 지명에 △9%", "은 △28%, 금·은 하루 약 7.4조달러 증발"),
          ("국제", "2월 말", "미국·이스라엘-이란 전쟁", "중동 원유 공급 차질", "3월 WTI +51.3%, 코스피 △19.1%"),
          ("한국", "5/26", "코스피 첫 8,000 마감", "8,047.51, 반도체 랠리", "5월 코스피 +28.4%·코스닥 △9%, 쏠림 심화"),
          ("한국", "7/16", "금통위 인상", "2.50→2.75%, 고물가·가계부채 대응, 한미 금리차 1.00%p로 축소", "—"),
          ("한국", "7/28~29", "이틀 연속 서킷브레이커", "중국 CXMT 상장 흥행에 반도체 투매", "6/19 고점 대비 △39.7%, 7월 △22.2%"),
          ("미국", "9/16(현지)", "연준 인상", "3.75→4.00%(상단), 유가발 물가 급등", "미국채 10Y 9월 +54.0bp, 5.29%"),
          ("국제", "10월", "바이낸스 해킹", "약 63억달러 탈취", "10월 BTC △7.3%"),
          ("미국", "11/3(현지)", "중간선거", "민주당 상·하원 장악", "AI 규제 우려에 기술주 급락, 유가 급락"),
          ("한국", "11/26", "금통위 인상", "3.00→3.25%, 반도체 호황에 물가 압력, 한미 금리차 0.75%p로 축소", "—"),
          ("미국", "12/9(현지)", "연준 인상", "4.00~4.25%, 27년 2회 인상 시사, 한미 금리차 1.00%p 확대", "추가 긴축 경계에 12/10 뉴욕증시 급락")]
ev = ''; i = 0
while i < len(EVENTS):
    j = i
    while j < len(EVENTS) and EVENTS[j][0] == EVENTS[i][0]: j += 1
    for k in range(i, j):
        c, dt, nm, res, imp = EVENTS[k]
        ev += '<tr>' + (f'<th scope="row" rowspan="{j-i}">{c}</th>' if k == i else '') + f'<td class="dt">{dt}</td><td class="ev">{E(nm)}</td><td>{E(res)}</td><td>{E(imp)}</td></tr>'
    i = j

css = open('style2.css').read()
_c = lambda name: chg(S[name][2], S[name][3])
TOP3 = [f"AI 반도체 랠리에 6/19 장중 9,385 최고 후 7월 폭락, KOSPI {_c('KOSPI')}, S&P500 {_c('S&P500')}",
        f"이란 전쟁발 유가 급등에 WTI {_c('WTI')}, 물가 우려로 한은 3차례·연준 2차례 인상",
        f"연속 금리 인상에 국고채 10Y {_c('국고채 10Y')}, 미국채 10Y {_c('미국채 10Y')}"]
top3 = '<section class="t3" id="top3" aria-label="올해 핵심"><b>올해 핵심</b><ol>' + ''.join(f'<li>{E(x)}</li>' for x in TOP3) + '</ol></section>'
ver = open('gh/version.txt').read().strip() if os.path.exists('gh/version.txt') else '0'
vc = ("<script>{const V='" + ver + "';try{fetch('version.txt?t='+Date.now(),{cache:'no-store'}).then(r=>r.ok?r.text():'').then(t=>{t=(t||'').trim();"
      "if(t&&t!==V&&new URLSearchParams(location.search).get('v')!==t)location.replace(location.pathname+'?v='+t+location.hash)}).catch(()=>{})}catch(e){}}</script>")
yopts = ''.join(f'<option value="{y}"{" selected" if y == YEAR_ID else ""}>{E(l)}</option>' for y, l in YEARS)
out = f'''<!DOCTYPE html><html lang="ko"><head>{vc}<meta charset="utf-8"><script>try{{if(sessionStorage.getItem('wbTheme')==='dark')document.documentElement.dataset.theme='dark'}}catch(e){{}}</script><meta name="viewport" id="vp" content="width=device-width,initial-scale=1">
<title>연간 경제 동향 · {YEAR_LABEL}</title>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Nanum+Myeongjo:wght@400;700;800&display=swap">
<style>{css}</style></head><body>
<header class="top"><div class="w bar"><span class="brand">{chartlib.per("연간")}</span><span class="mid"><select id="wkSel" aria-label="연도 선택">{yopts}</select></span><span class="acts"><button id="viewBtn" type="button">PC</button><button id="themeBtn" type="button">DARK</button></span></div>
<div class="w intro"><h1 class="tabs"><span class="tb on" aria-current="page">연간 경제 동향</span></h1><p class="ml">월말 종가 기준 · 변동은 전년말 종가 대비 · {ASOF}까지 반영</p></div></header>
<nav class="nv"><div class="w"><a href="#top3">핵심 요약</a><a href="#sec-flow">주요 지표</a><a href="#sec-macro">거시</a><a href="#sec-realestate">부동산</a><a href="#sec-schedule">일정</a></div></nav>
<main class="w">
{top3}
<section id="kpi" class="kg">{kpi}</section>
<p class="basis">{ASOF} 종가 기준(미국은 현지 날짜, 미국채는 {LB('미국채 10Y')}, BTC는 {LB('BTC')}(UTC), 12/28·29 값은 NimbusCalc 일별 종가) · 전년말은 국내 25/12/30, 미국 25/12/31 · 원/달러는 15:30 종가 · 코스닥은 월말 자료를 모으는 중이라 이번 판에서 제외</p>
{flowsec}

{macsec}
{resec}
<section class="card" id="sec-schedule"><header class="sh"><span class="sn">04</span><h2>주요 일정·이벤트<span class="hu">(현지 표기 외 한국시간)</span></h2></header>
<div class="tw"><table class="s ev"><colgroup><col style="width:64px"><col style="width:104px"><col style="width:170px"><col><col></colgroup><thead><tr><th class="c0">구분</th><th>일시</th><th>사건</th><th>내용</th><th>영향</th></tr></thead><tbody>{ev}</tbody></table></div></section>
</main>
<footer class="w">출처: Yahoo Finance(주가지수·원자재·BTC 월말 종가) · 금융투자협회(국고채) · 서울외환시장(원/달러 15:30 종가) · 미 재무부(미국채) · 한국은행 · 연준 · 국가데이터처 · 미 노동통계국 · 주요 언론 보도<br>증감 표기: 증가(+)는 빨간색, 감소(△)는 파란색</footer>
'''
wk = open('index.html').read()
scripts = re.findall(r"<script>\{const n=document\.querySelector\('\.(?:nv|stk)'\).*?</script>|<script>\{const r=document\.documentElement,b=document\.getElementById\('themeBtn'\).*?</script>|<script>\{const v=document\.getElementById\('vp'\).*?</script>", wk, flags=re.S)
ysel = ("<script>{const s=document.getElementById('wkSel');s.addEventListener('change',()=>{const y=s.value;"
        "location.href=y==='" + YEARS[0][0] + "'?'annual.html':'years/'+y+'/index.html'})}</script>")
out += ''.join(scripts) + ysel + '</body></html>'
from news_add import restack
out = restack(out)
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
open('annual.html', 'w').write(str(soup))
print('annual.html', len(scripts), 'scripts')
