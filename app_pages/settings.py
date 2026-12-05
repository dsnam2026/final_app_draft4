"""설정 — 화면 · 음성 · 학급 참여 · 계정 · 기록 초기화"""
import streamlit as st

from core import auth, classroom, db, store, ui
from core.ui import FONTS, FSB

ss = st.session_state
u = ui.guard()
guest = bool(u.get("guest"))


def do_reset(kinds):
    store.reset_records(kinds)
    ss.w_reset_pick, ss.w_reset_ok, ss.reset_done = [], False, True


st.subheader("설정")
st.markdown("**화면**")
fk = list(FONTS)
ss.font = st.radio("글꼴", fk, index=fk.index(ss.font) if ss.font in fk else 0, horizontal=True,
                   format_func=lambda k: FONTS[k][0], key="w_font")
ss.show_ex = st.toggle("예문 보기", value=ss.show_ex, key="w_show_ex")
ss.show_lex = st.toggle("유의어 · 반의어 · 관련 어휘 패널 보기", value=ss.show_lex, key="w_show_lex")
ss.lex_open = st.toggle("패널을 처음부터 펼쳐 두기", value=ss.lex_open, disabled=not ss.show_lex, key="w_lex_open")
st.divider()
st.markdown("**음성**")
ss.accent = st.radio("발음", ["US", "GB"], index=["US", "GB"].index(ss.accent), horizontal=True,
                     format_func={"US": "미국식", "GB": "영국식"}.get, key="w_accent")
ss.rate = st.slider("속도", 0.5, 2.0, float(ss.rate), 0.1, key="w_rate")
ui.speak_bar([("듣기 테스트", "Hello! This is how the words will sound.")])

if u["role"] == "student" and not guest:
    st.divider()
    st.markdown("**학급**")
    mine = classroom.my_classes()
    if mine:
        for c in mine:
            st.write(f"■ {classroom.class_label(c)}")
    else:
        st.caption("아직 참여한 학급이 없어요.")
    with st.form("join", clear_on_submit=True):
        code = st.text_input("학급 코드로 참여하기", max_chars=6, key="set_join_code", placeholder="선생님께 받은 6자리 코드")
        go = st.form_submit_button("참여하기", **FSB)
    if go:
        cls = db.class_by_code(code)
        if not cls:
            st.error("학급 코드를 찾을 수 없어요.")
        else:
            no = db.enroll(cls["id"], u["id"])
            classroom.refresh()
            st.success(f"'{cls['name']}' 학급에 {no}번으로 들어갔어요.")

st.divider()
st.markdown("**계정**")
if guest:
    st.info("게스트 모드에서는 계정 설정을 쓸 수 없어요. 로그아웃한 뒤 가입하면 기록이 계정에 남아요.")
else:
    st.write(f"로그인한 ID: **{u['username']}** · 이름: **{u['name']}**")
    if u["role"] == "teacher":
        with st.form("nameform"):
            new_name = st.text_input("이름 바꾸기", value=u["name"], max_chars=20, key="set_name")
            if st.form_submit_button("이름 저장", **FSB) and new_name.strip():
                db.update_user(u["id"], display_name=new_name.strip())
                u["name"] = new_name.strip()
                st.success("이름을 바꿨어요.")
    else:
        st.caption("이름을 바꾸려면 선생님께 부탁하세요.")
    with st.form("pwform", clear_on_submit=True):
        old = st.text_input("현재 비밀번호", type="password", key="set_old")
        new = st.text_input("새 비밀번호 (4자 이상)", type="password", key="set_new")
        if st.form_submit_button("비밀번호 변경", **FSB):
            err = auth.change_password(u["id"], old, new)
            if err:
                st.error(err)
            else:
                st.success("비밀번호를 바꿨어요.")

st.divider()
st.markdown("**기록 초기화**")
names = {"star": "★ 저장한 단어", "missed": "✕ 틀린 단어", "known": "■ 외운 단어",
         "events": "학습 이력 (리포트·XP·레벨)", "att": "출석 기록"}
picked = st.multiselect("지울 기록", list(names), format_func=names.get, key="w_reset_pick")
ok = st.checkbox("정말 지울게요 (되돌릴 수 없어요)", key="w_reset_ok")
st.button("기록 지우기", disabled=not (picked and ok), on_click=do_reset, args=(picked,))
if ss.pop("reset_done", False):
    st.success("선택한 기록을 지웠어요.")
