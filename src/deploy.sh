#!/bin/sh
# 사용법: 저장소 루트에서  sh src/deploy.sh "커밋 메시지"
# src/ 안에서 빌드 → 루트의 index.html·news.html·go.html·version.txt 갱신 → push
set -e
R=$(cd "$(dirname "$0")/.." && pwd); B=/tmp/brief_build
rm -rf $B && mkdir -p $B/gh && cp $R/src/*.py $R/src/*.css $B/ && cp $R/config.js $B/gh/ 2>/dev/null || true
cp $R/weeks.json $B/ 2>/dev/null || true
cd $B && python3 gen2.py >/dev/null && python3 post.py && python3 monthly.py && python3 annual.py && python3 period.py
python3 - <<'P'
v=open('gh/version.txt').read().strip(); h=open('index.html').read()
vc="<script>{const V='"+v+"';try{fetch('version.txt?t='+Date.now(),{cache:'no-store'}).then(r=>r.ok?r.text():'').then(t=>{t=(t||'').trim();if(t&&t!==V&&new URLSearchParams(location.search).get('v')!==t)location.replace(location.pathname+'?v='+t+location.hash)}).catch(()=>{})}catch(e){}}</script>"
open('gh/index.html','w').write(h.replace('<head>','<head>'+vc,1))
P
cp gh/index.html gh/news.html gh/go.html gh/version.txt annual.html quarter.html half.html $R/ && cp -r quarters halves $R/
W=$(python3 -c "import re;print(re.search(r\"WEEK_ID='([^']+)'\",open('gen2.py').read()).group(1))")
mkdir -p $R/artifact && cp index.html news.html weeks.json annual.html quarter.html half.html $R/artifact/ && cp -r quarters halves $R/artifact/ && cp weeks.json $R/
python3 archive.py gh $R/weeks/$W && python3 archive.py . $R/artifact/weeks/$W
M=$(python3 -c "import re;print(re.search(r\"MONTHS = \\[\\('([^']+)'\",open('monthly.py').read()).group(1))")
Y=$(python3 -c "import re;print(re.search(r\"YEAR_ID = '([^']+)'\",open('annual.py').read()).group(1))")
python3 archive_page.py monthly.html $R/months/$M && python3 archive_page.py monthly.html $R/artifact/months/$M
python3 archive_page.py annual.html $R/years/$Y && python3 archive_page.py annual.html $R/artifact/years/$Y
python3 nav_fix.py $R && python3 month_menu.py $R   # 월간 탭 기본 화면 = 가장 최근 확정된 달, 진행 중인 달은 선택 상자로
cd $R && git add -A && git -c user.name=yongbin-cho -c user.email=yongbin-cho@users.noreply.github.com commit -qm "${1:-update}" && git -c push.negotiate=true push 2>&1 | tail -1
