# 보관본(weeks/·months/·years/·quarters/·halves/)의 상단 기간 탭을 현재 탭 구성(chartlib.per)으로 맞춤
import os, re, sys, chartlib
R = sys.argv[1]
# 보관본에 박혀 있는 옛 CSS 중 바뀐 규칙을 현재 규칙으로 교체 (상단 탭·선택 상자·PC/DARK 겹침 수정)
CSS_PATCH = [('@media(max-width:400px){html:not(.pcview) .top .bar{grid-template-columns:auto auto;height:auto;padding:8px 0;row-gap:8px}html:not(.pcview) .top .mid{grid-column:1/-1;grid-row:2}}', '@media(max-width:760px){html:not(.pcview) .top .bar{grid-template-columns:auto 1fr;height:auto;padding-block:8px;row-gap:8px}html:not(.pcview) .top .mid{grid-column:1/-1;grid-row:2}html:not(.pcview) .top .acts{grid-column:2;grid-row:1}}'), ('@media(max-width:760px){html:not(.pcview) .top .bar{grid-template-columns:auto 1fr;height:auto;padding-block:8px;row-gap:8px}html:not(.pcview) .top .mid{grid-column:1/-1;grid-row:2}html:not(.pcview) .top .acts{grid-column:2;grid-row:1}}', '@media(max-width:1060px){html:not(.pcview) .top .bar{grid-template-columns:auto 1fr;height:auto;padding-block:8px;row-gap:8px}html:not(.pcview) .top .mid{grid-column:1/-1;grid-row:2}html:not(.pcview) .top .acts{grid-column:2;grid-row:1}}html.smalldev:not(.pcview) .top .bar{grid-template-columns:auto 1fr;height:auto;padding-block:8px;row-gap:8px}html.smalldev:not(.pcview) .top .brand{display:block}html.smalldev:not(.pcview) .top .mid{grid-column:1/-1;grid-row:2;text-align:left}html.smalldev:not(.pcview) .top .acts{grid-column:2;grid-row:1}')]   # 순서대로 적용 (옛 규칙 → 새 규칙)
n = 0
for base in (R, os.path.join(R, 'artifact')):
    for sub in ('weeks', 'months', 'years', 'quarters', 'halves'):
        d = os.path.join(base, sub)
        if not os.path.isdir(d): continue
        for dp, _, fs in os.walk(d):
            for f in fs:
                if not f.endswith('.html'): continue
                p = os.path.join(dp, f); h = open(p).read()
                for a_, b_ in CSS_PATCH: h = h.replace(a_, b_)
                m = re.search(r'<nav[^>]*class="per"[^>]*>.*?</nav>', h, re.S)
                act = re.search(r'<span[^>]*class="on"[^>]*>([^<]+)</span>', m.group(0)) if m else None
                if act: h = h[:m.start()] + chartlib.per(act.group(1), '../../') + h[m.end():]
                open(p, 'w').write(h); n += 1
print('nav_fix:', n, 'files')
