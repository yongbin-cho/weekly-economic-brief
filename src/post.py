from bs4 import BeautifulSoup
p='index.html'; soup=BeautifulSoup(open(p).read(),'html.parser')
for t in soup.select('table'):
    hs=[]
    for th in t.select('thead th'):
        sp=th.find('span'); main=th.find(string=True,recursive=False) or ''
        main=main.strip()
        lab=f"{main}일({sp.get_text()})" if sp and sp.get_text() and main.isdigit() else (main if not sp else f"{main}")
        if th.find('br'): lab=th.get_text(' ',strip=True)
        hs.append(lab or th.get_text(' ',strip=True))
    ncol=len(hs)
    for tr in t.select('tbody tr'):
        cells=tr.find_all(['th','td'],recursive=False)
        off=ncol-len(cells)  # rowspan rows missing first col
        for i,c in enumerate(cells):
            if c.name=='td': c['data-l']=hs[i+off] if 0<=i+off<ncol else ''
open(p,'w').write(str(soup))
