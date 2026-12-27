# 주차 드롭다운: weeks.json(최신 주차가 맨 앞) 갱신 + 페이지에 넣을 스크립트
import json
def update(week_id, label, path='weeks.json'):
    try: L=json.load(open(path))
    except Exception: L=[]
    L=[{**w,'label':w['label'].replace(' (진행 중)','')} for w in L if w['id']!=week_id]+[{'id':week_id,'label':label}]
    L.sort(key=lambda w:[int(x) for x in w['id'].split('-')],reverse=True)
    open(path,'w').write(json.dumps(L,ensure_ascii=False))
    return L
JS=r"""<script>(function(){const s=document.getElementById('wkSel');if(!s)return;const R=document.documentElement.dataset.root||'';const cur=s.value;const pg=/news\.html$/.test(location.pathname)?'news.html':'index.html';
function fill(L){s.innerHTML='';L.forEach(w=>{const o=document.createElement('option');o.value=w.id;o.textContent=w.label;if(w.id===cur)o.selected=true;s.appendChild(o)})}
fill(__WEEKS__);
try{fetch(R+'weeks.json?t='+Date.now(),{cache:'no-store'}).then(r=>r.ok?r.json():null).then(L=>{if(L&&L.length)fill(L)}).catch(()=>{})}catch(e){}
s.addEventListener('change',()=>{const id=s.value,latest=s.options[0].value;location.href=(id===latest?R:R+'weeks/'+id+'/')+pg})})();</script>"""
def script(L): return JS.replace('__WEEKS__',json.dumps(L,ensure_ascii=False))
