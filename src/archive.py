# 현재 주차 화면을 weeks/<WEEK_ID>/ 에 보관 (드롭다운에서 지난 주차 열람용)
import os, re, sys
src, dst = sys.argv[1], sys.argv[2]   # 예: gh  ->  저장소/weeks/2026-12-3
os.makedirs(dst, exist_ok=True)
import shutil
if os.path.exists(os.path.join(src,'go.html')): shutil.copy(os.path.join(src,'go.html'),os.path.join(dst,'go.html'))  # 그 주 기사 번호용
for f in ('index.html','news.html'):
    h=open(os.path.join(src,f)).read()
    h=h.replace('<html lang="ko"','<html lang="ko" data-root="../../"',1)
    h=re.sub(r"<script>\{const V='\d+';.*?</script>","",h,count=1,flags=re.S)
    h=h.replace('src="config.js','src="../../config.js')
    open(os.path.join(dst,f),'w').write(h)
