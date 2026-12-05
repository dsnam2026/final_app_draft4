"""📅 출석 — 출석 도장 · 이번 주 목표 · 연속 출석 보상 길 · 달력(도장 + 그날 XP) · 최근 배지"""
import calendar
from datetime import timedelta

import streamlit as st

from core import badges, store, ui
from core.config import STREAK_BONUS, WEEK_GOAL, XP
from core.ui import BTN

ss = st.session_state
ui.guard()
frag = getattr(st, "fragment", lambda f: f)  # Streamlit 1.37+ : 달력만 부분 새로고침
WEEK = "월화수목금토일"


def cal_move(d):
    ss.cal_off = min(0, ss.cal_off + d)


def xp_by_day(s):
    df = s["df"]
    return df.groupby("day")["xp"].sum().to_dict() if len(df) else {}


def stamp_html(d, size=""):
    """출석 도장 (지구 캐릭터) — 날짜마다 기울기가 조금씩 달라요"""
    rot = (d.toordinal() * 37) % 31 - 15
    return f"<span class='stp {size}' style='transform:rotate({rot}deg)'></span>"


s = store.compute_stats()
days, t = s["days"], store.today()
stamped = t.isoformat() in days
nxt = store.next_streak_goal(s["streak"])

# ── 맨 위: 연속 출석 불꽃 + 도장 버튼
flame = "🔥" if s["streak"] else "🌑"
sub = ("오늘 출석 완료! 내일도 만나요." if stamped
       else "오늘 도장을 아직 안 찍었어요. 버튼을 누르거나 아무 학습이나 하면 찍혀요.")
st.markdown(f"<div class='hero'>{ui.sprite_html('cheer' if stamped else 'idle', 6)}<div style='flex:1'>"
            f"<div class='hero-t pxt'>ATTENDANCE</div>"
            f"<div class='hero-k'><span class='flame{' on' if s['streak'] else ''}'>{flame}</span> {s['streak']}일 연속</div>"
            f"<div class='hero-p'>{sub}</div></div></div>", unsafe_allow_html=True)
if st.button("✅ 오늘 출석 완료" if stamped else "📮 오늘 출석 도장 찍기", type="primary", disabled=stamped, **BTN):
    if store.stamp():
        store.flash(f"📅 출석 완료!  +{XP['attend']} XP")
        ss.balloons = True
    st.rerun()
st.caption("퀴즈·카드·지문·문법·게임을 하면 출석이 자동으로 찍혀요. (한국 시간 기준 · 하루 한 번)")

# ── 이번 주 목표
monday = t - timedelta(days=t.weekday())
week_days = [monday + timedelta(days=i) for i in range(7)]
week_n = sum(d.isoformat() in days for d in week_days)
cells = []
for i, d in enumerate(week_days):
    on = d.isoformat() in days
    cls = "wk" + (" on" if on else "") + (" t" if d == t else "") + (" f" if d > t else "")
    cells.append(f"<div class='{cls}'><small>{WEEK[i]}</small>{stamp_html(d, 'sm') if on else '<b>·</b>'}"
                 f"<small>{d.day}</small></div>")
goal_ok = week_n >= WEEK_GOAL
st.markdown(f"<div class='panel'><div class='ph'><span>🎯 이번 주 목표</span><b>{week_n} / {WEEK_GOAL}일"
            f"{' · 달성! 🎉' if goal_ok else ''}</b></div><div class='week'>{''.join(cells)}</div>"
            f"{ui.px_bar(week_n / WEEK_GOAL * 100, f'주간 목표 {min(week_n, WEEK_GOAL)} / {WEEK_GOAL}', 'var(--grn)')}</div>",
            unsafe_allow_html=True)

# ── 연속 출석 보상 길
top = max(STREAK_BONUS)
marks_ = "".join(
    f"<div class='rm-pt{' ok' if s['streak'] >= k else ''}' style='left:{k / top * 100:.1f}%'>"
    f"<span>{'🏆' if k == top else ('✅' if s['streak'] >= k else '🎁')}</span><small>{k}일<br>+{v}XP</small></div>"
    for k, v in sorted(STREAK_BONUS.items()))
goal_txt = (f"다음 보상까지 <b>{nxt[0] - s['streak']}일</b> · {nxt[0]}일 연속이면 <b>+{nxt[1]} XP</b>" if nxt
            else "모든 연속 출석 보상을 받았어요! 🏆")
st.markdown(f"<div class='panel'><div class='ph'><span>🔥 연속 출석 보상</span><b>최장 {s['best']}일</b></div>"
            f"<div class='road'><div class='rd-bar'><i style='width:{min(s['streak'], top) / top * 100:.1f}%'></i></div>"
            f"{marks_}</div><div class='s' style='margin-top:2.6rem;font-size:.85rem;color:var(--sub)'>{goal_txt}</div></div>",
            unsafe_allow_html=True)

m = st.columns(3)
m[0].metric("📅 총 출석", f"{s['att']}일")
m[1].metric("🏆 최장 연속", f"{s['best']}일")
month_days = sum(d.startswith(t.strftime("%Y-%m")) for d in days)
m[2].metric("🗓️ 이번 달 출석률", f"{month_days / t.day * 100:.0f}%")


@frag
def calendar_widget():
    xp = xp_by_day(store.compute_stats())
    att = store.att_days()
    base = store.today().replace(day=1)
    mo_i = base.month - 1 + ss.cal_off
    y, mo = base.year + mo_i // 12, mo_i % 12 + 1
    c1, c2, c3 = st.columns([1, 3, 1])
    c1.button("◀", key="cal_prev", on_click=cal_move, args=(-1,), **BTN)
    c2.markdown(f"<div class='cal-t pxt'>{y}.{mo:02d}</div>", unsafe_allow_html=True)
    c3.button("▶", key="cal_next", on_click=cal_move, args=(1,), disabled=ss.cal_off >= 0, **BTN)
    today = store.today()
    cells = [f"<div class='h{' sun' if i == 0 else (' sat' if i == 6 else '')}'>{h}</div>" for i, h in enumerate("일월화수목금토")]
    month_att = 0
    for d in calendar.Calendar(firstweekday=6).itermonthdates(y, mo):
        iso = d.isoformat()
        g = xp.get(iso, 0)
        heat = 0 if not g else (1 if g < 30 else (2 if g < 80 else 3))
        cls = f"d h{heat}"
        inner = f"<span class='n'>{d.day}</span>"
        if d.month != mo:
            cls += " x"
        else:
            if iso in att:
                month_att += 1
                cls += " a"
                inner += stamp_html(d)
            if g:
                inner += f"<span class='xp'>+{int(g)}</span>"
            if d > today:
                cls += " f"
        if d == today:
            cls += " t"
        cells.append(f"<div class='{cls}' title='{iso} · XP {int(g)}'>{inner}</div>")
    st.markdown("<div class='cal'>" + "".join(cells) + "</div>"
                "<div class='legend'>도장 = 출석 · 숫자 = 그날 얻은 XP · 색이 진할수록 많이 공부한 날"
                "<span class='lg h1'></span><span class='lg h2'></span><span class='lg h3'></span></div>",
                unsafe_allow_html=True)
    span = calendar.monthrange(y, mo)[1] if (y, mo) != (today.year, today.month) else today.day
    st.markdown(ui.px_bar(month_att / span * 100, f"{mo}월 출석 {month_att} / {span}일", "var(--acc)"),
                unsafe_allow_html=True)


st.markdown("#### 🗓️ 출석 달력")
calendar_widget()

st.markdown("#### 🏅 내 배지")
got, total, gold = badges.summary(s)
st.caption(f"모은 배지 {got} / {total}개 · 골드 {gold}개")
if got:
    badges.render(s, compact=True, only_earned=True)
else:
    st.caption("아직 배지가 없어요. 오늘 출석 도장을 찍으면 첫 배지를 받아요!")
st.page_link("app_pages/badges.py", label="모든 배지와 다음 등급 조건 보기", icon="🏅")
