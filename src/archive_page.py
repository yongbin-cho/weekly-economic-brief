# 월간·연간 화면을 months/<월>/ · years/<연도>/ 에 보관 (상단 선택 상자에서 지난 달·지난 해 열람용)
import os, sys
src, dst = sys.argv[1], sys.argv[2]   # 예: monthly.html  ->  저장소/months/2026-11
os.makedirs(dst, exist_ok=True)
h = open(src).read()
h = h.replace('<html lang="ko"', '<html lang="ko" data-root="../../"', 1)
h = h.replace("fetch('version.txt?", "fetch('../../version.txt?", 1)   # 새 버전이면 자동 새로고침
for p in ('index.html', 'monthly.html', 'quarter.html', 'half.html', 'annual.html', 'news.html'):
    h = h.replace(f'<a href="{p}">', f'<a href="../../{p}">').replace(f'<a class="tb" href="{p}">', f'<a class="tb" href="../../{p}">')
h = h.replace("?'monthly.html':'months/'", "?'../../monthly.html':'../../months/'")   # 월 선택
h = h.replace("?'annual.html':'years/'", "?'../../annual.html':'../../years/'")      # 연도 선택
open(os.path.join(dst, 'index.html'), 'w').write(h)
