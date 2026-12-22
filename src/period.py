# 분기·반기 경제 동향 페이지 생성 (quarter.html, half.html + quarters/<id>/, halves/<id>/ 보관)
# 연간 화면과 같은 양식. 월말 종가는 annual.py의 S(검증된 월말 값)를 그대로 가져다 씀
import html, os, re
from decimal import Decimal, ROUND_HALF_UP
import chartlib, macro
E = html.escape

_src = open('annual.py').read()
S = eval(re.search(r"S = (\{.*?\n\})", _src, re.S).group(1).replace('ASOF', "'_'"))
MON = ['전년말'] + [f'{i}월' for i in range(1, 12)]   # S 값의 순서: 전년말, 1월 … 11월, (현재)

def rnd(x, dp): return float(Decimal(str(x)).quantize(Decimal(1).scaleb(-dp), rounding=ROUND_HALF_UP))
def f(v, dp): return '—' if v is None else f"{rnd(v, dp):,.{dp}f}"
def sgn(x, dp, unit=''):
    s = f"{rnd(abs(x), dp):,.{dp}f}{unit}"
    return ('△' + s) if x < 0 else ('+' + s if x > 0 else s)
def chg(kind, v):
    a, b = v[0], v[-1]
    if kind == 'won': return sgn(b - a, 1, '원')
    return sgn((b / a - 1) * 100, 1, '%') if kind == 'pct' else sgn((b - a) * 100, 1, 'bp')

# ---- 기간 정의: id, 라벨, 종류, 시작 인덱스(직전 기간말), 끝 인덱스, 기준 이름 ----
# 이벤트·사유는 기사로 확인한 원인만 씀 (출처: 연간 화면 근거 + 월별 결산 기사)
PERIODS = {
 '2026-Q3': dict(label='26년 3분기', kind='q', a=6, b=9, base='전분기말', basename='6월말', end='9/30',
  TOP3=lambda c: [f"중국 CXMT 상장 흥행에 7월 반도체 투매(△22.2%), 3분기 KOSPI {c('KOSPI')}",
                  f"유가발 물가 급등에 9/16 연준 인상, 미국채 10Y {c('미국채 10Y')}(5.29%)",
                  f"재무부 국채 바이백에 BTC {c('BTC')}, 한은 인상·달러 유입에 원/달러 {c('원/달러')}"],
  REASON={"KOSPI": "7월 중국 CXMT 상장 흥행에 반도체 투매, 이틀 연속 서킷브레이커",
          "S&P500": "7·9월 소폭 하락, 8월 +2.6%로 분기 소폭 상승",
          "국고채 10Y": "미·이란 충돌 재확대로 유가 급등, 9월 말 4.41%",
          "미국채 3Y": "유가발 물가 급등에 9/16 연준 인상, 9월 +60bp",
          "미국채 10Y": "유가발 물가 급등에 연준 인상, 9월 +54.0bp로 5.29%",
          "원/달러": "SK하이닉스 ADR 달러 유입·한은 인상에 7월 △125.4원",
          "WTI": "미·이란 종전 MOU 파기·호르무즈 재봉쇄에 7월 +21.8%",
          "국제 금": "7월 고용 감소로 연준 인상 기대 약화, 8월 +9.1%",
          "BTC": "재무부 장기국채 바이백 확대·ETF 유입에 8월 +25.1%"},
  EV={"KOSPI": [("7월", "dn", "7월 △22.2%", "중국 CXMT 상장 흥행에 반도체 투매, 이틀 연속 서킷브레이커")],
      "S&P500": [],
      "국고채 10Y": [("9월", "up", "9월 말 4.41%", "미·이란 충돌 재확대로 유가 급등, 미국채 10Y 5% 돌파")],
      "미국채 10Y": [("9월", "up", "9월 +54.0bp", "유가발 물가 급등에 3년 2개월 만에 연준 인상")],
      "원/달러": [("7월", "dn", "7월 △125.4원", "SK하이닉스 ADR 달러 유입·한은 인상에 금융위기 후 최대 하락")],
      "WTI": [("7월", "up", "7월 +21.8%", "미·이란 종전 MOU 파기·호르무즈 재봉쇄로 공급 차질 우려")],
      "국제 금": [("8월", "up", "8월 +9.1%", "7월 고용 2.3만명 감소에 연준 추가 인상 기대 약화")],
      "BTC": [("8월", "up", "8월 +25.1%", "재무부 장기국채 바이백 2배 확대·클래리티법 처리 촉구")]},
  MACRO={"kr": [("7월", "up", "7/16 2.75% (+0.25%p)", "3%대 고물가와 가계부채·집값 상승에 3년 6개월 만에 인상"),
                ("8월", "up", "8/27 3.00% (+0.25%p)", "기대인플레이션 확산을 막기 위한 선제 대응, 연속 인상")],
         "us": [("9월", "up", "9/16 4.00% (+0.25%p)", "유가발 물가 급등에 3년 2개월 만에 인상")],
         "krcpi": [("7월", "dn", "7월 2.8% (△0.4%p)", "국제유가 하락과 석유 최고가격제로 석유류 오름폭 축소")],
         "uscpi": []},
  EVENTS=[("한국", "7/16", "금통위 인상", "2.50→2.75%, 고물가·가계부채 대응, 한미 금리차 1.00%p로 축소", "—"),
          ("한국", "7/28~29", "이틀 연속 서킷브레이커", "중국 CXMT 상장 흥행에 반도체 투매", "6/19 고점 대비 △39.7%, 7월 △22.2%"),
          ("국제", "7월", "미·이란 종전 MOU 파기", "군사 충돌 재개, 호르무즈 재봉쇄", "7월 WTI +21.8%"),
          ("미국", "8월", "재무부 장기국채 바이백 확대", "바이백 규모 2배 이상 확대", "달러 약세에 8월 BTC +25.1%, 금 +9.1%"),
          ("미국", "9/16(현지)", "연준 인상", "3.75→4.00%(상단), 유가발 물가 급등", "미국채 10Y 9월 +54.0bp, 5.29%")]),
 '2026-H1': dict(label='26년 상반기', kind='h', a=0, b=6, base='전년말', basename='25년말', end='6/30',
  TOP3=lambda c: [f"AI 반도체 실적 랠리에 KOSPI {c('KOSPI')}, 6/19 장중 9,385 최고",
                  f"이란 전쟁·6월 종전 합의 속 WTI {c('WTI')}, 원/달러 {c('원/달러')}(1,549.4원)",
                  f"물가 우려에 국고채 10Y {c('국고채 10Y')}, ETF 유출에 BTC {c('BTC')}"],
  REASON={"KOSPI": "AI 반도체 실적 랠리에 1월·4월 급등, 3월 이란 전쟁에 △19.1%",
          "S&P500": "3월 이란 전쟁에 △5.1% 후 반등",
          "국고채 10Y": "이란 전쟁발 물가 우려에 3월 +43.3bp 등 상승",
          "미국채 3Y": "이란 전쟁발 물가 우려에 3월 이후 상승",
          "미국채 10Y": "2월 고용·소비 부진에 하락 후 3월 이란 전쟁에 반등",
          "원/달러": "이란 전쟁 고유가에 3월 1,530원, 6월 말 1,549.4원",
          "WTI": "3월 이란 전쟁에 +51.3% 후 6월 종전 합의로 △20.4%",
          "국제 금": "1/29 사상 최고 후 연준 인상 기대·달러 강세에 하락",
          "BTC": "현물 ETF 사상 최대 유출·연준 인상 기대에 6월 △20.4%"},
  EV={"KOSPI": [("1월", "up", "1월 +24.0%", "AI 반도체 실적 전망 상향, 1/22 첫 5,000 돌파"),
                ("3월", "dn", "3월 △19.1%", "미·이스라엘의 이란 공격으로 전쟁 발발, 유가 급등"),
                ("4월", "up", "4월 +30.6%", "종전 협상 진행에 삼성전자·SK하이닉스 역대급 1분기 실적"),
                ("6월", "up", "6/19 장중 최고 9,385", "미 반도체지수 6% 급등, 상반기 코스피 +101%")],
      "S&P500": [("3월", "dn", "3월 △5.1%", "이란 전쟁 발발에 유가 급등, 인플레이션 우려 확산")],
      "국고채 10Y": [("3월", "up", "3월 +43.3bp", "이란 전쟁 유가 급등에 물가 우려, 금리 인상 기대 확산")],
      "미국채 10Y": [("2월", "dn", "2월 △29.0bp", "고용·소비 지표 부진에 연준 인하 기대 확산")],
      "원/달러": [("3월", "up", "3월 +90.4원", "이란 전쟁 고유가·달러 강세에 1,530원, 17년 만에 최고"),
                ("6월", "up", "6월 말 1,549.4원", "외국인 주식 순매도와 엔화 약세에 1,550원 육박")],
      "WTI": [("3월", "up", "3월 +51.3%", "이란 전쟁 발발로 호르무즈 해협 원유 공급 차질"),
              ("6월", "dn", "6월 △20.4%", "미·이란 종전 합의, 호르무즈 통항 재개로 공급 정상화")],
      "국제 금": [("1월", "dn", "1/29 최고 후 1/30 △9%", "매파 워시 연준 의장 지명에 달러 반등, 차익실현 매물"),
                ("6월", "dn", "6월 △12.1%", "중동 긴장 완화 속 연준 인상 기대·달러 강세")],
      "BTC": [("6월", "dn", "6월 △20.4%", "현물 ETF 45억달러 유출, 워시 연준 첫 FOMC 매파 점도표")]},
  MACRO={"kr": [], "us": [],
         "krcpi": [("6월", "up", "6월 3.2% (2년 6개월래 최고)", "중동전쟁에 석유류 24.7% 급등, 공업제품 물가도 상승")],
         "uscpi": [("5월", "up", "5월 4.2% (연중 최고)", "이란 전쟁발 에너지 가격 급등, 휘발유가 상승 주도")]},
  EVENTS=[("국제", "1/29~30", "금값 최고 후 급락", "1/29 5,595달러, 1/30 매파 워시 지명에 △9%", "은 △28%, 금·은 하루 약 7.4조달러 증발"),
          ("국제", "2월 말", "미국·이스라엘-이란 전쟁", "중동 원유 공급 차질", "3월 WTI +51.3%, 코스피 △19.1%"),
          ("한국", "4월", "반도체 역대급 1분기 실적", "삼성전자 영업이익 57.2조원, SK하이닉스 37.6조원", "4월 코스피 +30.6%, 98년 이후 최대"),
          ("한국", "5/26", "코스피 첫 8,000 마감", "8,047.51, 반도체 랠리", "5월 코스피 +28.4%·코스닥 △9%, 쏠림 심화"),
          ("국제", "6월", "미·이란 종전 합의", "호르무즈 통항 재개", "6월 WTI △20.4%")]),
}
QUARTERS = [('2026-Q3', '26년 3분기')]   # 선택 상자 (최신이 위) — 분기 탭 기본은 맨 위
HALVES = [('2026-H1', '26년 상반기')]

def build(pid, root, items, page, sub):
    P = PERIODS[pid]; a, b = P['a'], P['b']
    mon = MON[a:b + 1]; mon[0] = P['basename']
    cut = {k: (s, dp, kind, v[a:b + 1]) for k, (s, dp, kind, v) in S.items()}
    c = lambda name: chg(cut[name][2], cut[name][3])
    nm = '분기' if P['kind'] == 'q' else '반기'
    # 표
    cols = [(mon[0], P['base'], 'p')] + [(m + '말', '', '') for m in mon[1:]]
    rows = ''
    for name, (src, dp, kind, v) in cut.items():
        t = c(name); cl = ' dn' if t.startswith('△') else (' up' if t.startswith('+') else '')
        rows += (f'<tr><th scope="row">{E(name)}<small>{E(src)}</small></th>' + ''.join(f'<td class="n {k or "t"}">{f(x, dp)}</td>' for (_, _, k), x in zip(cols, v))
                 + f'<td class="n chg{cl}">{E(t)}</td><td class="rs">{E(P["REASON"][name])}</td></tr>')
    # KPI
    def spark(vals):
        lo, hi = min(vals), max(vals); r = (hi - lo) or 1; n = len(vals)
        return '<svg viewBox="0 0 60 24" aria-hidden="true"><polyline points="' + ' '.join(f'{2+56*i/(n-1):.1f},{22-20*(x-lo)/r:.1f}' for i, x in enumerate(vals)) + '"/></svg>'
    kpi = ''
    for lab, dp, suf in (("KOSPI", 1, ''), ("S&P500", 1, ''), ("국고채 10Y", 3, '%'), ("미국채 10Y", 2, '%'), ("원/달러", 1, ''), ("WTI", 1, '')):
        v = cut[lab][3]; t = c(lab); cl = ' kdn' if t.startswith('△') else (' kup' if t.startswith('+') else '')
        kpi += f'<div class="k{cl}"><div class="kt">{E(lab)}<span>{P["end"]}</span></div><div class="kv">{f(v[-1], dp)}{suf}</div><div class="kb"><b>{t}</b><i>{P["base"]} 대비</i>{spark(v)}</div></div>'
    # 그래프 (월말 종가, 막대는 전월말 대비)
    MM = [(m, m) for m in mon]
    spec = [("KOSPI", "pt", 0, 'pct'), ("S&P500", "pt", 0, 'pct'), ("국고채 10Y", "%", 3, 'bp'), ("미국채 10Y", "%", 2, 'bp'),
            ("원/달러", "원", 1, 'won'), ("WTI", "$/bbl", 1, 'pct'), ("국제 금", "$/oz", 0, 'pct'), ("BTC", "$", 0, 'pct')]
    CH = []
    for name, unit, dp, mode in spec:
        ev = [(m if m != MON[a] else mon[0], d, t1, t2) for m, d, t1, t2 in P['EV'][name]]
        kw = dict(dp=dp, every=1, bar_label=('전월말 대비 등락률' if mode == 'pct' else '전월말 대비 변동폭'), marks=MM)
        if mode != 'pct': kw['mode'] = mode
        CH.append(chartlib.chart(name, unit, list(zip(mon, cut[name][3])), ev, **kw))
    flowsec = chartlib.section("sec-flow", "01", "주요 지표 추이", "", CH)
    # 거시: 기준금리(월말)·CPI(전년동월비) — 기간 앞 직전 기간말부터
    kr = list(zip(macro.MON[a:b + 1], macro.KR_RATE[a:b + 1])); us = list(zip(macro.MON[a:b + 1], macro.US_RATE[a:b + 1]))
    kr[0] = (mon[0], kr[0][1]); us[0] = (mon[0], us[0][1])
    want = set(MON[a + 1:b + 1])
    kc = [x for x in macro.KR_CPI if x[0] in want]; uc = [x for x in macro.US_CPI if x[0] in want]
    mk = lambda pts: [(l, l) for l, _ in pts]
    M = P['MACRO']
    mch = [chartlib.chart("한국 기준금리", "%, 월말 기준", kr, M['kr'], dp=2, bar_label="전월말 대비 변동폭", mode='pp', marks=mk(kr), line_label='기준금리'),
           chartlib.chart("미국 기준금리", "%, 목표범위 상단, 현지 날짜", us, M['us'], dp=2, bar_label="전월말 대비 변동폭", mode='pp', marks=mk(us), line_label='기준금리'),
           chartlib.chart("한국 CPI", "%, 전년동월비", kc, M['krcpi'], dp=1, bar_label=None, mode='pp', marks=mk(kc), line_label='전년동월비'),
           chartlib.chart("미국 CPI", "%, 전년동월비" + (", 10월분 전년동월비 미산출" if '10월' in want else ""), uc, M['uscpi'], dp=1, bar_label=None, mode='pp', marks=mk(uc), line_label='전년동월비')]
    macsec = chartlib.section("sec-macro", "02", "거시경제 지표 추이", "", mch)
    # 일정
    ev = ''; i = 0; EVS = P['EVENTS']
    while i < len(EVS):
        j = i
        while j < len(EVS) and EVS[j][0] == EVS[i][0]: j += 1
        for k in range(i, j):
            cc, dt, n_, res, imp = EVS[k]
            ev += '<tr>' + (f'<th scope="row" rowspan="{j-i}">{cc}</th>' if k == i else '') + f'<td class="dt">{dt}</td><td class="ev">{E(n_)}</td><td>{E(res)}</td><td>{E(imp)}</td></tr>'
        i = j
    top3 = f'<section class="t3" id="top3" aria-label="이번 {nm} 핵심"><b>이번 {nm} 핵심</b><ol>' + ''.join(f'<li>{E(x)}</li>' for x in P['TOP3'](c)) + '</ol></section>'
    css = open('style2.css').read()
    ver = open('gh/version.txt').read().strip() if os.path.exists('gh/version.txt') else '0'
    vc = ("<script>{const V='" + ver + "';try{fetch('" + root + "version.txt?t='+Date.now(),{cache:'no-store'}).then(r=>r.ok?r.text():'').then(t=>{t=(t||'').trim();"
          "if(t&&t!==V&&new URLSearchParams(location.search).get('v')!==t)location.replace(location.pathname+'?v='+t+location.hash)}).catch(()=>{})}catch(e){}}</script>")
    opts = ''.join(f'<option value="{i_}"{" selected" if i_ == pid else ""}>{E(l)}</option>' for i_, l in items)
    rattr = f' data-root="{root}"' if root else ''
    out = f'''<!DOCTYPE html><html lang="ko"{rattr}><head>{vc}<meta charset="utf-8"><script>try{{if(sessionStorage.getItem('wbTheme')==='dark')document.documentElement.dataset.theme='dark'}}catch(e){{}}</script><meta name="viewport" id="vp" content="width=device-width,initial-scale=1">
<title>{nm} 경제 동향 · {P["label"]}</title>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Nanum+Myeongjo:wght@400;700;800&display=swap">
<style>{css}</style></head><body>
<header class="top"><div class="w bar"><span class="brand">{chartlib.per(nm, root)}</span><span class="mid"><select id="wkSel" aria-label="{nm} 선택">{opts}</select></span><span class="acts"><button id="viewBtn" type="button">PC</button><button id="themeBtn" type="button">DARK</button></span></div>
<div class="w intro"><h1 class="tabs"><span class="tb on" aria-current="page">{nm} 경제 동향</span></h1><p class="ml">월말 종가 기준 · 변동은 {P["base"]}({mon[0]}) 종가 대비</p></div></header>
<nav class="nv"><div class="w"><a href="#top3">핵심 요약</a><a href="#sec-flow">주요 지표</a><a href="#sec-macro">거시</a><a href="#sec-schedule">일정</a></div></nav>
<main class="w">
{top3}
<section id="kpi" class="kg">{kpi}</section>
<p class="basis">{P["label"]}({MON[a+1]}~{MON[b]}) 월말 종가 기준(미국은 현지 날짜) · 원/달러는 15:30 종가 · 그래프 막대는 전월말 대비</p>
{flowsec}
{macsec}
<section class="card" id="sec-schedule"><header class="sh"><span class="sn">03</span><h2>주요 일정·이벤트<span class="hu">(현지 표기 외 한국시간)</span></h2></header>
<div class="tw"><table class="s ev"><colgroup><col style="width:64px"><col style="width:104px"><col style="width:170px"><col><col></colgroup><thead><tr><th class="c0">구분</th><th>일시</th><th>사건</th><th>내용</th><th>영향</th></tr></thead><tbody>{ev}</tbody></table></div></section>
</main>
<footer class="w">출처: Yahoo Finance(주가지수·원자재·BTC 월말 종가) · 금융투자협회(국고채) · 서울외환시장(원/달러 15:30 종가) · 미 재무부(미국채) · 한국은행 · 연준 · 국가데이터처 · 미 노동통계국 · 주요 언론 보도<br>증감 표기: 증가(+)는 빨간색, 감소(△)는 파란색</footer>
'''
    wk = open('index.html').read()
    scripts = re.findall(r"<script>\{const n=document\.querySelector\('\.(?:nv|stk)'\).*?</script>|<script>\{const r=document\.documentElement,b=document\.getElementById\('themeBtn'\).*?</script>|<script>\{const v=document\.getElementById\('vp'\).*?</script>", wk, flags=re.S)
    sel = ("<script>{const s=document.getElementById('wkSel');s.addEventListener('change',()=>{const m=s.value;"
           "location.href=m==='" + items[0][0] + "'?'" + root + page + "':'" + root + sub + "/'+m+'/index.html'})}</script>")
    out += ''.join(scripts) + sel + '</body></html>'
    from news_add import restack
    out = restack(out)
    from bs4 import BeautifulSoup
    soup = BeautifulSoup(out, 'html.parser')
    for tb in soup.select('table'):
        hs = [th.get_text(' ', strip=True) for th in tb.select('thead th')]
        for tr in tb.select('tbody tr'):
            cells = tr.find_all(['th', 'td'], recursive=False); off = len(hs) - len(cells)
            for i_, cc in enumerate(cells):
                if cc.name == 'td': cc['data-l'] = hs[i_ + off] if 0 <= i_ + off < len(hs) else ''
    return str(soup)

for items, page, sub in ((QUARTERS, 'quarter.html', 'quarters'), (HALVES, 'half.html', 'halves')):
    open(page, 'w').write(build(items[0][0], '', items, page, sub))
    for pid, _ in items:
        os.makedirs(f'{sub}/{pid}', exist_ok=True)
        open(f'{sub}/{pid}/index.html', 'w').write(build(pid, '../../', items, page, sub))
print('period pages:', [q for q, _ in QUARTERS], [h for h, _ in HALVES])
