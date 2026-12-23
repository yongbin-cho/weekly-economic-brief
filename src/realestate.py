# 서울 아파트 매매·전세 가격 추이 (월간·분기·반기·연간 공용)
# 출처: 한국부동산원 전국주택가격동향조사(월간, 매달 15일 전후 발표)·주간아파트가격동향(매주 목요일 발표)
# 선: 기간 시작점 대비 누적 변동률(%, 월·주 변동률을 복리로 누적), 막대: 그 달(주) 발표 변동률
import math
import chartlib
E = chartlib.E

# ---- 월간: 서울 아파트 매매·전세가격지수 전월 대비 변동률(%) — 26년 1~11월 (12월분은 27/1/15 전후 발표) ----
M_LABEL = ['1월', '2월', '3월', '4월', '5월', '6월', '7월', '8월', '9월', '10월', '11월']
SALE = [1.07, 0.74, 0.34, 0.55, 1.06, 1.21, 1.27, 1.05, 0.74, 0.54, 0.24]
JEON = [0.58, 0.41, 0.56, 0.82, 1.15, 1.37, 1.28, 0.95, 0.80, 0.76, 0.69]
LAST_M = len(SALE)   # 발표된 마지막 달(11월 = 11)

# ---- 주간: 서울 아파트 매매·전세가격지수 전주 대비 변동률(%) — (조사 기준일, 매매, 전세) ----
WEEK = {
 '2026-11': [("11/2", 0.07, 0.17), ("11/9", 0.07, 0.17), ("11/16", 0.03, 0.14), ("11/23", 0.01, 0.14), ("11/30", -0.01, 0.09)],
 '2026-12': [("12/7", -0.05, 0.10), ("12/14", -0.10, 0.06)],   # 12/21 기준분은 12/24 발표
}
WBASE = {'2026-11': '10/26', '2026-12': '11/30'}   # 전월 마지막 주 조사 기준일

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

def _ev(table, labels, pick):
    return [(l, *table[l]) for l in labels if l in table and l in pick]

def monthly_section(num, a, b, base_label, pick_sale, pick_jeon, note_extra=''):
    """a: 시작 월 인덱스(0=전년말, 6=6월말 …), b: 끝 월 인덱스(12면 ASOF) — 발표된 달(11월)까지만 그림"""
    now = b > LAST_M; b = min(b, LAST_M)
    labels = [base_label] + M_LABEL[a:b]
    s, j = SALE[a:b], JEON[a:b]
    cs, cj = cum(s), cum(j)
    mk = [(l, l) for l in labels]
    ch = [chartlib.chart("서울 아파트 매매가격", f"%, {base_label} 대비 누적", list(zip(labels, cs)), _ev(EV_SALE, labels[1:], pick_sale),
                         dp=2, bar_label="월간 변동률", mode='pp', marks=mk, line_label='누적 변동률', bars=s, bar_unit='%'),
          chartlib.chart("서울 아파트 전세가격", f"%, {base_label} 대비 누적", list(zip(labels, cj)), _ev(EV_JEON, labels[1:], pick_jeon),
                         dp=2, bar_label="월간 변동률", mode='pp', marks=mk, line_label='누적 변동률', bars=j, bar_unit='%')]
    note = (f"한국부동산원 월간 주택가격동향(서울 아파트) · 선은 {base_label} 대비 누적, 막대는 그 달 변동률 · 누적은 발표 변동률을 복리로 계산한 값(부동산원 발표 누적과 소폭 차이 가능)"
            + (" · 12월분은 27년 1월 중순 발표 예정, 12월 주간 매매가격은 11/30부터 3주 연속 하락(12/14 △0.10%)" if now else "") + note_extra)
    return chartlib.section("sec-realestate", num, "서울 아파트 가격 추이", note, ch)

def weekly_section(num, month_id, ev_sale=(), ev_jeon=(), note_extra=''):
    w = WEEK[month_id]; base = WBASE[month_id]
    labels = [base] + [d for d, _, _ in w]
    s, j = [x for _, x, _ in w], [x for _, _, x in w]
    mk = [(l, ('전월말' if i == 0 else f'{i}주')) for i, l in enumerate(labels)]
    ch = [chartlib.chart("서울 아파트 매매가격", f"%, 전월 마지막 주({base}) 대비 누적", list(zip(labels, cum(s))), list(ev_sale),
                         dp=2, bar_label="주간 변동률", mode='pp', marks=mk, line_label='누적 변동률', bars=s, bar_unit='%'),
          chartlib.chart("서울 아파트 전세가격", f"%, 전월 마지막 주({base}) 대비 누적", list(zip(labels, cum(j))), list(ev_jeon),
                         dp=2, bar_label="주간 변동률", mode='pp', marks=mk, line_label='누적 변동률', bars=j, bar_unit='%')]
    note = "한국부동산원 주간아파트가격동향(서울 아파트, 조사 기준일) · 선은 전월 마지막 주 대비 누적, 막대는 그 주 변동률 · 누적은 발표 변동률을 복리로 계산한 값" + note_extra
    return chartlib.section("sec-realestate", num, "서울 아파트 가격 추이", note, ch)

if __name__ == '__main__':
    print('1~11월 누적 매매', cum(SALE)[-1], '전세', cum(JEON)[-1])
