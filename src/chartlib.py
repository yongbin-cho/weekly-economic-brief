# 지표 흐름 그래프 + 주요 사건 번호 표시 (월간·연간 공용)
import html
E = html.escape
NUMS = '①②③④⑤⑥⑦⑧⑨⑩⑪⑫'
MISS = []

def _fmt(v, dp):   # 표·카드와 같은 반올림(5는 올림)
    from decimal import Decimal, ROUND_HALF_UP
    x = float(Decimal(str(abs(v))).quantize(Decimal(1).scaleb(-dp), rounding=ROUND_HALF_UP))
    return ('△' if v < 0 and x != 0 else '') + f"{x:,.{dp}f}"   # 음수는 △ 표기(사용자 지정)

def _w(s, px):  # 글자 폭 대략 계산
    return sum(px if ord(c) > 255 else px * 0.58 for c in s)

def chart(title, unit, pts, events, dp=1, every=1, bar_label='등락률', mode='pct', marks=(), line_label='종가', base='prev', bars=None, bar_unit=None, extra=None):
    """미니멀 그래프: 가는 선(종가) + 옅은 막대(기간 등락) + 사건 각주 + 주요 시점 값.
    pts: [(라벨, 값)], events: [(라벨, 'up'|'dn'|'', 첫 줄, 둘째 줄)]"""
    vals = [v for _, v in pts]; n = len(pts)
    b = (lambda i: vals[0]) if base == 'first' else (lambda i: vals[i - 1])   # first: 첫 값(전년말) 대비 누적
    if mode == 'pct': chg = [None] + [(vals[i] / b(i) - 1) * 100 for i in range(1, n)]; bu = '%'
    elif mode == 'bp': chg = [None] + [(vals[i] - b(i)) * 100 for i in range(1, n)]; bu = 'bp'
    elif mode == 'pp': chg = [None] + [round(vals[i] - b(i), 4) for i in range(1, n)]; bu = '%p'
    else: chg = [None] + [vals[i] - b(i) for i in range(1, n)]; bu = '원'
    if bars is not None:   # 막대 값을 직접 지정(예: 부동산원이 발표한 월간·주간 변동률)
        chg = [None] + list(bars); bu = bar_unit or bu
    # extra: 같은 그래프에 겹쳐 그릴 두 번째 선 {'name': 범례 이름, 'vals': 값, 'bars': 막대 값}
    #        이때 막대는 출처별 색으로 나란히, 사건 튜플 5번째 값이 1이면 두 번째 선의 점에 붙음
    ex = extra or None
    allv = vals + (ex['vals'] if ex else [])
    sv = lambda e: ex['vals'] if (ex and len(e) > 4 and e[4] == 1) else vals
    marks = [m if isinstance(m, tuple) else (m, '') for m in marks]
    same = {l for l, g in marks if g == l}
    idx = {lab: i for i, (lab, _) in enumerate(pts)}
    evs = sorted([e for e in events if e[0] in idx], key=lambda e: idx[e[0]])
    num = {id(e): k + 1 for k, e in enumerate(events)}

    def hit(b, boxes):
        return any(b[0] < o[2] and o[0] < b[2] and b[1] < o[3] and o[1] < b[3] for o in boxes)

    def build(W, PB, BT, BB, fs, callout, top):
        L, R = 56, (60 if mode == 'pp' else 44)   # %p 표기는 오른쪽 여백을 조금 더
        T = top + 26
        H = BB + 34
        lo, hi = min(allv), max(allv); pad = (hi - lo) * 0.06 or 1; lo -= pad * (1 if callout else 3); hi += pad
        X = lambda i: L + (W - L - R) * (i + 0.5) / n
        Y = lambda v: T + (PB - T) * (1 - (v - lo) / (hi - lo))
        m = max([abs(c) for c in chg[1:]] + ([abs(c) for c in ex['bars']] if ex else [])) or 1; z = (BT + BB) / 2
        ms = (f'{m:.2f}'.rstrip('0').rstrip('.') if mode == 'pp' else f'{m:.0f}')
        BY = lambda c: z - (BB - BT) / 2 * c / m
        s = f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="{E(title)} 추이">'
        # 축: 최고·최저 값만, 선은 기준선 하나
        for v in (max(allv), min(allv)):
            y = Y(v); s += f'<text class="ax" x="{L-10}" y="{y+4:.1f}" text-anchor="end">{_fmt(v, dp)}</text><line class="tk" x1="{L-6}" x2="{L-2}" y1="{y:.1f}" y2="{y:.1f}"/>'
        if bar_label is not None:   # bar_label=None이면 막대 없이 선만
            s += f'<line class="z" x1="{L}" x2="{W-R}" y1="{z:.1f}" y2="{z:.1f}"/>'
            s += f'<text class="ax" x="{W-R+8}" y="{BT+4:.1f}">+{ms}{bu}</text><text class="ax" x="{W-R+8}" y="{BB+4:.1f}">△{ms}{bu}</text>'
        bw = max(1.6, (W - L - R) / n * 0.38)
        if ex and bar_label is not None:   # 두 출처: 출처별 색 막대를 나란히
            w2 = min(bw * 0.8, 22 if callout else 10)
            for i in range(1, n):
                for k, (c, cl) in enumerate(((chg[i], 's1'), (ex['bars'][i - 1], 's2'))):
                    if c is None: continue
                    y = BY(c); x0 = X(i) - w2 - 0.6 if k == 0 else X(i) + 0.6
                    s += f'<rect class="br {cl}" x="{x0:.1f}" y="{min(y, z):.1f}" width="{w2:.1f}" height="{max(abs(y-z), .6):.1f}"/>'
        for i, c in enumerate(chg):
            if ex or c is None or bar_label is None: continue
            y = BY(c)
            s += f'<rect class="br {"up" if c > 0 else "dn"}" x="{X(i)-bw/2:.1f}" y="{min(y, z):.1f}" width="{bw:.1f}" height="{max(abs(y-z), .6):.1f}"/>'
        for i, (lab, _) in enumerate(pts):
            if not callout and lab in same and not ex: continue   # 휴대폰: 값 위에 같은 시점 이름이 있으면 아래 축 글자는 생략
            if (i % every == 0 and n - 1 - i >= every / 2) or i == n - 1:
                s += f'<text class="ax" x="{X(i):.1f}" y="{H-8}" text-anchor="middle">{E(lab)}</text>'
        if ex: s += '<polyline class="ln s2" points="' + ' '.join(f'{X(i):.1f},{Y(v):.1f}' for i, v in enumerate(ex['vals'])) + '"/>'
        s += '<polyline class="ln" points="' + ' '.join(f'{X(i):.1f},{Y(v):.1f}' for i, v in enumerate(vals)) + '"/>'
        boxes = []; fg = ''
        # 사건 각주
        if callout:
            # 각주는 그래프 왼쪽 끝(0)부터 오른쪽 끝(W)까지 넓게 쓰고, 줄 수는 가장 적게
            G, LO, HI = 18, 2.0, W - 2.0
            _wl = lambda t, px: sum(px * (0.3 if c == ' ' else 0.92 if ord(c) > 255 and c not in '·△' else 0.56) for c in t)   # 실제 글꼴 폭에 맞춘 추정
            items = [(e, X(idx[e[0]]), Y(sv(e)[idx[e[0]]]), max(_wl(e[2], 13), _wl(e[3], 12)) + 12) for e in evs]
            def place(row):   # 한 줄 안에서 원래 위치에 최대한 가깝게, 겹치지 않게
                c = [min(max(x, LO + w / 2), HI - w / 2) for _, x, _, w in row]
                for j in range(1, len(row)): c[j] = max(c[j], c[j-1] + (row[j-1][3] + row[j][3]) / 2 + G)
                if row: c[-1] = min(c[-1], HI - row[-1][3] / 2)
                for j in range(len(row) - 2, -1, -1): c[j] = min(c[j], c[j+1] - (row[j][3] + row[j+1][3]) / 2 - G)
                ok = not row or c[0] - row[0][3] / 2 >= LO - .5
                return ok, c
            import itertools
            best = None
            for k in range(1, 6):   # 줄 수가 가장 적은 배치 중, 각주가 제 점에서 가장 덜 벗어나는 배치
                combos = itertools.product(range(k), repeat=len(items)) if k ** len(items) <= 60000 else [[j % k for j in range(len(items))]]
                for a in combos:
                    if k > 1 and len(set(a)) < k: continue
                    rows = [[it for it, q in zip(items, a) if q == r] for r in range(k)]
                    res = [place(r) for r in rows]
                    if not all(ok for ok, _ in res): continue
                    cost = sum(abs(cx - it[1]) for r, (_, c) in zip(rows, res) for it, cx in zip(r, c))
                    pl = [(r, it, cx) for r, (_, c) in enumerate(res) for it, cx in zip(rows[r], c)]
                    for r, it, cx in pl:   # 연결선이 아래 줄 각주 글자를 지나가면 크게 감점
                        y0, x1, y1 = 14 + r * 40 + 24, it[1], it[2]
                        for r2, it2, cx2 in pl:
                            if r2 <= r: continue
                            ya, yb = 14 + r2 * 40 - 13, 14 + r2 * 40 + 22
                            xs = [cx + (x1 - cx) * (yy - y0) / ((y1 - y0) or 1) for yy in (ya, yb)]
                            if min(xs) < cx2 + it2[3] / 2 and max(xs) > cx2 - it2[3] / 2: cost += 600
                    segs = [(cx, 14 + r * 40 + 24, it[1], it[2]) for r, it, cx in pl]
                    for i1 in range(len(segs)):   # 연결선끼리 엇갈리면 감점
                        for i2 in range(i1 + 1, len(segs)):
                            (a1, b1, c1, d1), (a2, b2, c2, d2) = segs[i1], segs[i2]
                            den = (c1 - a1) * (d2 - b2) - (d1 - b1) * (c2 - a2)
                            if abs(den) < 1e-9: continue
                            t = ((a2 - a1) * (d2 - b2) - (b2 - b1) * (c2 - a2)) / den; u = ((a2 - a1) * (d1 - b1) - (b2 - b1) * (c1 - a1)) / den
                            if 0 < t < 1 and 0 < u < 1: cost += 300
                    if best is None or cost < best[0]: best = (cost, k, rows, [c for _, c in res])
                if best: break
            if best is None:
                rows = [items[j::5] for j in range(5)]; best = (0, 5, rows, [place(r)[1] for r in rows])
            _, used, rows, cs = best
            for r, (row, c) in enumerate(zip(rows, cs)):
                for (e, x, y, w), cx in zip(row, c):
                    lab, d, l1, l2 = e[:4]
                    ly = 14 + r * 40
                    # 양 끝에 닿은 설명은 글자 끝을 그래프 끝(범례 오른쪽 끝·왼쪽 끝)에 정확히 맞춤
                    w1, w2 = _wl(l1, 13), _wl(l2, 12)
                    if cx + w / 2 >= HI - .5:   # 오른쪽 끝: 긴 줄의 끝을 그래프 오른쪽 끝에 맞추고, 짧은 줄은 그 가운데에
                        a1, x1_, a2, x2_ = (('end', HI, 'middle', HI - w1 / 2) if w1 >= w2 else ('middle', HI - w2 / 2, 'end', HI))
                    elif cx - w / 2 <= LO + .5:
                        a1, x1_, a2, x2_ = (('start', LO, 'middle', LO + w1 / 2) if w1 >= w2 else ('middle', LO + w2 / 2, 'start', LO))
                    else: a1, x1_, a2, x2_ = 'middle', cx, 'middle', cx
                    boxes += [(cx - w / 2, ly - 13, cx + w / 2, ly + 22), (x - 7, y - 7, x + 7, y + 7)]
                    s += f'<line class="ld" x1="{x:.1f}" y1="{y-5:.1f}" x2="{cx:.1f}" y2="{ly+24:.1f}"/>'
                    fg += (f'<circle class="rg {d}" cx="{x:.1f}" cy="{y:.1f}" r="4"/>'
                           f'<text class="t1 {d}" x="{x1_:.1f}" y="{ly:.1f}" text-anchor="{a1}">{E(l1)}</text>'
                           f'<text class="t2" x="{x2_:.1f}" y="{ly+16:.1f}" text-anchor="{a2}">{E(l2)}</text>')
            build.used = used
        else:
            boxes += [(X(idx[e[0]]) - 5, Y(sv(e)[idx[e[0]]]) - 5, X(idx[e[0]]) + 5, Y(sv(e)[idx[e[0]]]) + 5) for e in evs]   # 사건 점끼리 가리지 않게
            for e in evs:
                lab, d, l1, l2 = e[:4]; i = idx[lab]; x, y = X(i), Y(sv(e)[i])
                # 번호 원 자리: 위 → (값 자리가 없던 점은 왼쪽 먼저) → 다른 번호 원과 겹치지 않는 곳
                opts = [(0, -17), (-17, 0), (17, 0), (-14, -14), (14, -14), (0, 17), (-17, -24), (17, -24)]
                if lab in build.left: opts = [(-17, 0)] + opts
                for dx, dy in opts:
                    cx, cy = x + dx, y + dy
                    bb_ = (cx - 10, cy - 10, cx + 10, cy + 10)
                    if bb_[1] >= 2 and bb_[0] >= 2 and bb_[2] <= W - 2 and not hit(bb_, boxes): break
                else:
                    dx, dy = opts[0]; cx, cy = x + dx, y + dy
                boxes += [(cx - 10, cy - 10, cx + 10, cy + 10), (x - 4, y - 4, x + 4, y + 4)]
                L_ = (dx * dx + dy * dy) ** .5 or 1; ux, uy = dx / L_, dy / L_
                fg += (f'<line class="ld" x1="{x+ux*3:.1f}" y1="{y+uy*3:.1f}" x2="{cx-ux*8:.1f}" y2="{cy-uy*8:.1f}"/><circle class="rg {d}" cx="{x:.1f}" cy="{y:.1f}" r="3"/>'
                       f'<circle class="bb {d}" cx="{cx:.1f}" cy="{cy:.1f}" r="8"/><text class="bn {d}" x="{cx:.1f}" y="{cy+3.8:.1f}" text-anchor="middle">{num[id(e)]}</text>')
        # 주요 시점 값 (각주·점과 겹치지 않는 자리로)
        vfs = fs - 2; evl = {e[0] for e in evs}
        vfs, tfs = (11.5, 10) if callout else (10.5, 9)   # CSS .vm·.vt 글자 크기와 같게(휴대폰은 .mo 규칙)
        segs_ = [(X(i), Y(v_[i]), X(i + 1), Y(v_[i + 1])) for v_ in ([vals] + ([ex['vals']] if ex else [])) for i in range(n - 1)]
        def on_line(bx):   # 값 글자가 선(종가 선)과 겹치는지
            x0, y0, x1, y1 = bx[0] - 1, bx[1] - 1, bx[2] + 1, bx[3] + 1
            for ax, ay, cx_, cy_ in segs_:
                for k in range(21):
                    px, py = ax + (cx_ - ax) * k / 20, ay + (cy_ - ay) * k / 20
                    if x0 < px < x1 and y0 < py < y1: return True
            return False
        mk_use = [marks[0], marks[-1]] if (ex and not callout and marks) else marks   # 두 출처 휴대폰: 처음·마지막 값만
        evl_s = [{e[0] for e in evs if not (len(e) > 4 and e[4] == 1)}, {e[0] for e in evs if len(e) > 4 and e[4] == 1}]
        groups = [(vals, mk_use, '', evl_s[0])] + ([(ex['vals'], [(l, '') for l, _ in mk_use[1:]], ' s2', evl_s[1])] if ex else [])
        for sv_, mlist, cls, evset in groups:
          for lab, tag in mlist:
            if lab not in idx: continue
            i = idx[lab]; x, y = X(i), Y(sv_[i]); txt = _fmt(sv_[i], dp)
            w = max(_w(txt, vfs), _w(tag, tfs)) + 4; th = (tfs + 3) if tag else 0   # 시점 이름 줄 높이
            lo_x, hi_x = L - 4 + w / 2, W - R + 4 - w / 2
            cands = [(dx, dy, strict) for strict in (True, False) for dx, dy in ((0, 16 + th), (0, -9), (w / 2 + 6, 4 + th / 2), (-w / 2 - 6, 4 + th / 2), (0, 30 + th), (0, -24),
                           (0, 44 + th), (0, -39), (w / 2 + 6, -14), (-w / 2 - 6, -14), (w / 2 + 6, 22 + th), (-w / 2 - 6, 22 + th),
                           (0, 58 + th), (0, -54), (w / 2 + 6, -30), (-w / 2 - 6, -30),
                           (0, -69), (0, 72 + th), (w / 2 + 6, -46), (-w / 2 - 6, -46), (w / 2 + 6, 38 + th), (-w / 2 - 6, 38 + th),
                           (w + 8, -14), (-w - 8, -14), (w + 8, 22 + th), (-w - 8, 22 + th), (w / 2 + 6, -62), (-w / 2 - 6, -62))]
            if ex:   # 두 출처: 그 시점 값이 더 높은 쪽 글자는 점 위, 낮은 쪽 글자는 점 아래를 먼저 찾음
                oth = (ex['vals'] if cls == '' else vals)[i]
                if oth is not None and sv_[i] != oth:
                    up = sv_[i] > oth
                    cands.sort(key=lambda c: (not c[2], (c[1] >= 0) if up else (c[1] <= 0)))
            for dx, dy, strict in cands:   # 먼저 선과 겹치지 않는 자리를 찾고, 없으면 선과 겹쳐도 되는 자리
                dx = min(max(x + dx, lo_x), hi_x) - x   # 양 끝 값은 그래프 안쪽으로 밀어 넣음
                bx = (x + dx - w / 2, y + dy - vfs - th, x + dx + w / 2, y + dy + 3)
                if bx[1] >= (T - 24 if callout else 2) and bx[3] <= PB + 14 and not hit(bx, boxes) and not (strict and on_line(bx)):
                    boxes.append(bx)
                    if not strict: build.loose.append(lab)
                    fg += (f'<circle class="vd{cls}" cx="{x:.1f}" cy="{y:.1f}" r="2"/>' if lab not in evset else '')
                    if tag: fg += f'<text class="vt" x="{x+dx:.1f}" y="{y+dy-vfs-1.5:.1f}" text-anchor="middle">{E(tag)}</text>'
                    fg += f'<text class="vm{cls}" x="{x+dx:.1f}" y="{y+dy:.1f}" text-anchor="middle">{txt}</text>'
                    break
            else:
                build.miss.append(lab)
        return s + fg + '</svg>'

    build.used = 0; build.miss = []; build.left = set(); build.loose = []
    build(1000, 0, 0, 0, 14, True, 0)
    top = 14 + build.used * 40
    build.miss = []
    nb = 10 if bar_label is None else 0   # 막대가 없으면 막대 자리를 접음
    pc = build(1000, top + 26 + 150, top + 26 + (160 if nb else 168), top + 26 + (160 if nb else 216), 14, True, top)
    miss_pc = list(build.miss); build.miss = []
    mh = 120 + (60 if len(marks) > 8 else 30 if marks else 0)   # 값 표시가 많으면 휴대폰 그래프를 더 높게
    build.loose = []
    mo = build(420, 26 + mh, 26 + mh + (10 if nb else 16), 26 + mh + (10 if nb else 56), 12, False, 0)
    mt = 0
    if build.loose or build.miss:   # 값 글자 자리가 없거나 선을 피할 자리가 없으면 그래프 위쪽에 여백을 더 두고 다시 그림
        for mt in (24, 48):
            build.loose = []; build.miss = []
            mo = build(420, 26 + mt + mh, 26 + mt + mh + (10 if nb else 16), 26 + mt + mh + (10 if nb else 56), 12, False, mt)
            if not build.loose and not build.miss: break
    evlabs = {e[0] for e in events}
    if set(build.miss) & evlabs:   # 사건 시점 값이 가려지면 그 번호 원을 왼쪽으로 옮겨 다시 그림
        build.left = set(build.miss) & evlabs; build.miss = []
        mo = build(420, 26 + mt + mh, 26 + mt + mh + (10 if nb else 16), 26 + mt + mh + (10 if nb else 56), 12, False, mt)
        build.left = set()
    if miss_pc or build.miss: MISS.append((title, miss_pc, list(build.miss)))   # 자리를 못 찾은 값 표시(점검용)
    lis = ''.join(f'<li><span class="no {d}">{k+1}</span><div><b>{E(l1)}</b><p>{E(l2)}</p></div></li>' for k, (lab, d, l1, l2, *_) in enumerate(events))
    lg = (f'<div class="lg"><i class="lgl"></i>{E(line_label)}' + (f'<i class="lgl s2"></i>{E(ex["name"])}' if ex else '')
          + (f'<i class="lgb"></i>{E(bar_label)}' if bar_label is not None else '') + '</div>')
    return (f'<div class="fc"><div class="fh"><h3>{E(title)}<span class="hu">{E(unit)}</span></h3>{lg}</div>'
            f'<div class="pc">{pc}</div><div class="mo">{mo}<ol class="evl">{lis}</ol></div></div>')

def section(id_, num, title, note, charts, pre=''):
    return (f'<section class="card" id="{id_}"><header class="sh"><span class="sn">{num}</span><h2>{title}</h2></header>' +
            (f'<p class="note fl">{E(note)}</p>' if note else '') + pre + f'<div class="flowg">{"".join(charts)}</div></section>')

CSS = '''
.flowg{display:grid;grid-template-columns:1fr;gap:0;margin-top:6px}
.fc{padding:26px 0 30px;border-top:1px solid var(--bd2)}.fc:first-child{border-top:0}
.fc .fh{display:flex;align-items:baseline;justify-content:space-between;gap:12px;margin-bottom:6px}
.fc h3{font-size:15px;font-weight:700;margin:0;letter-spacing:.2px}.fc h3 .hu{font-size:11px;font-weight:400;color:var(--tm);margin-left:8px;letter-spacing:.4px}
.fc .lg{font-size:11px;color:var(--tm);display:flex;align-items:center;gap:6px;letter-spacing:.3px}
.fc .lgl{display:inline-block;width:16px;height:1.4px;background:var(--tx)}.fc .lgb{display:inline-block;width:4px;height:9px;background:var(--tm);opacity:.35;margin-left:10px}
.fc svg{width:100%;height:auto;display:block;overflow:visible}
.fc .ax{fill:var(--tm);font-size:11px;letter-spacing:.3px}.fc .tk{stroke:var(--tm);stroke-width:1}.fc .z{stroke:var(--tm);stroke-width:.8;opacity:.35}
.fc .ln{fill:none;stroke:var(--tx);stroke-width:1.4;stroke-linejoin:round;stroke-linecap:round}
.fc .br.up{fill:var(--up);opacity:.22}.fc .br.dn{fill:var(--dn);opacity:.22}
.fc .ld{stroke:var(--bd);stroke-width:.8}
.fc .rg{fill:var(--bg);stroke:var(--tx);stroke-width:1.3}.fc .rg.up{stroke:var(--up)}.fc .rg.dn{stroke:var(--dn)}
.fc .t1{font-size:13px;font-weight:600;fill:var(--tx);letter-spacing:.2px}
.fc .t1,.fc .t2{paint-order:stroke;stroke:var(--bg);stroke-width:5px;stroke-linejoin:round}.fc .t1.up{fill:var(--up)}.fc .t1.dn{fill:var(--dn)}
.fc .t2{font-size:12px;fill:var(--tm)}
.fc .vd{fill:var(--tx)}.fc .vm{font-size:11.5px;fill:var(--tx);font-weight:500;paint-order:stroke;stroke:var(--bg);stroke-width:4px;stroke-linejoin:round}
.fc .vt{font-size:10px;fill:var(--tm);paint-order:stroke;stroke:var(--bg);stroke-width:4px;stroke-linejoin:round;letter-spacing:.2px}
.fc .mo .vm{font-size:10.5px;stroke-width:3.5px}.fc .mo .vt{font-size:9px;stroke-width:3.5px}
.fc .bb{fill:var(--tx)}.fc .bb.up{fill:var(--up)}.fc .bb.dn{fill:var(--dn)}.fc .rg.up,.fc .rg.dn{fill:var(--bg)}
.fc .bn{fill:var(--bg);font-size:10.5px;font-weight:700}
.fc .mo{display:none}
@media(max-width:767px){html:not(.pcview) .fc .pc{display:none}html:not(.pcview) .fc .mo{display:block}html:not(.pcview) .fc .fh{flex-direction:column;align-items:flex-start;gap:4px}}
.mxg{display:grid;grid-template-columns:repeat(3,1fr);gap:0 28px;margin-top:6px}
.mx{padding:16px 0 18px;border-top:1px solid var(--bd)}
.mxh{display:flex;align-items:baseline;gap:8px;flex-wrap:wrap}.mxh b{font-size:14.5px;font-weight:700}.mxh i{font-style:normal;font-size:11.5px;color:var(--tm);margin-left:auto}
.mxc{font-size:11px;color:var(--tm);border:1px solid var(--bd);border-radius:4px;padding:1px 6px;letter-spacing:.3px}
.mxv{display:flex;align-items:baseline;gap:10px;margin-top:8px}.mxv .v{font-size:22px;font-weight:700;color:var(--tx)}
.mxv .p{font-size:12.5px;color:var(--tm)}
.mx p{margin:6px 0 0;font-size:13px;color:var(--tm);line-height:1.5}
.mxg>.mx:nth-child(-n+3){border-top:0}
.mxg.c4{grid-template-columns:repeat(4,1fr)}.mxg.c4>.mx:nth-child(4){border-top:0}
@media(max-width:1023px){html:not(.pcview) .mxg{grid-template-columns:repeat(2,1fr)}html:not(.pcview) .mxg>.mx:nth-child(3),html:not(.pcview) .mxg.c4>.mx:nth-child(4){border-top:1px solid var(--bd)}}
@media(max-width:600px){html:not(.pcview) .mxg{grid-template-columns:1fr}html:not(.pcview) .mxg>.mx:nth-child(2){border-top:1px solid var(--bd)}}
.evl{list-style:none;padding:0;margin:10px 0 0}
.evl li{display:grid;grid-template-columns:24px 1fr;gap:8px;padding:7px 0;border-top:1px solid var(--bd)}
.evl .no{width:20px;height:20px;border-radius:50%;background:var(--tx);color:var(--bg);font-size:12px;font-weight:700;display:flex;align-items:center;justify-content:center;margin-top:2px}
.evl .no.up{background:var(--up);color:var(--bg)!important}.evl .no.dn{background:var(--dn);color:var(--bg)!important}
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
    items = [('주간', 'index.html'), ('월간', 'monthly.html'), ('분기', 'quarter.html'), ('반기', 'half.html'), ('연간', 'annual.html')]
    return '<nav class="per" aria-label="기간">' + ''.join(
        f'<span class="on" aria-current="page">{t}</span>' if t == active else f'<a href="{root}{h}">{t}</a>' for t, h in items) + '</nav>'
