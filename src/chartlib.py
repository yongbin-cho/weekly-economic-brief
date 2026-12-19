# 지표 흐름 그래프 + 주요 사건 번호 표시 (월간·연간 공용)
import html
E = html.escape
NUMS = '①②③④⑤⑥⑦⑧⑨⑩⑪⑫'

def _fmt(v, dp):
    return f"{v:,.{dp}f}"

def _w(s, px):  # 글자 폭 대략 계산
    return sum(px if ord(c) > 255 else px * 0.58 for c in s)

def chart(title, unit, pts, events, dp=1, every=1, bar_label='등락률', mode='pct', marks=()):
    """막대(기간별 등락률, 오른쪽 축) + 선(종가, 왼쪽 축) + 사건 말풍선.
    pts: [(라벨, 값)], events: [(라벨, 'up'|'dn'|'', 첫 줄, 둘째 줄)]"""
    vals = [v for _, v in pts]; n = len(pts)
    if mode == 'pct': chg = [None] + [(vals[i] / vals[i - 1] - 1) * 100 for i in range(1, n)]; bu = '%'
    elif mode == 'bp': chg = [None] + [(vals[i] - vals[i - 1]) * 100 for i in range(1, n)]; bu = 'bp'
    else: chg = [None] + [vals[i] - vals[i - 1] for i in range(1, n)]; bu = '원'
    idx = {lab: i for i, (lab, _) in enumerate(pts)}
    def build(W, H, L, R, T, PB, BT, BB, fs, callout):
        lo, hi = min(vals), max(vals); pad = (hi - lo) * 0.08 or 1; lo -= pad; hi += pad
        X = lambda i: L + (W - L - R) * (i + 0.5) / n
        Y = lambda v: T + (PB - T) * (1 - (v - lo) / (hi - lo))
        m = max(abs(c) for c in chg[1:]) or 1; z = (BT + BB) / 2
        BY = lambda c: z - (BB - BT) / 2 * c / m
        s = f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="{E(title)} 추이">'
        for k in range(3):
            v = lo + (hi - lo) * k / 2; y = Y(v)
            s += f'<line class="gl" x1="{L}" x2="{W-R}" y1="{y:.1f}" y2="{y:.1f}"/><text class="ax" x="{L-8}" y="{y+4:.1f}" text-anchor="end">{_fmt(v, dp)}</text>'
        s += f'<line class="z" x1="{L}" x2="{W-R}" y1="{z:.1f}" y2="{z:.1f}"/><text class="ax r" x="{W-R+8}" y="{z+4:.1f}">0</text>'
        s += f'<text class="ax r" x="{W-R+8}" y="{BT+4:.1f}">+{m:.0f}{bu}</text><text class="ax r" x="{W-R+8}" y="{BB+4:.1f}">△{m:.0f}{bu}</text>'
        bw = max(2.0, (W - L - R) / n * 0.62)
        for i, c in enumerate(chg):
            if c is None: continue
            y = BY(c); cl = 'up' if c > 0 else 'dn'
            s += f'<rect class="br {cl}" x="{X(i)-bw/2:.1f}" y="{min(y, z):.1f}" width="{bw:.1f}" height="{abs(y-z):.1f}"/>'
        for i, (lab, _) in enumerate(pts):
            if (i % every == 0 and n - 1 - i >= every / 2) or i == n - 1:
                s += f'<text class="ax" x="{X(i):.1f}" y="{H-6}" text-anchor="middle">{E(lab)}</text>'
        s += '<polyline class="ln" points="' + ' '.join(f'{X(i):.1f},{Y(v):.1f}' for i, v in enumerate(vals)) + '"/>'
        for lab in marks:
            if lab not in idx: continue
            i = idx[lab]; x, y = X(i), Y(vals[i]); ty = y + 20 if y < PB - 22 else y - 12
            s += f'<g class="vm"><circle cx="{x:.1f}" cy="{y:.1f}" r="2.6"/><text x="{x:.1f}" y="{ty:.1f}" text-anchor="middle">{_fmt(vals[i], dp)}</text></g>'
        right = [L - 100.0] * 4; used = build.used
        order = sorted(range(len(events)), key=lambda k: idx.get(events[k][0], -1))
        for k in order:
            lab, d, l1, l2 = events[k]
            if lab not in idx: continue
            i = idx[lab]; x, y = X(i), Y(vals[i])
            if callout:
                w = max(_w(l1, fs + 1), _w(l2, fs)) + 10
                cands = []
                for r in range(4):
                    cx = max(x, right[r] + w / 2 + 10, L + w / 2); cx = min(cx, W - R - w / 2)
                    ok = cx - w / 2 >= right[r] + 10 - 0.5
                    cands.append((not ok, abs(cx - x) + r * 25, r, cx))
                _, _, r, cx = min(cands)
                right[r] = cx + w / 2; ly = 16 + r * 44; used[0] = max(used[0], r + 1)
                s += (f'<g class="co {d}"><line class="ld" x1="{x:.1f}" y1="{y-6:.1f}" x2="{cx:.1f}" y2="{ly+24:.1f}"/>'
                      f'<circle class="rg" cx="{x:.1f}" cy="{y:.1f}" r="5"/>'
                      f'<text class="t1" x="{cx:.1f}" y="{ly:.1f}" text-anchor="middle">{E(l1)}</text>'
                      f'<text class="t2" x="{cx:.1f}" y="{ly+17:.1f}" text-anchor="middle">{E(l2)}</text></g>')
            else:
                yy = y - 15 if y > T + 18 else y + 15
                s += (f'<g class="mk {d}"><line class="ld" x1="{x:.1f}" y1="{y:.1f}" x2="{x:.1f}" y2="{yy:.1f}"/><circle class="rg" cx="{x:.1f}" cy="{y:.1f}" r="3.5"/>'
                      f'<circle class="b" cx="{x:.1f}" cy="{yy:.1f}" r="9"/><text x="{x:.1f}" y="{yy+4:.1f}" text-anchor="middle">{k+1}</text></g>')
        return s + '</svg>'
    build.used = [0]; build(1000, 470, 64, 56, 200, 350, 370, 424, 14, True)
    dlt = 200 - (16 + build.used[0] * 44 + 22)
    pc = build(1000, 470 - dlt, 64, 56, 200 - dlt, 350 - dlt, 370 - dlt, 424 - dlt, 14, True)
    mo = build(420, 250, 46, 40, 20, 150, 168, 214, 12, False)
    lis = ''.join(f'<li><span class="no {d}">{k+1}</span><div><b>{E(l1)}</b><p>{E(l2)}</p></div></li>' for k, (lab, d, l1, l2) in enumerate(events))
    lg = f'<div class="lg"><span class="lgl"></span>종가<span class="lgb"></span>{E(bar_label)}</div>'
    return (f'<div class="fc"><h3>{E(title)}<span class="hu">({E(unit)})</span></h3>{lg}'
            f'<div class="pc">{pc}</div><div class="mo">{mo}<ol class="evl">{lis}</ol></div></div>')

def section(id_, num, title, note, charts, pre=''):
    return (f'<section class="card" id="{id_}"><header class="sh"><span class="sn">{num}</span><h2>{title}</h2></header>' +
            (f'<p class="note fl">{E(note)}</p>' if note else '') + pre + f'<div class="flowg">{"".join(charts)}</div></section>')

CSS = '''
.flowg{display:grid;grid-template-columns:1fr;gap:44px;margin-top:18px}
.fc h3{font-size:17px;font-weight:700;margin:0}.fc h3 .hu{font-size:.68em;font-weight:400;color:var(--tm);margin-left:5px}
.fc .lg{font-size:12px;color:var(--tm);margin:4px 0 2px;display:flex;align-items:center;gap:6px}
.fc .lgl{display:inline-block;width:18px;height:2px;background:var(--tx)}.fc .lgb{display:inline-block;width:8px;height:10px;background:var(--up);opacity:.35;margin-left:10px}
.fc svg{width:100%;height:auto;display:block;overflow:visible}
.fc .ax{fill:var(--tm);font-size:13px}.fc .gl{stroke:var(--bd2);stroke-width:1}.fc .z{stroke:var(--bd);stroke-width:1}
.fc .ln{fill:none;stroke:var(--tx);stroke-width:2;stroke-linejoin:round;stroke-linecap:round}
.fc .br.up{fill:var(--up);opacity:.28}.fc .br.dn{fill:var(--dn);opacity:.28}
.fc .ld{stroke:var(--tm);stroke-width:1;stroke-dasharray:3 3}
.fc .rg{fill:var(--bg);stroke:var(--tx);stroke-width:2}
.fc .co.up .rg{stroke:var(--up)}.fc .co.dn .rg{stroke:var(--dn)}
.fc .t1{font-size:15px;font-weight:700;fill:var(--tx)}.fc .co.up .t1{fill:var(--up)}.fc .co.dn .t1{fill:var(--dn)}
.fc .t2{font-size:14px;fill:var(--tm)}
.fc .mk .b{fill:var(--tx)}.fc .mk.up .b,.fc .mk.up .rg{fill:var(--up);stroke:var(--up)}.fc .mk.dn .b,.fc .mk.dn .rg{fill:var(--dn);stroke:var(--dn)}
.fc .mk text{fill:#fff;font-size:12px;font-weight:700}
.fc .vm circle{fill:var(--tx)}.fc .vm text{font-size:12.5px;fill:var(--tx);font-weight:600;paint-order:stroke;stroke:var(--bg);stroke-width:4px;stroke-linejoin:round}
.fc .mo{display:none}
@media(max-width:767px){html:not(.pcview) .fc .pc{display:none}html:not(.pcview) .fc .mo{display:block}}
.evl{list-style:none;padding:0;margin:10px 0 0}
.evl li{display:grid;grid-template-columns:24px 1fr;gap:8px;padding:7px 0;border-top:1px solid var(--bd2)}
.evl .no{width:20px;height:20px;border-radius:50%;background:var(--tx);color:var(--bg);font-size:12px;font-weight:700;display:flex;align-items:center;justify-content:center;margin-top:2px}
.evl .no.up{background:var(--up);color:#fff!important}.evl .no.dn{background:var(--dn);color:#fff!important}
.evl b{font-size:14px;font-weight:700}.evl p{margin:1px 0 0;font-size:13.5px;color:var(--tm);line-height:1.5}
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
