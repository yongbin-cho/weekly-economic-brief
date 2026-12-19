# 지표 흐름 그래프 + 주요 사건 번호 표시 (월간·연간 공용)
import html
E = html.escape
NUMS = '①②③④⑤⑥⑦⑧⑨⑩⑪⑫'

def _fmt(v, dp):
    return f"{v:,.{dp}f}"

def chart(title, unit, pts, events, dp=1, every=1):
    """pts: [(라벨, 값)], events: [(라벨, 'up'|'dn'|'', 제목 한 줄, 설명)] — 라벨이 pts에 있어야 점이 찍힘"""
    W, H, L, R, T, B = 480, 210, 48, 12, 18, 30
    xs = [v for _, v in pts]; lo, hi = min(xs), max(xs); pad = (hi - lo) * 0.12 or 1; lo -= pad; hi += pad
    n = len(pts)
    X = lambda i: L + (W - L - R) * i / (n - 1)
    Y = lambda v: T + (H - T - B) * (1 - (v - lo) / (hi - lo))
    s = f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="{E(title)} 추이">'
    for k in range(4):  # 가로 눈금
        v = lo + (hi - lo) * k / 3; y = Y(v)
        s += f'<line class="gl" x1="{L}" x2="{W-R}" y1="{y:.1f}" y2="{y:.1f}"/><text class="ax" x="{L-6}" y="{y+4:.1f}" text-anchor="end">{_fmt(v, dp if dp < 2 else 2)}</text>'
    for i, (lab, _) in enumerate(pts):
        if (i % every == 0 and n - 1 - i >= every / 2) or i == n - 1:
            s += f'<text class="ax" x="{X(i):.1f}" y="{H-8}" text-anchor="middle">{E(lab)}</text>'
    s += '<polyline class="ln" points="' + ' '.join(f'{X(i):.1f},{Y(v):.1f}' for i, (_, v) in enumerate(pts)) + '"/>'
    idx = {lab: i for i, (lab, _) in enumerate(pts)}
    lis = ''
    for k, (lab, d, head, why) in enumerate(events):
        no = NUMS[k]
        if lab in idx:
            i = idx[lab]; x, y = X(i), Y(pts[i][1])
            yy = y - 16 if y > T + 24 else y + 16
            s += (f'<g class="mk {d}"><line x1="{x:.1f}" x2="{x:.1f}" y1="{y:.1f}" y2="{yy:.1f}"/>'
                  f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3"/><circle class="b" cx="{x:.1f}" cy="{yy:.1f}" r="10"/>'
                  f'<text x="{x:.1f}" y="{yy+4.5:.1f}" text-anchor="middle">{k+1}</text></g>')
        lis += f'<li><span class="no {d}">{k+1}</span><div><b>{E(head)}</b><p>{E(why)}</p></div></li>'
    s += '</svg>'
    return f'<div class="fc"><h3>{E(title)}<span class="hu">({E(unit)})</span></h3>{s}<ol class="evl">{lis}</ol></div>'

def section(id_, num, title, note, charts, pre=''):
    return (f'<section class="card" id="{id_}"><header class="sh"><span class="sn">{num}</span><h2>{title}</h2></header>' +
            (f'<p class="note fl">{E(note)}</p>' if note else '') + pre + f'<div class="flowg">{"".join(charts)}</div></section>')

CSS = '''
.flowg{display:grid;grid-template-columns:1fr 1fr;gap:34px 40px;margin-top:14px}
@media(max-width:1060px){html:not(.pcview) .flowg{grid-template-columns:1fr;gap:30px}}
.fc h3{font-size:16px;font-weight:700;margin:0 0 6px}.fc h3 .hu{font-size:.7em;font-weight:400;color:var(--tm);margin-left:5px}
.fc svg{width:100%;height:auto;display:block;overflow:visible}
.fc .ax{fill:var(--tm);font-size:13px}.fc .gl{stroke:var(--bd2);stroke-width:1}
.fc .ln{fill:none;stroke:var(--tx);stroke-width:1.8;stroke-linejoin:round}
.fc .mk line{stroke:var(--tm);stroke-width:1}.fc .mk circle{fill:var(--tx)}.fc .mk .b{fill:var(--tx)}
.fc .mk.up circle,.fc .mk.up .b{fill:var(--up)}.fc .mk.dn circle,.fc .mk.dn .b{fill:var(--dn)}
.fc .mk text{fill:#fff;font-size:13px;font-weight:700}
.evl{list-style:none;padding:0;margin:12px 0 0}
.evl li{display:grid;grid-template-columns:24px 1fr;gap:8px;padding:8px 0;border-top:1px solid var(--bd2)}
.evl .no{width:20px;height:20px;border-radius:50%;background:var(--tx);color:var(--bg);font-size:12px;font-weight:700;display:flex;align-items:center;justify-content:center;margin-top:2px}
.evl .no.up{background:var(--up);color:#fff!important}.evl .no.dn{background:var(--dn);color:#fff!important}
.evl b{font-size:14px;font-weight:700}.evl p{margin:2px 0 0;font-size:13.5px;color:var(--tm);line-height:1.55}
.note.fl{margin-top:-2px}
.per{display:inline-flex;border:1px solid var(--bd);border-radius:8px;overflow:hidden;vertical-align:middle}
.per a,.per span{padding:5px 11px;font-size:13px;line-height:1.3;color:var(--tm);text-decoration:none;letter-spacing:.3px}
.per a+a,.per a+span,.per span+a{border-left:1px solid var(--bd)}
.per .on{background:var(--tx);color:var(--bg);font-weight:700}
.top .brand{visibility:visible!important}
@media(max-width:1060px){html:not(.pcview) .top .bar{grid-template-columns:auto auto 1fr}html:not(.pcview) .top .brand{display:block}html:not(.pcview) .top .mid{text-align:left}}
@media(max-width:400px){html:not(.pcview) .top .bar{grid-template-columns:auto auto;height:auto;padding:8px 0;row-gap:8px}html:not(.pcview) .top .mid{grid-column:1/-1;grid-row:2}}
@media(max-width:430px){.per a,.per span{padding:5px 8px;font-size:12px}#wkSel{padding:5px 22px 5px 8px;font-size:12px;background-position:right 6px center}.top .bar{gap:8px}.acts{gap:10px}.acts #viewBtn+#themeBtn{padding-left:10px}}
'''

def per(active, root=''):
    items = [('주간', 'index.html'), ('월간', 'monthly.html'), ('연간', 'annual.html')]
    return '<nav class="per" aria-label="기간">' + ''.join(
        f'<span class="on" aria-current="page">{t}</span>' if t == active else f'<a href="{root}{h}">{t}</a>' for t, h in items) + '</nav>'
