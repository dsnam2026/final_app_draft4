"""로그인 · 새로 가입(학생 / 선생님) · 게스트"""
import streamlit as st

from core import auth, db, ui
from core.config import APP_NAME
from core.ui import BTN, FSB

st.markdown(f"<div class='hero'>{ui.sprite_html('cheer', 8)}<div><div class='hero-t mono'>print(\"Hello, World!\")</div>"
            f"<div class='hero-k mono'>{APP_NAME}</div>"
            f"<div class='hero-p'>Lesson 3 · Hello Around the World<br>"
            f"단어 · 지문 · 문법으로 세계의 인사를 배워요. 로그인하면 기록·XP·출석이 계정에 남아요.</div></div></div>",
            unsafe_allow_html=True)
ui.video_button()

problem = db.connection_problem()
ready = not problem
if problem:
    st.warning(f"데이터베이스(Supabase)에 연결되지 않아서 지금은 게스트로만 쓸 수 있어요.  \n**원인:** {problem}")
    if st.button("연결 다시 확인", key="db_retry"):
        db.health.clear()
        db._client.clear()
        st.rerun()

t1, t2, t3 = st.tabs(["로그인", "새로 가입", "게스트"])
with t1, st.form("login"):
    u = st.text_input("ID", key="li_id")
    p = st.text_input("비밀번호", type="password", key="li_pw")
    if st.form_submit_button("로그인", type="primary", disabled=not ready, **FSB):
        if auth.login(u, p):
            st.rerun()
        else:
            st.error("ID 또는 비밀번호가 맞지 않아요. 비밀번호를 잊었다면 선생님께 초기화를 부탁하세요.")

with t2:
    role = st.radio("가입 유형", ["student", "teacher"], horizontal=True, key="rg_role",
                    format_func={"student": "학생", "teacher": "선생님"}.get)
    with st.form("reg"):
        u = st.text_input("ID (2~16자)", key="rg_id")
        p = st.text_input("비밀번호 (4자 이상)", type="password", key="rg_pw")
        name = st.text_input("이름", max_chars=20, key="rg_name",
                             placeholder="선생님이 알아볼 수 있게 실제 이름을 써 주세요" if role == "student" else "예: 박지은 선생님")
        code = ""
        if role == "student":
            code = st.text_input("학급 코드 (선택)", max_chars=6, key="rg_code",
                                 placeholder="선생님께 받은 6자리 코드 · 없으면 비워 두세요")
        if st.form_submit_button("가입하기", type="primary", disabled=not ready, **FSB):
            err = auth.register(u, p, name, role, code)
            if err:
                st.error(err)
            else:
                st.rerun()

with t3:
    st.write("가입 없이 바로 써 볼 수 있어요. 기록은 창을 닫으면 사라져요.")
    if st.button("게스트로 시작", **BTN):
        auth.start_guest()
        st.rerun()
