"""학급 단어장 — 선생님이 만든 단어 목록(예: Lesson 3 핵심 어휘)을 카드 · 퀴즈 · 단어장으로 공부"""
import streamlit as st

from core import classroom, store, study, ui
from core.ui import BTN

u = ui.guard(allow_guest=False)
classes = {c["id"]: c for c in classroom.my_classes()}
c1, c2 = st.columns([4, 1])
c1.subheader("학급 단어장")
if c2.button("새로고침", **BTN):
    classroom.refresh()
    st.rerun()
if not classes:
    st.info("아직 참여한 학급이 없어요. 설정에서 학급 코드로 참여해 주세요." if u["role"] == "student"
            else "학급이 없어요. 내 학급에서 먼저 학급을 만들어 주세요.")
    st.stop()
lists = [l for l in classroom.my_lists() if l["class_id"] in classes]
if not lists:
    st.info("아직 선생님이 올린 단어장이 없어요." if u["role"] == "student"
            else "아직 단어장이 없어요. '학급 단어장 관리'에서 만들어 주세요.")
    st.stop()
by_id = {l["id"]: l for l in lists}
lid = ui.sticky_select("단어장", list(by_id), "cl_list",
                       format_func=lambda i: f"{by_id[i]['title']} · {classes[by_id[i]['class_id']]['name']} "
                                             f"({len(by_id[i].get('items') or [])}개)")
lst = by_id[lid]
ents = classroom.list_entries(lst)
star, miss = store.marks("star"), store.marks("missed")
sources = {lst["title"]: ents,
           "★ 저장한 단어": [e for e in ents if e["w"] in star],
           "✕ 틀린 단어": [e for e in ents if e["w"] in miss]}
study.study_area(f"wl_{lid}", sources)
