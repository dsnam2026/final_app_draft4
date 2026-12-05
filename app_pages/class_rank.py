"""학급 순위 — 이번 주 / 전체 XP"""
import html
from datetime import timedelta

import streamlit as st

from core import classroom, db, store, ui

u = ui.guard(allow_guest=False)
classes = classroom.my_classes()
if not classes:
    st.info("학급에 참여하면 우리 학급 순위를 볼 수 있어요." if u["role"] == "student"
            else "학급이 없어요. 내 학급에서 먼저 학급을 만들어 주세요.")
    st.stop()
by_id = {c["id"]: c for c in classes}
cid = ui.sticky_select("학급", list(by_id), "rk_class", format_func=lambda i: classroom.class_label(by_id[i]))
cls = by_id[cid]
if u["role"] == "student" and not cls.get("show_rank", True):
    st.info("선생님이 이 학급의 순위를 숨겨 두었어요.")
    st.stop()
period = ui.sticky_radio("기간", ["week", "all"], "rk_period", horizontal=True,
                         format_func={"week": "이번 주", "all": "전체"}.get, label_visibility="collapsed")


@st.cache_data(ttl=60, show_spinner="순위를 불러오는 중…")
def board(cid, since):
    roster = db.roster(cid)
    evs = db.events_for_users([s["id"] for s in roster], since) if roster else []
    xp = {}
    for e in evs:
        xp[e["user_id"]] = xp.get(e["user_id"], 0) + e["xp"]
    return roster, xp


t = store.today()
since = (t - timedelta(days=t.weekday())).isoformat() if period == "week" else None
roster, xp = board(cid, since)
if not roster:
    st.info("아직 학급에 학생이 없어요.")
    st.stop()
ranked = sorted(roster, key=lambda s: (-xp.get(s["id"], 0), s["serial_no"]))
st.markdown(f"<div class='hero'>{ui.sprite_html('cheer', 6)}<div><div class='hero-t pxt'>CLASS RANKING</div>"
            f"<div class='hero-k'>{html.escape(cls['name'])}</div>"
            f"<div class='hero-p'>{'이번 주(월요일부터)' if period == 'week' else '지금까지'} 모은 XP 순위 · {len(roster)}명</div>"
            f"</div></div>", unsafe_allow_html=True)
if u["role"] == "teacher" and not cls.get("show_rank", True):
    st.caption("학생에게는 숨겨진 순위예요. (내 학급 → 설정에서 바꿀 수 있어요)")
place, prev = 0, None
rows = []
for i, s in enumerate(ranked, start=1):
    pts = xp.get(s["id"], 0)
    if pts != prev:
        place, prev = i, pts
    me = " me" if s["id"] == u["id"] else ""
    rows.append(f"<div class='rank{me}'><span class='no'>{place if pts else '-'}</span>"
                f"<span class='nm'>{s['serial_no']}번 {html.escape(s['display_name'])}</span>"
                f"<span class='xp'>{pts:,} XP</span></div>")
st.markdown("".join(rows), unsafe_allow_html=True)
st.caption("순위는 1분마다 새로 고쳐져요.")
