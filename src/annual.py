# 연간 경제 동향 페이지 생성 (annual.html) — 주간·월간과 같은 디자인
import html, os, re
from decimal import Decimal, ROUND_HALF_UP
import chartlib
E = html.escape

YEAR_ID = '2026'
YEAR_LABEL = '2026년'
ASOF = '12/18'
COLS = [("전년말", "25년", "p"), ("3월말", "", ""), ("6월말", "", ""), ("9월말", "", ""), ("10월말", "", ""), ("11월말", "", ""), (ASOF, "현재", "")]

def rnd(x, dp): return float(Decimal(str(x)).quantize(Decimal(1).scaleb(-dp), rounding=ROUND_HALF_UP))
def f(v, dp): return '—' if v is None else f"{rnd(v, dp):,.{dp}f}"
def sgn(x, dp, unit=''):
    s = f"{rnd(abs(x), dp):,.{dp}f}{unit}"
    return ('△' + s) if x < 0 else ('+' + s if x > 0 else s)

# 월말 종가: [25년말, 1월 … 11월, 12/18]
M = ['25말', '1월', '2월', '3월', '4월', '5월', '6월', '7월', '8월', '9월', '10월', '11월', ASOF]
S = {
 "KOSPI":   ("Yahoo Finance", 1, 'pct', [4214.17, 5224.36, 6244.13, 5052.46, 6598.87, 8476.15, 8476.48, 6595.45, 6820.02, 6838.04, 5730.74, 5221.17, 5150.48]),
 "S&P500":  ("Yahoo Finance", 1, 'pct', [6845.50, 6939.03, 6878.88, 6528.52, 7209.01, 7580.06, 7499.36, 7489.72, 7686.14, 7651.54, 7580.07, 7344.73, 7301.33]),
 "미국채 3Y": ("미 재무부", 2, 'bp', [3.55, 3.60, 3.39, 3.81, 3.91, 4.06, 4.15, 4.34, 4.40, 5.00, 4.65, 4.74, 4.82]),
 "미국채 10Y": ("미 재무부", 2, 'bp', [4.18, 4.26, 3.97, 4.30, 4.40, 4.45, 4.44, 4.75, 4.75, 5.29, 4.94, 4.93, 4.98]),
 "WTI":     ("Yahoo Finance·NYMEX", 1, 'pct', [57.42, 65.21, 67.02, 101.38, 105.07, 87.36, 69.50, 84.67, 85.76, 90.42, 104.12, 82.40, 81.25]),
 "국제 금":  ("Yahoo Finance", 1, 'pct', [4341.10, 4745.10, 5247.90, 4647.60, 4629.60, 4593.00, 4038.50, 4107.00, 4481.50, 4186.70, 3898.90, 3665.80, 3677.90]),
 "BTC":     ("Yahoo Finance", 0, 'pct', [87508.83, 78621.12, 66995.86, 68233.31, 76304.32, 73579.69, 58558.86, 62813.75, 78548.63, 83553.85, 77434.75, 59535.66, 45973.85]),
}
PICK = [0, 3, 6, 9, 10, 11, 12]   # 표에 보일 열
REASON = {
 "KOSPI": "상반기 AI 반도체 랠리로 9,385까지 오른 뒤 7월 폭락, 11월 AI 규제 우려로 추가 하락",
 "S&P500": "10/6 사상 최고 후 11월 AI 투자 우려로 10% 조정, 연초 대비로는 상승",
 "미국채 3Y": "연준이 9월·12월 두 차례 인상하며 단기 금리 상승",
 "미국채 10Y": "유가발 물가 불안·연준 인상에 9월 말 5.29%까지 상승",
 "WTI": "이란 전쟁으로 3~4월·10월 100달러 넘었다가 11월 종전 기대에 급락",
 "국제 금": "1/29 사상 최고 후 연준 인상·달러 강세에 하락 전환",
 "BTC": "9월 이후 바이낸스 해킹·현물 ETF 유출·금리 인상 우려로 급락",
}

def chg(kind, v):
    a, b = v[0], v[-1]
    return sgn((b / a - 1) * 100, 1, '%') if kind == 'pct' else sgn((b - a) * 100, 1, 'bp')

rows = ''
for name, (src, dp, kind, v) in S.items():
    c = chg(kind, v); cl = ' dn' if c.startswith('△') else (' up' if c.startswith('+') else '')
    tds = ''.join(f'<td class="n {COLS[j][2] or "t"}">{f(v[i], dp if kind == "pct" else 2)}</td>' for j, i in enumerate(PICK))
    rows += f'<tr><th scope="row">{E(name)}<small>{E(src)}</small></th>{tds}<td class="n chg{cl}">{E(c)}</td><td class="rs">{E(REASON[name])}</td></tr>'
table = ('<div class="tw"><table class="ts"><colgroup><col class="w0">' + '<col class="wn">' * 7 + '<col class="wc"><col class="wr"></colgroup><thead><tr><th class="c0">지표</th>'
         + ''.join(f'<th class="{k or "t"}">{d}<span>{w}</span></th>' for d, w, k in COLS)
         + '<th>연초<br>대비</th><th class="rh">한 해 흐름</th></tr></thead><tbody>' + rows + '</tbody></table></div>')

def spark(vals):
    lo, hi = min(vals), max(vals); r = (hi - lo) or 1; n = len(vals)
    return '<svg viewBox="0 0 60 24" aria-hidden="true"><polyline points="' + ' '.join(f'{2+56*i/(n-1):.1f},{22-20*(x-lo)/r:.1f}' for i, x in enumerate(vals)) + '"/></svg>'
kpi = ''
for lab, dp, suf in (("KOSPI", 1, ''), ("S&P500", 1, ''), ("미국채 10Y", 2, '%'), ("WTI", 1, ''), ("국제 금", 1, ''), ("BTC", 0, '')):
    src, _, kind, v = S[lab]; t = chg(kind, v); cl = ' kdn' if t.startswith('△') else (' kup' if t.startswith('+') else '')
    kpi += f'<div class="k{cl}"><div class="kt">{E(lab)}<span>{ASOF}</span></div><div class="kv">{f(v[-1], dp)}{suf}</div><div class="kb"><b>{t}</b><i>연초 대비</i>{spark(v)}</div></div>'

P = lambda k: list(zip(M, S[k][3]))
CH = [
 chartlib.chart("코스피", "pt, 월말 종가", P("KOSPI"), [
  ("3월", "dn", "3월 △19.1%", "2월 말 미국·이스라엘-이란 전쟁 발발, 3월부터 외국인 매도 전환"),
  ("5월", "up", "5월 +28.4%, 5/26 첫 8,000 마감", "삼성전자·SK하이닉스 중심 AI 반도체 랠리, 미·이란 휴전 기대"),
  ("6월", "", "6/19 사상 최고 9,385.59", "상반기 +101%로 세계 주요 증시 중 상승률 1위"),
  ("7월", "dn", "7월 △22.2%, 역대 최대 월간 낙폭", "미·이란 무력충돌 재발, 중국 CXMT 상장·AI 반도체 정점 우려, 7/28~29 이틀 연속 서킷브레이커"),
  ("11월", "dn", "11월 △8.9%", "미 중간선거 후 AI 규제 우려·AI주 투매, 외국인 매도 지속")], dp=0, every=2),
 chartlib.chart("S&P500", "pt, 월말 종가", P("S&P500"), [
  ("10월", "", "10/6 사상 최고 7,818.93", "이후 11월까지 AI 투자 우려로 조정"),
  ("11월", "dn", "11/20 고점 대비 10% 넘게 조정", "AI 투자 비용·수익성 우려, 중간선거 후 AI 규제 우려")], dp=0, every=2),
 chartlib.chart("미국채 10Y", "%, 월말", P("미국채 10Y"), [
  ("9월", "up", "9/16 연준 3년 2개월 만에 인상(3.75~4.00%)", "이란 전쟁 유가 급등에 물가 불안, 9월 말 10년물 5.29%"),
  (ASOF, "up", "12/9 추가 인상(4.00~4.25%)", "27년 두 차례 추가 인상 시사")], dp=2, every=2),
 chartlib.chart("WTI", "$/bbl, 월말 종가", P("WTI"), [
  ("3월", "up", "3월 +51%, 100달러 돌파", "미국·이스라엘-이란 전쟁으로 중동 원유 공급 차질"),
  ("10월", "up", "10월 104달러, 한때 110달러 상회", "중동 분쟁 확산 우려"),
  ("11월", "dn", "11월 약 △21%", "민주당 승리 후 이란 종전 기대, 중동 수출 지속·공급과잉 전망")], dp=0, every=2),
 chartlib.chart("국제 금", "$/oz, 선물 월말 종가", P("국제 금"), [
  ("1월", "up", "1/29 사상 최고(현물 5,595달러), 이튿날 △9.8%", "연초 급등 뒤 하루 만에 급락하며 변동성 확대"),
  ("11월", "dn", "9~11월 3개월 연속 하락", "연준 인상·달러 강세로 이자 없는 금의 매력 저하")], dp=0, every=2),
 chartlib.chart("BTC", "$, 월말 종가", P("BTC"), [
  ("10월", "dn", "10월 바이낸스 63억달러 해킹", "역대 최대 가상자산 탈취로 투자심리 위축"),
  ("11월", "dn", "11월 △23%, 6만달러 붕괴", "현물 ETF 월간 사상 최대 유출, 금리 인상 우려"),
  (ASOF, "dn", "12월 4만달러대", "연준 추가 인상 우려 속 롱 포지션 연쇄 청산")], dp=0, every=2)]
flowsec = chartlib.section("sec-flow", "01", "지표 흐름과 주요 사건", "월말 종가 흐름에 큰 사건이 있던 달을 번호로 표시하고, 왜 움직였는지 보도 기준으로 정리", CH)

EVENTS = [("국제", "1/29", "금값 사상 최고", "현물 5,595달러, 이튿날 △9.8%", "연초 금 변동성 확대"),
          ("국제", "2월 말", "미국·이스라엘-이란 전쟁", "중동 원유 공급 차질", "3월 WTI +51%, 코스피 △19%"),
          ("한국", "5/26", "코스피 첫 8,000 마감", "8,047.51, 반도체 랠리", "6/19 사상 최고 9,385.59"),
          ("한국", "7/16", "금통위 인상", "2.50→2.75%", "8/27 3.00%로 연속 인상"),
          ("한국", "7/28~29", "이틀 연속 서킷브레이커", "7월 코스피 △22.2%", "역대 최대 월간 낙폭"),
          ("미국", "9/16(현지)", "연준 인상", "3.50~3.75→3.75~4.00%", "3년 2개월 만의 인상"),
          ("국제", "10월", "바이낸스 해킹", "약 63억달러 탈취", "가상자산 투자심리 위축"),
          ("미국", "11/3(현지)", "중간선거", "민주당 상·하원 장악", "AI 규제 우려에 기술주 급락, 유가 급락"),
          ("한국", "11/26", "금통위 인상", "3.00→3.25%, 올해 세 번째", "한미 금리차 축소"),
          ("미국", "12/9(현지)", "연준 인상", "4.00~4.25%, 만장일치", "27년 2차례 추가 인상 시사")]
ev = ''; i = 0
while i < len(EVENTS):
    j = i
    while j < len(EVENTS) and EVENTS[j][0] == EVENTS[i][0]: j += 1
    for k in range(i, j):
        c, dt, nm, res, imp = EVENTS[k]
        ev += '<tr>' + (f'<th scope="row" rowspan="{j-i}">{c}</th>' if k == i else '') + f'<td class="dt">{dt}</td><td class="ev">{E(nm)}</td><td>{E(res)}</td><td>{E(imp)}</td></tr>'
    i = j

css = open('style2.css').read()
ver = open('gh/version.txt').read().strip() if os.path.exists('gh/version.txt') else '0'
vc = ("<script>{const V='" + ver + "';try{fetch('version.txt?t='+Date.now(),{cache:'no-store'}).then(r=>r.ok?r.text():'').then(t=>{t=(t||'').trim();"
      "if(t&&t!==V&&new URLSearchParams(location.search).get('v')!==t)location.replace(location.pathname+'?v='+t+location.hash)}).catch(()=>{})}catch(e){}}</script>")
out = f'''<!DOCTYPE html><html lang="ko"><head>{vc}<meta charset="utf-8"><script>try{{if(sessionStorage.getItem('wbTheme')==='dark')document.documentElement.dataset.theme='dark'}}catch(e){{}}</script><meta name="viewport" id="vp" content="width=device-width,initial-scale=1">
<title>연간 경제 동향 · {YEAR_LABEL}</title>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Nanum+Myeongjo:wght@400;700;800&display=swap">
<style>{css}</style></head><body>
<header class="top"><div class="w bar"><span class="brand">{chartlib.per("연간")}</span><span class="mid"><select id="wkSel" aria-label="연도 선택"><option value="{YEAR_ID}" selected>{YEAR_LABEL}</option></select></span><span class="acts"><button id="viewBtn" type="button">PC</button><button id="themeBtn" type="button">DARK</button></span></div>
<div class="w intro"><h1 class="tabs"><span class="tb on" aria-current="page">연간 경제 동향</span></h1><p class="ml">월말 종가 기준 · 변동은 전년말 종가 대비 · {ASOF}까지 반영</p></div></header>
<nav class="nv"><div class="w"><a href="#kpi">핵심 요약</a><a href="#sec-flow">흐름·사건</a><a href="#sec-table">지표</a><a href="#sec-macro">거시</a><a href="#sec-schedule">주요 사건</a></div></nav>
<main class="w">
<section id="kpi" class="kg">{kpi}</section>
<p class="basis">{ASOF} 종가 기준(미국은 현지 날짜) · 전년말은 국내 25/12/30, 미국 25/12/31 · 국고채·원/달러·코스닥은 월말 자료를 모으는 중이라 이번 판에서 제외</p>
{flowsec}
<section class="card" id="sec-table"><header class="sh"><span class="sn">02</span><h2>주요 지표<span class="hu">(pt, %, $)</span></h2></header>{table}<p class="sum"><b>연간 요약</b>코스피는 상반기 반도체 랠리로 두 배 넘게 올랐다가 7월 폭락과 11월 조정을 거쳐 연초 대비 +22.2%. 유가는 이란 전쟁으로 출렁였고, 연준은 9월·12월 두 차례 인상.</p></section>
<section class="card" id="sec-macro"><header class="sh"><span class="sn">03</span><h2>기준금리·물가<span class="hu">(%, bp)</span></h2><span class="su">출처: 한국은행, 연준, 미 노동통계국</span></header>
<div class="mg">
<div class="m"><span class="ml2">한국 기준금리</span><b>3.25%</b><span class="mc up">+75bp</span><small>7·8·11월 세 차례 인상</small></div>
<div class="m"><span class="ml2">미국 기준금리</span><b>4.25%</b><span class="mc up">+50bp</span><small>9·12월 인상 · 목표범위 상단</small></div>
<div class="m"><span class="ml2">한국 CPI 전년비</span><b>2.7%</b><small>11월</small></div>
<div class="m"><span class="ml2">미국 CPI 전년비</span><b>3.7%</b><small>11월</small></div>
</div></section>
<section class="card" id="sec-schedule"><header class="sh"><span class="sn">04</span><h2>{YEAR_LABEL} 주요 사건<span class="hu">(현지 표기 외 한국시간)</span></h2></header>
<div class="tw"><table class="s ev"><colgroup><col style="width:64px"><col style="width:104px"><col style="width:170px"><col><col></colgroup><thead><tr><th class="c0">구분</th><th>일시</th><th>사건</th><th>내용</th><th>영향</th></tr></thead><tbody>{ev}</tbody></table></div></section>
</main>
<footer class="w">출처: Yahoo Finance(주가지수·원자재·BTC 월말 종가) · 미 재무부(미국채) · 한국은행 · 연준 · 미 노동통계국 · 주요 언론 보도<br>증감 표기: 증가(+)는 빨간색, 감소(△)는 파란색</footer>
'''
wk = open('index.html').read()
scripts = re.findall(r"<script>\{const n=document\.querySelector\('\.(?:nv|stk)'\).*?</script>|<script>\{const r=document\.documentElement,b=document\.getElementById\('themeBtn'\).*?</script>|<script>\{const v=document\.getElementById\('vp'\).*?</script>", wk, flags=re.S)
out += ''.join(scripts) + '</body></html>'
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
