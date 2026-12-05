"""선생님 · 내 학급 — 학급 만들기 · 학급 코드 · 학급 현황"""
import html
from datetime import timedelta

import streamlit as st

from core import classroom, db, store, ui
from core.config import STAGES
from core.ui import BTN, FSB

u = ui.guard(role="teacher")
ui.hero("TEACHER", f"{u['name']}", "학급을 만들고 학급 코드를 나눠 주세요. 학생 관리와 리포트는 왼쪽 메뉴에 있어요.")

classes = classroom.my_classes()


@st.cache_data(ttl=60, show_spinner="학급 현황을 불러오는 중…")
def overview(class_ids, today_iso, monday_iso):
    rosters = {cid: db.roster(cid) for cid in class_ids}
    ids = sorted({s["id"] for r in rosters.values() for s in r})
    evs = db.events_for_users(ids, monday_iso) if ids else []
    today_ids = {e["user_id"] for e in evs if e["day"] == today_iso}
    week_ids = {e["user_id"] for e in evs}
    lists = db.lists_for_classes(class_ids) if class_ids else []
    return rosters, today_ids, week_ids, lists


t = store.today()
rosters, today_ids, week_ids, lists = (overview(tuple(c["id"] for c in classes), t.isoformat(),
                                               (t - timedelta(days=t.weekday())).isoformat())
                                      if classes else ({}, set(), set(), []))
students = {s["id"] for r in rosters.values() for s in r}
m = st.columns(4)
m[0].metric("학급", len(classes))
m[1].metric("학생", len(students))
m[2].metric("오늘 공부한 학생", len(students & today_ids))
m[3].metric("이번 주 공부한 학생", len(students & week_ids))

with st.expander("＋ 새 학급 만들기", expanded=not classes):
    with st.form("new_class", clear_on_submit=True):
        name = st.text_input("학급 이름", placeholder="예: 1학년 3반 영어", max_chars=40, key="nc_name")
        stage = st.radio("단계", list(STAGES), horizontal=True, key="nc_stage", format_func=lambda k: STAGES[k]["name"])
        note = st.text_input("메모 (선택)", placeholder="예: 화·목 3교시, Lesson 3", max_chars=80, key="nc_note")
        if st.form_submit_button("학급 만들기", type="primary", **FSB):
            if not name.strip():
                st.error("학급 이름을 입력해 주세요.")
            else:
                c = db.create_class(u["id"], name.strip(), stage, note.strip())
                classroom.refresh()
                overview.clear()
                store.flash(f"학급을 만들었어요! 학급 코드: {c['join_code']}")
                st.rerun()

if not classes:
    st.info("먼저 학급을 하나 만들어 주세요.")
    st.stop()

for c in classes:
    cid = c["id"]
    r = rosters.get(cid, [])
    ids = {s["id"] for s in r}
    n_lists = sum(1 for l in lists if l["class_id"] == cid)
    with st.container():
        st.markdown(
            f"<div class='cls'><div class='t'>{html.escape(c['name'])}</div>"
            f"<div class='s'>{STAGES.get(c.get('stage'), {}).get('name', '')} · 학생 {len(r)}명 · 오늘 {len(ids & today_ids)}명 공부 · "
            f"단어장 {n_lists}개{(' · ' + html.escape(c['note'])) if c.get('note') else ''}</div>"
            f"<div style='margin-top:.5rem'>학급 코드 <span class='code'>{html.escape(c['join_code'])}</span></div>"
            f"<div class='s'>학생은 '새로 가입'에서 이 코드를 넣거나, 이미 계정이 있으면 설정 → 학급에서 참여해요.</div></div>",
            unsafe_allow_html=True)
        with st.expander("학급 설정"):
            with st.form(f"edit_{cid}"):
                new_name = st.text_input("학급 이름", value=c["name"], max_chars=40, key=f"ec_name_{cid}")
                sk = list(STAGES)
                new_stage = st.radio("단계", sk, horizontal=True, key=f"ec_stage_{cid}",
                                     index=sk.index(c["stage"]) if c.get("stage") in sk else 0,
                                     format_func=lambda k: STAGES[k]["name"])
                new_note = st.text_input("메모", value=c.get("note") or "", max_chars=80, key=f"ec_note_{cid}")
                show_rank = st.toggle("학생에게 학급 순위 보여 주기", value=c.get("show_rank", True), key=f"ec_rank_{cid}")
                if st.form_submit_button("저장", key=f"ec_save_{cid}", **FSB):
                    db.update_class(cid, name=new_name.strip() or c["name"], stage=new_stage, note=new_note.strip(),
                                    show_rank=show_rank)
                    classroom.refresh()
                    overview.clear()
                    st.rerun()
            x, y = st.columns(2)
            if x.button("학급 코드 새로 만들기", key=f"code_{cid}", help="예전 코드는 더 이상 쓸 수 없어요. 이미 들어온 학생은 그대로예요.",
                        **BTN):
                db.regenerate_code(cid)
                classroom.refresh()
                st.rerun()
            sure = y.checkbox("학급을 지울게요", key=f"delok_{cid}",
                              help="학급과 명단, 학급 단어장이 지워져요. 학생 계정과 학습 기록은 남아요.")
            if y.button("학급 삭제", key=f"del_{cid}", disabled=not sure, **BTN):
                db.delete_class(cid)
                classroom.refresh()
                overview.clear()
                st.rerun()

st.markdown("#### 처음 쓰는 방법")
steps = [(bool(classes), "학급 만들기 (이 화면)"),
         (bool(students), "학생 등록 — 학급 코드를 알려 주거나 '학생 관리'에서 한꺼번에 등록"),
         (bool(lists), "'학급 단어장 관리'에서 수업 단어장 만들기 (예: Lesson 3)"),
         (bool(students & week_ids), "'학급 리포트'에서 학생들의 학습 확인")]
st.markdown("\n".join(f"- {'■' if done else '□'} {label}" for done, label in steps))
if st.button("새로고침", key="tc_refresh", **BTN):
    overview.clear()
    classroom.refresh()
    st.rerun()
