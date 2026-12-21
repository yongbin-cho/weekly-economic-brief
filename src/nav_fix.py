# 보관본(weeks/·months/·years/·quarters/·halves/)의 상단 기간 탭을 현재 탭 구성(chartlib.per)으로 맞춤
import os, re, sys, chartlib
R = sys.argv[1]
n = 0
for base in (R, os.path.join(R, 'artifact')):
    for sub in ('weeks', 'months', 'years', 'quarters', 'halves'):
        d = os.path.join(base, sub)
        if not os.path.isdir(d): continue
        for dp, _, fs in os.walk(d):
            for f in fs:
                if not f.endswith('.html'): continue
                p = os.path.join(dp, f); h = open(p).read()
                m = re.search(r'<nav[^>]*class="per"[^>]*>.*?</nav>', h, re.S)
                if not m: continue
                act = re.search(r'<span[^>]*class="on"[^>]*>([^<]+)</span>', m.group(0))
                if not act: continue
                new = chartlib.per(act.group(1), '../../')
                if new != m.group(0):
                    open(p, 'w').write(h[:m.start()] + new + h[m.end():]); n += 1
print('nav_fix:', n, 'files')
