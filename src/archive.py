# 현재 주차 화면을 weeks/<WEEK_ID>/ 에 보관 (드롭다운에서 지난 주차 열람용)
import os, re, sys
src, dst = sys.argv[1], sys.argv[2]   # 예: gh  ->  저장소/weeks/2026-12-3
os.makedirs(dst, exist_ok=True)
import shutil
if os.path.exists(os.path.join(src,'go.html')): shutil.copy(os.path.join(src,'go.html'),os.path.join(dst,'go.html'))  # 그 주 기사 번호용
for f in ('index.html','news.html'):
    h=open(os.path.join(src,f)).read()
    h=h.replace('<html lang="ko"','<html lang="ko" data-root="../../"',1)
    if "<script>{const V='" not in h:  # 새 버전 확인 스크립트가 없으면 넣음
        v=open(os.path.join(src,'version.txt')).read().strip() if os.path.exists(os.path.join(src,'version.txt')) else open(os.path.join(src,'gh','version.txt')).read().strip()
        h=h.replace('<head>',"<head><script>{const V='"+v+"';try{fetch('version.txt?t='+Date.now(),{cache:'no-store'}).then(r=>r.ok?r.text():'').then(t=>{t=(t||'').trim();if(t&&t!==V&&new URLSearchParams(location.search).get('v')!==t)location.replace(location.pathname+'?v='+t+location.hash)}).catch(()=>{})}catch(e){}}</script>",1)
    h=h.replace("fetch('version.txt?","fetch('../../version.txt?",1)  # 지난 주차도 새 버전이면 자동 새로고침
    h=h.replace('src="config.js','src="../../config.js')
    for _p in ('index.html','monthly.html','quarter.html','half.html','annual.html'): h=h.replace(f'<a href="{_p}">',f'<a href="../../{_p}">')  # 기간 전환은 루트
    open(os.path.join(dst,f),'w').write(h)
