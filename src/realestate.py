# 서울 아파트 매매·전세 가격 추이 (월간·분기·반기·연간 공용)
# 출처: 한국부동산원 전국주택가격동향조사(월간, 매달 15일 전후 발표)·주간아파트가격동향(매주 목요일 발표)
# 선: 기간 시작점 대비 누적 변동률(월·주 상승률을 이어서 누적), 막대: 그 달(주) 발표 상승률
# KB부동산 월간 주택가격동향(매월 중순 조사 기준)도 같은 방식으로 나란히 그림
import math
import chartlib
E = chartlib.E

# ---- 월간: 서울 아파트 매매·전세가격지수 전월 대비 변동률(%) — 26년 1~11월 (12월분은 27/1/15 전후 발표) ----
M_LABEL = ['1월', '2월', '3월', '4월', '5월', '6월', '7월', '8월', '9월', '10월', '11월']
SALE = [1.07, 0.74, 0.34, 0.55, 1.06, 1.21, 1.27, 1.05, 0.74, 0.54, 0.24]
JEON = [0.58, 0.41, 0.56, 0.82, 1.15, 1.37, 1.28, 0.95, 0.80, 0.76, 0.69]
LAST_M = len(SALE)   # 발표된 마지막 달(11월 = 11)

# ---- KB부동산 월간 주택가격동향: 서울 아파트 매매·전세가격 전월 대비 변동률(%) — 26년 1~11월 (매월 중순 조사 기준) ----
KB_SALE = [0.87, 1.34, 1.43, 1.00, 0.83, 1.07, 1.05, 1.14, 1.13, 0.61, 0.68, 0.22]   # 12월분(12/14 조사, 12/27 발표)은 부동산원 12월분 발표 전까지 그래프에 안 그림
KB_JEON = [0.47, 0.59, 0.75, 0.86, 0.83, 1.43, 1.34, 1.10, 1.00, 0.50, 0.77, 0.53]

# ---- 주간: 서울 아파트 매매·전세가격지수 전주 대비 변동률(%) — (조사 기준일, 매매, 전세) ----
WEEK = {
 '2026-11': [("11/2", 0.07, 0.17), ("11/9", 0.07, 0.17), ("11/16", 0.03, 0.14), ("11/23", 0.01, 0.14), ("11/30", -0.01, 0.09)],
 '2026-12': [("12/7", -0.05, 0.10), ("12/14", -0.10, 0.06), ("12/21", -0.11, 0.03)],
}
WBASE = {'2026-11': '10/26', '2026-12': '11/30'}   # 전월 마지막 주 조사 기준일

# ---- KB부동산 주간 아파트시장동향: 서울 아파트 매매·전세가격 전주 대비 변동률(%) — (조사 기준일, 매매, 전세) ----
# KB 데이터허브 주간 가격지수(26.1.12=100)로 확인: 매매 10/26 110.402 → 12/21 110.993, 전세 10/26 109.073 → 12/21 110.231
KB_WEEK = {
 '2026-11': [("11/2", 0.12, 0.14), ("11/9", 0.10, 0.13), ("11/16", 0.10, 0.15), ("11/23", 0.11, 0.16), ("11/30", 0.09, 0.14)],
 '2026-12': [("12/7", 0.04, 0.13), ("12/14", -0.02, 0.09), ("12/21", -0.02, 0.11)],
}

def cum(rates):
    out = [0.0]; x = 1.0
    for r in rates: x *= 1 + r / 100; out.append(round((x - 1) * 100, 4))
    return out

# 그래프 사건: 한국부동산원 발표와 그 발표를 옮긴 기사에 나온 원인만 씀
EV_SALE = {
 "3월": ("dn", "3월 0.34% (상반기 최저)", "다주택자 양도세 중과 유예 종료 방침에 오름폭 축소"),
 "5월": ("up", "5월 1.06%", "양도세 중과 유예 종료 후 신축·재건축 단지로 수요 집중"),
 "7월": ("up", "7월 1.27% (연중 최고)", "개발 기대 단지와 성북·노원 등 외곽 강세"),
 "11월": ("dn", "11월 0.24%", "매수심리 둔화에 강남권 하락, 4개월 연속 오름폭 축소"),
}
EV_JEON = {
 "6월": ("up", "6월 1.37%", "전세 매물 잠김에 12년 9개월 만에 최대 상승"),
 "11월": ("", "11월 0.69%", "역세권·대단지 임차수요 지속, 매매보다 상승폭 커"),
}

# KB 그래프 사건: KB부동산 발표와 그 발표를 옮긴 기사에 나온 원인만 씀
KB_EV_SALE = {
 "3월": ("up", "3월 1.43% (연중 최고)", "고가 단지 급매 출현에도 15억 원 이하 단지 강세"),
 "10월": ("dn", "10월 0.61% (연중 최저)", "세제개편안 발표 이후 고가 단지 약세, 강남·서초 하락"),
}
KB_EV_JEON = {
 "6월": ("up", "6월 1.43% (연중 최고)", "전세 매물 부족으로 도봉·송파·은평 등 상승폭 확대"),
}

def _ev(table, labels, pick):
    return [(l, *table[l]) for l in labels if l in table and l in pick]

def monthly_section(num, a, b, base_label, pick_sale, pick_jeon, pick_kb=((), ()), note_extra=''):
    """a: 시작 월 인덱스(0=전년말, 6=6월말 …), b: 끝 월 인덱스(12면 ASOF) — 발표된 달(11월)까지만 그림
    한 그래프에 한국부동산원(검은 선)과 KB부동산(주황 선)을 함께 그림"""
    now = b > LAST_M; b = min(b, LAST_M)
    labels = [base_label] + M_LABEL[a:b]
    mk = [(l, l) for l in labels]
    def ev(table, pick, src, kb):
        return [(l, d, f"{src} {t1}", t2) + ((1,) if kb else ()) for l, (d, t1, t2) in table.items() if l in labels[1:] and l in pick]
    def one(title, reb, kb, ev_reb, ev_kb):
        evs = sorted(ev_reb + ev_kb, key=lambda e: labels.index(e[0]))
        return chartlib.chart(title, f"%, {base_label} 대비 누적", list(zip(labels, cum(reb))), evs,
                              dp=2, bar_label="월별 변동률", mode='pp', marks=mk, line_label='한국부동산원', bars=reb, bar_unit='%',
                              extra={'name': 'KB부동산', 'vals': cum(kb), 'bars': kb})
    ch = [one("서울 아파트 매매가격", SALE[a:b], KB_SALE[a:b], ev(EV_SALE, pick_sale, '부동산원', False), ev(KB_EV_SALE, pick_kb[0], 'KB', True)),
          one("서울 아파트 전세가격", JEON[a:b], KB_JEON[a:b], ev(EV_JEON, pick_jeon, '부동산원', False), ev(KB_EV_JEON, pick_kb[1], 'KB', True))]
    note = (f"선은 {base_label} 대비 누적 변동률, 막대는 월별 변동률 · 한국부동산원·KB부동산 월간 발표 기준"
            + (" · 26년 12월분은 발표 전" if now else "") + " · 누적은 월별 수치로 계산해 공식 누적과 소폭 다를 수 있음" + note_extra)
    return chartlib.section("sec-realestate", num, "서울 아파트 가격 추이", note, ch)

def weekly_section(num, month_id, ev_sale=(), ev_jeon=(), kb_ev_sale=(), kb_ev_jeon=(), note_extra=''):
    """한 그래프에 한국부동산원(검은 선)과 KB부동산(주황 선) 주간 수치를 함께 그림
    ev_*: (조사일, 방향, 제목, 원인) — 제목 앞에 '부동산원'·'KB'를 붙임"""
    w = WEEK[month_id]; k = KB_WEEK[month_id]; base = WBASE[month_id]
    assert [d for d, _, _ in w] == [d for d, _, _ in k], (
        f'{month_id} 주간 날짜가 부동산원 {[d for d,_,_ in w]} / KB {[d for d,_,_ in k]}로 다름 — '
        'KB 주간 수치는 KB부동산 데이터허브(data.kbland.kr) 주택가격동향조사 > 주간 아파트 매매·전세가격지수의 서울 지수로 확인해 KB_WEEK에 같은 조사일을 넣을 것. '
        'KB가 아직 발표 전이면 부동산원 WEEK에도 그 주를 넣지 말 것')
    labels = [base] + [d for d, _, _ in w]
    s, j = [x for _, x, _ in w], [x for _, _, x in w]
    ks, kj = [x for _, x, _ in k], [x for _, _, x in k]
    mk = [(l, ('전월말' if i == 0 else f'{i}주')) for i, l in enumerate(labels)]
    def ev(reb, kb):
        out = [(l, d, f"부동산원 {t1}", t2) for l, d, t1, t2 in reb] + [(l, d, f"KB {t1}", t2, 1) for l, d, t1, t2 in kb]
        return sorted(out, key=lambda e: labels.index(e[0]))
    def one(title, reb, kb, evs):
        return chartlib.chart(title, f"%, 전월 마지막 주({base}) 대비 누적", list(zip(labels, cum(reb))), evs,
                              dp=2, bar_label="주별 변동률", mode='pp', marks=mk, line_label='한국부동산원', bars=reb, bar_unit='%',
                              extra={'name': 'KB부동산', 'vals': cum(kb), 'bars': kb})
    ch = [one("서울 아파트 매매가격", s, ks, ev(ev_sale, kb_ev_sale)),
          one("서울 아파트 전세가격", j, kj, ev(ev_jeon, kb_ev_jeon))]
    note = "선은 전월 마지막 주 대비 누적 변동률, 막대는 주별 변동률 · 한국부동산원·KB부동산 주간 발표 기준(날짜는 조사 기준일) · 누적은 주별 수치로 계산해 공식 지수와 소폭 다를 수 있음" + note_extra
    return chartlib.section("sec-realestate", num, "서울 아파트 가격 추이", note, ch)

if __name__ == '__main__':
    print('1~11월 누적 매매', cum(SALE)[-1], '전세', cum(JEON)[-1])
