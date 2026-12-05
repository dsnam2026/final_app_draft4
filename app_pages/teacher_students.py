"""선생님 · 학생 관리 — 번호 · 검색 · 번호 바꾸기 · 비밀번호 초기화 · 한꺼번에 등록"""
import pandas as pd
import streamlit as st

from core import auth, classroom, db, ui
from core.ui import BTN, DF, DLB, FSB

ss = st.session_state
u = ui.guard(role="teacher")
st.subheader("학생 관리")
cls = classroom.pick_teacher_class()
cid = cls["id"]
st.caption(f"학급 코드 **{cls['join_code']}** · 학생이 직접 가입하면 다음 번호가 자동으로 붙어요.")

roster = db.roster(cid)
msg = ss.pop("ts_msg", None)
if msg:
    ui.banner(msg, "ok", "cheer")


def when(ts):
    if not ts:
        return "—"
    return pd.to_datetime(ts, utc=True).tz_convert("Asia/Seoul").strftime("%Y-%m-%d %H:%M")


def matches(s, q):
    q = q.strip().lower()
    if not q:
        return True
    if q.isdigit():
        return s["serial_no"] == int(q)
    return q in s["display_name"].lower() or q in s["username"].lower()


st.markdown(f"#### 학급 명단 · {len(roster)}명")
if not roster:
    st.info("아직 학생이 없어요. 학급 코드를 알려 주거나 아래 '학생 한꺼번에 등록'을 써 보세요.")
else:
    q = st.text_input("검색 (번호 · 이름 · ID)", key="ts_q", placeholder="예: 12, 김민준, minjun")
    shown = [s for s in roster if matches(s, q)]
    if shown:
        st.dataframe(pd.DataFrame([{"번호": s["serial_no"], "이름": s["display_name"], "ID": s["username"],
                                    "들어온 날": when(s["joined_at"]), "마지막 접속": when(s.get("last_seen"))}
                                   for s in shown]),
                     hide_index=True, height=min(420, 38 + 35 * len(shown)), **DF)
    else:
        st.warning("검색 결과가 없어요.")
    st.download_button("명단 내려받기 (.csv)",
                       pd.DataFrame([{"번호": s["serial_no"], "이름": s["display_name"], "ID": s["username"]}
                                     for s in roster]).to_csv(index=False).encode("utf-8-sig"),
                       f"명단_{cls['name']}.csv", "text/csv", **DLB)

    if shown:
        st.markdown("#### 학생 한 명 관리")
        by_id = {s["id"]: s for s in shown}
        sid = ui.sticky_select("학생", list(by_id), "ts_student",
                               format_func=lambda i: f"{by_id[i]['serial_no']}번 {by_id[i]['display_name']} ({by_id[i]['username']})")
        s = by_id[sid]
        a, b = st.columns(2)
        with a.form(f"no_{sid}"):
            new_no = st.number_input("번호", min_value=1, max_value=999, value=s["serial_no"], step=1, key=f"ts_no_{sid}")
            if st.form_submit_button("번호 저장", **FSB):
                other = db.set_serial(cid, sid, int(new_no))
                swapped = next((x for x in roster if x["id"] == other), None)
                ss.ts_msg = (f"{s['display_name']} 학생은 이제 {int(new_no)}번이에요."
                             + (f" {swapped['display_name']} 학생은 {s['serial_no']}번이 됐어요." if swapped else ""))
                st.rerun()
        with b.form(f"nm_{sid}"):
            new_name = st.text_input("이름", value=s["display_name"], max_chars=20, key=f"ts_name_{sid}")
            if st.form_submit_button("이름 저장", **FSB) and new_name.strip():
                db.update_user(sid, display_name=new_name.strip())
                ss.ts_msg = f"이름을 '{new_name.strip()}'(으)로 바꿨어요."
                st.rerun()
        x, y, z = st.columns(3)
        if x.button("비밀번호 초기화", key=f"rp_{sid}", **BTN):
            pw = auth.reset_password(sid)
            ss.ts_msg = f"{s['display_name']} ({s['username']}) 학생의 새 임시 비밀번호: <b>{pw}</b>"
            st.rerun()
        if y.button("개인 리포트 보기", key=f"rep_{sid}", **BTN):
            ui.set_sticky("tr_class", cid)
            ui.set_sticky("tr_view", "student")
            ui.set_sticky("tr_student", sid)
            st.switch_page("app_pages/teacher_reports.py")
        with z:
            sure = st.checkbox("학급에서 뺄게요", key=f"rmok_{sid}")
            if st.button("학급에서 빼기", key=f"rm_{sid}", disabled=not sure, **BTN):
                db.unenroll(cid, sid)
                ss.ts_msg = f"{s['display_name']} 학생을 학급에서 뺐어요. (계정과 학습 기록은 남아 있어요)"
                st.rerun()

with st.expander("학생 한꺼번에 등록", expanded=not roster):
    st.caption("한 줄에 한 명씩 이름을 번호 순서대로 적으면 계정이 만들어지고 번호가 붙어요. "
               "ID는 'ID 앞부분 + 두 자리 숫자'가 되고, 임시 비밀번호가 만들어져요.")
    with st.form("bulk"):
        names = st.text_area("학생 이름", height=160, placeholder="김민준\n이서연\n박지호", key="bk_names")
        prefix = st.text_input("ID 앞부분", placeholder="예: 1-3-  → 1-3-01, 1-3-02 …", max_chars=12, key="bk_prefix")
        go = st.form_submit_button("계정 만들기", type="primary", **FSB)
    if go:
        lines = [n.strip() for n in names.splitlines() if n.strip()]
        if not lines:
            st.error("이름을 한 명 이상 적어 주세요.")
        elif len(lines) > 60:
            st.error("한 번에 60명까지 등록할 수 있어요.")
        else:
            try:
                with st.spinner("계정을 만드는 중…"):
                    ss.ts_bulk = auth.bulk_create(cid, lines, prefix or cls["join_code"].lower())
                st.rerun()
            except db.DBError as e:
                st.error(str(e))
    if ss.get("ts_bulk"):
        st.success(f"{len(ss.ts_bulk)}명의 계정을 만들었어요. 임시 비밀번호는 다시 보여 주지 않으니 지금 내려받아 두세요. "
                   "(잊으면 '비밀번호 초기화'로 새로 만들 수 있어요)")
        bulk = pd.DataFrame(ss.ts_bulk)
        st.dataframe(bulk, hide_index=True, **DF)
        st.download_button("ID · 임시 비밀번호 내려받기 (.csv)", bulk.to_csv(index=False).encode("utf-8-sig"),
                           f"새계정_{cls['name']}.csv", "text/csv", **DLB)
        if st.button("다 받았어요 · 목록 숨기기", key="bk_done"):
            ss.pop("ts_bulk", None)
            st.rerun()

if len(roster) > 1:
    with st.expander("번호 다시 매기기"):
        order = st.radio("순서", ["name", "joined"], horizontal=True, key="rn_order",
                         format_func={"name": "이름 가나다순", "joined": "들어온 순서"}.get)
        sure = st.checkbox("모든 학생의 번호를 1번부터 다시 매길게요", key="rn_ok")
        if st.button("번호 다시 매기기", disabled=not sure, key="rn_go"):
            key = (lambda s: s["display_name"]) if order == "name" else (lambda s: s["joined_at"] or "")
            db.renumber(cid, [s["id"] for s in sorted(roster, key=key)])
            ss.ts_msg = "번호를 다시 매겼어요."
            st.rerun()
