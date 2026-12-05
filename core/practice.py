"""지문 확인 문제 · 문법 연습 문제의 공통 처리: 채점 → 피드백 → 기록(XP).

학습 효과를 위한 규칙
  · 틀리면 바로 정답을 보여 주지 않고 힌트를 준 뒤 다시 풀게 해요 (스스로 찾아보기).
  · 두 번 틀리면 정답과 해설을 보여 줘요 (막혀서 포기하지 않게).
  · 맞히면 왜 맞는지 해설과 근거를 보여 줘요.
  · 처음 시도의 정답 여부를 기록해 리포트(첫 시도 정답률)에 써요. 이미 맞힌 문제는 다시 풀어도 기록하지 않아요.
"""
import html
import random
import re

import streamlit as st

from core import store, ui
from core.ui import BTN, FSB

ss = st.session_state


def state(iid):
    return ss.setdefault("_pr", {}).setdefault(iid, dict(tries=0, ok=False, last=None))


def done_before(iid, p):
    return store.has_event(iid, f"{p}_ok")


def shuffled(iid, items):
    """문항마다 항상 같은 순서로 섞기 (다시 그려도 보기 순서가 바뀌지 않게)"""
    out = list(items)
    random.Random(iid).shuffle(out)
    if len(out) > 1 and out == list(items):
        out = out[1:] + out[:1]
    return out


def norm(s):
    s = (s or "").replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"').lower()
    s = re.sub(r"\s+", " ", s).strip()
    return s.rstrip(".!?").strip()


def submit(iid, p, correct, xp_first, xp_retry):
    """p: 'r'(지문) / 'g'(문법)"""
    s = state(iid)
    s["tries"] += 1
    s["last"] = bool(correct)
    prior = done_before(iid, p)
    if correct:
        s["ok"] = True
        if not prior:
            store.log_event(iid, f"{p}_ok", xp_first if s["tries"] == 1 else xp_retry)
    elif not prior:
        store.log_event(iid, f"{p}_ng", 0)


def feedback(iid, why, hint, answer_text, evidence=None):
    """채점 결과 보여 주기 (맞힘 / 1번 틀림 → 힌트 / 2번 이상 틀림 → 정답과 해설). hint는 HTML 조각이에요."""
    s = state(iid)
    if s["last"] is None:
        return
    ev = f"<br><small>근거: <mark>{html.escape(evidence)}</mark></small>" if evidence else ""
    if s["ok"]:
        ui.banner(f"정답이에요! {html.escape(why)}{ev}", "ok", "cheer")
    elif s["tries"] >= 2:
        ui.banner(f"정답은 <b>{html.escape(answer_text)}</b> 이에요. {html.escape(why)}{ev}", "info", "idle")
    else:
        ui.banner(f"아쉬워요! 다시 해 볼까요?<br>{hint}", "bad", "sad")


def mc(iid, p, q, opts, a, why, hint="", evidence=None, xp=(5, 2)):
    """고르기 문제 (opts[a]가 정답)"""
    answer = opts[a]
    view = shuffled(iid, opts)
    s = state(iid)
    pick = st.radio(q, view, index=None, key=f"{iid}:mc", disabled=s["ok"])
    if not s["ok"] and st.button("확인", key=f"{iid}:go", disabled=pick is None, **BTN):
        submit(iid, p, pick == answer, *xp)
        st.rerun()
    feedback(iid, why, hint or "보기를 하나씩 다시 읽어 보세요.", answer, evidence)


def typed(iid, p, q, answers, why, hint="", xp=(5, 2)):
    """빈칸 쓰기 문제 (answers 중 하나와 같으면 정답, 대소문자·끝 문장부호 무시)"""
    s = state(iid)
    st.markdown(html.escape(q).replace("\n", "<br>"), unsafe_allow_html=True)
    if s["ok"]:
        st.text_input("답", value=answers[0], key=f"{iid}:done", disabled=True, label_visibility="collapsed")
    else:
        with st.form(f"{iid}:form"):
            val = st.text_input("답", key=f"{iid}:ty", label_visibility="collapsed", placeholder="빈칸에 들어갈 말을 쓰세요")
            go = st.form_submit_button("확인", key=f"{iid}:sub", **FSB)
        if go and val.strip():
            submit(iid, p, norm(val) in {norm(a) for a in answers}, *xp)
            st.rerun()
    feedback(iid, why, hint or "규칙 표를 다시 보고 써 보세요.", answers[0])


def order(iid, p, q, chunks, why, hint="", xp=(5, 2)):
    """문장 배열 문제: 단어 카드를 순서대로 골라 문장 만들기"""
    s = state(iid)
    st.markdown(html.escape(q))
    cards = shuffled(iid, chunks)
    st.markdown(" ".join(f"<span class='chip'>{html.escape(c)}</span>" for c in cards), unsafe_allow_html=True)
    picked = st.multiselect("순서대로 고르기", cards, key=f"{iid}:ord", disabled=s["ok"],
                            placeholder="첫 단어부터 차례로 누르세요", label_visibility="collapsed")
    if picked:
        st.markdown(f"<div class='exbox'><div class='en'>{html.escape(' '.join(picked))}</div></div>",
                    unsafe_allow_html=True)
    if not s["ok"] and st.button("확인", key=f"{iid}:go", disabled=len(picked) != len(chunks), **BTN):
        submit(iid, p, picked == list(chunks), *xp)
        st.rerun()
    if not s["ok"] and len(picked) != len(chunks):
        st.caption(f"카드 {len(chunks)}개를 모두 고르면 '확인'을 누를 수 있어요. 잘못 고른 카드는 ✕로 빼요.")
    feedback(iid, why, hint or "주어와 동사를 먼저 찾아 보세요.", " ".join(chunks))
