"""선생님 · 학급 단어장 관리 — 수업 단어 목록(예: Lesson 3 핵심 어휘) 만들기 · 고치기 · 지우기"""
import pandas as pd
import streamlit as st

from core import classroom, db, store, ui
from core.ui import BTN, DF, FSB

ss = st.session_state
u = ui.guard(role="teacher")
st.subheader("학급 단어장 관리")
cls = classroom.pick_teacher_class()
cid = cls["id"]
lists = [l for l in classroom.my_lists() if l["class_id"] == cid]

HELP = ("한 줄에 한 단어씩 **word | 뜻 | 예문** 으로 적어요. Lesson 3 핵심 단어(50개)는 뜻과 예문을 비워 두면 "
        "자동으로 채워져요. 엑셀에서 복사해 붙여 넣어도(탭) 되고, 단어와 뜻 사이에 쉼표를 써도 돼요.")
SAMPLE = "greeting\nvolunteer | 자원봉사자 | She is a volunteer at the library.\nrespect"


def preview(items):
    st.dataframe(pd.DataFrame([{"단어": i["w"], "뜻": i["k"], "예문": i.get("ex", "")} for i in items]),
                 hide_index=True, height=min(320, 38 + 35 * len(items)), **DF)


msg = ss.pop("tl_msg", None)
if msg:
    ui.banner(msg, "ok", "cheer")

mode = ui.sticky_radio("작업", ["new", "edit"], "tl_mode", horizontal=True, label_visibility="collapsed",
                       format_func={"new": "새 단어장", "edit": "단어장 고치기"}.get)
if mode == "new":
    st.markdown(HELP)
    with st.form("new_list"):
        title = st.text_input("단어장 이름", placeholder="예: Lesson 3 핵심 어휘", max_chars=60, key="nl_title")
        text = st.text_area("단어", height=220, placeholder=SAMPLE, key="nl_text")
        a, b = st.columns(2)
        check = a.form_submit_button("미리 보기", **FSB)
        save = b.form_submit_button("저장", type="primary", **FSB)
    if check or save:
        items, errors = classroom.parse_items(text)
        for e in errors:
            st.warning(e)
        if items:
            preview(items)
        if save:
            if not title.strip():
                st.error("단어장 이름을 적어 주세요.")
            elif not items:
                st.error("단어를 한 개 이상 넣어 주세요.")
            else:
                db.create_list(cid, title.strip(), items)
                classroom.refresh()
                ss.tl_msg = f"'{title.strip()}' 단어장을 저장했어요 ({len(items)}개). 학생은 '학급 단어장'에서 볼 수 있어요."
                st.rerun()
else:
    if not lists:
        st.info("이 학급에는 아직 단어장이 없어요.")
        st.stop()
    by_id = {l["id"]: l for l in lists}
    lid = ui.sticky_select("단어장", list(by_id), "tl_list",
                           format_func=lambda i: f"{by_id[i]['title']} ({len(by_id[i].get('items') or [])}개)")
    lst = by_id[lid]
    with st.form(f"edit_{lid}"):
        title = st.text_input("단어장 이름", value=lst["title"], max_chars=60, key=f"el_title_{lid}")
        text = st.text_area("단어", value=classroom.items_to_text(lst.get("items")), height=260, key=f"el_text_{lid}")
        save = st.form_submit_button("저장", type="primary", **FSB)
    if save:
        items, errors = classroom.parse_items(text)
        for e in errors:
            st.warning(e)
        if not items:
            st.error("단어가 한 개 이상 있어야 해요.")
        else:
            db.update_list(lid, title=title.strip() or lst["title"], items=items)
            classroom.refresh()
            ss.tl_msg = f"{len(items)}개 단어로 저장했어요."
            st.rerun()
    preview(lst.get("items") or [])
    sure = st.checkbox("이 단어장을 지울게요", key=f"tl_del_ok_{lid}")
    if st.button("단어장 삭제", disabled=not sure, key=f"tl_del_{lid}", **BTN):
        db.delete_list(lid)
        classroom.refresh()
        ss.tl_msg = "단어장을 지웠어요."
        st.rerun()

if lists:
    st.caption("이 학급의 단어장: " + " · ".join(f"{l['title']} ({len(l.get('items') or [])})" for l in lists))
