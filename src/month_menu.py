# 월간 보관본(months/<월>/)의 선택 상자를 MONTHS 목록으로 맞추고,
# '월간' 탭 기본 화면(monthly.html)은 DEFAULT_MONTH(진행 중인 달, 없으면 가장 최근 확정된 달) 화면으로 만듦
# 사용법(빌드 폴더에서): python3 month_menu.py <저장소 루트>
import os, re, sys, html
R = sys.argv[1]
mp = open('monthly.py').read()
MONTHS = eval(re.search(r"MONTHS = (\[.*?\])", mp).group(1))
DEFAULT = re.search(r"DEFAULT_MONTH = '([^']+)'", mp).group(1)
ver = open('gh/version.txt').read().strip()
for base in (R, os.path.join(R, 'artifact')):
    for mid, _ in MONTHS:
        p = os.path.join(base, 'months', mid, 'index.html')
        if not os.path.exists(p): continue
        h = open(p).read()
        opts = ''.join(f'<option value="{m}"{" selected" if m == mid else ""}>{html.escape(l)}</option>' for m, l in MONTHS)
        h = re.sub(r'(<select[^>]*id="wkSel"[^>]*>).*?(</select>)', lambda x: x.group(1) + opts + x.group(2), h, count=1, flags=re.S)
        h = re.sub(r"location\.href=m==='[^']+'\?", f"location.href=m==='{DEFAULT}'?", h, count=1)
        h = re.sub(r"const V='[^']*'", f"const V='{ver}'", h, count=1)
        open(p, 'w').write(h)
    d = open(os.path.join(base, 'months', DEFAULT, 'index.html')).read()
    d = d.replace(' data-root="../../"', '', 1).replace('../../', '')
    open(os.path.join(base, 'monthly.html'), 'w').write(d)
print('month menu:', [m for m, _ in MONTHS], 'default', DEFAULT)
