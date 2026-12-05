"""★ 내 단어 — 저장한 단어 · 틀린 단어 · 외운 단어 (여기서 바로 카드나 퀴즈로 공부)"""
import streamlit as st

from core import auth, classroom, data, store, study, ui
from core.ui import BTN

ss = st.session_state
ui.guard()

if ss.get("mine:fc"):          # 여기서 시작한 카드 / 퀴즈는 이 화면 안에서 이어져요
    study.run_cards("mine")
    st.stop()
if ss.get("mine:qz"):
    study.run_quiz("mine")
    st.stop()

reg = {} if auth.is_guest() else classroom.registry()
kinds = [("star", "★ 저장한 단어"), ("missed", "✕ 틀린 단어"), ("known", "■ 외운 단어")]
for tab, (kind, title) in zip(st.tabs([t for _, t in kinds]), kinds):
    with tab:
        m = store.marks(kind)
        ents = [data.W[w] for w in data.ALL if w in m] + [data.resolve(w, reg) for w in m if w not in data.W]
        if not ents:
            st.info("아직 단어가 없어요.")
            continue
        extra = {e["w"]: {"틀린 횟수": m[e["w"]]} for e in ents} if kind == "missed" else None
        picked = study.word_table(ents, f"mine_{kind}", height=280, extra=extra)
        study.show_word_detail(picked or ents[0], f"mn_{kind}")
        if kind in ("star", "missed"):
            x, y = st.columns(2)
            size = study._sel("mine")["size"]
            if x.button("카드로 공부", key=f"mc_{kind}", **BTN):
                study.start_cards("mine", ents[:size], f"{title} · 세트 1")
                st.rerun()
            if y.button("퀴즈 풀기", key=f"mq_{kind}", **BTN):
                study.start_quiz("mine", ents[:size], f"{title} · 세트 1")
                st.rerun()
        rm = st.multiselect("목록에서 빼기", [e["w"] for e in ents], key=f"rm_{kind}")
        if rm and st.button("빼기", key=f"rmb_{kind}"):
            for w in rm:
                store.unmark(w, kind)
            st.rerun()
