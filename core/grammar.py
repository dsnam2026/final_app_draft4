"""문법 학습 · 문법 퀴즈 — 지문에서 찾아보기(알아차리기) · 규칙 정리 · 퀴즈(고르기 · 빈칸 쓰기 · 문장 배열).

학습 효과를 위한 구성
  · 지문 속 문장에서 목표 문법을 찾아봐요 (의미 있는 맥락에서 알아차리기).
  · 규칙은 표 하나로 짧게 정리해요.
  · 퀴즈에는 고르기(알아보기) · 빈칸 쓰기(직접 만들기) · 문장 배열(어순까지)이 섞여 있어요.
  · 틀리면 힌트(지문 속 예문 한 문장, 해석 없음)를 보고 다시 풀기, 두 번 틀리면 정답과 해설.
"""
import html
import re

import streamlit as st

from core import practice, store, ui
from core.config import XP
from core.lesson import GRAMMAR, PASSAGES
from core.reading import highlight

ss = st.session_state
TYPE_NAME = {"mc": "고르기", "type": "빈칸 쓰기", "order": "문장 배열"}


def _answer_text(it):
    if it["type"] == "mc":
        return [it["opts"][it["a"]]]
    if it["type"] == "type":
        return list(it["answers"])
    return [" ".join(it["chunks"])]


def hint_example(u, it):
    """틀렸을 때 힌트: 같은 문법이 쓰인 지문 속 예문 한 문장 (해석 없음 · 정답이 그대로 들어 있는 문장은 빼요)"""
    answers = [re.sub(r"\s+", " ", a.lower().strip(" .")) for a in _answer_text(it)]
    for ex in u["examples"]:
        plain = re.sub(r"\s*\([^)]*[가-힣][^)]*\)", "", ex).strip()   # '(복수 → 그대로)' 같은 한국어 설명은 빼요
        flat = re.sub(r"\*\*", "", plain).lower()
        if any(re.search(r"(?<![a-z])" + re.escape(a) + r"(?![a-z])", flat) for a in answers if a):
            continue
        body = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", html.escape(plain))
        return f"예문 · <i>{body}</i>"
    return ""


def gram_ids(stage, unit=None):
    return [f"G:{stage}:{u['id']}:{k}" for u in GRAMMAR[stage] if unit in (None, u["id"]) for k in range(len(u["items"]))]


def gram_done(stage, unit=None):
    return sum(store.has_event(i, "g_ok") for i in gram_ids(stage, unit))


def _sentences_with(stage, phrases):
    out = []
    for sc in PASSAGES[stage]["scenes"]:
        for en in sc["en"]:
            if any(ph in en for ph in phrases):
                out.append((sc["title"].split(".")[0], en))
    return out


def _unit_picker(stage, key):
    units = GRAMMAR[stage]
    by_id = {u["id"]: u for u in units}
    uid = ui.sticky_radio("문법", list(by_id), f"gr:{stage}:unit", horizontal=True, label_visibility="collapsed",
                          format_func=lambda i: ("✓ " if (gram_done(stage, i) == len(by_id[i]["items"]) if key == "quiz"
                                                          else store.has_event(f"G:{stage}:{i}", "g_learn")) else "")
                          + by_id[i]["name"])
    return by_id[uid]


def learn_page(stage):
    """문법 학습: 지문에서 찾아보기(알아차리기) · 규칙 정리 · 지문 속 예문"""
    u = _unit_picker(stage, "learn")
    uid = u["id"]
    learned = sum(store.has_event(f"G:{stage}:{x['id']}", "g_learn") for x in GRAMMAR[stage])
    st.markdown(f"<div class='setcard'><div class='t pxt'>GRAMMAR</div><div class='hero-k' style='font-size:1.3rem'>"
                f"{html.escape(u['name'])} <span class='tag lv'>{html.escape(u['tag'])}</span></div>"
                f"<div class='s'>{html.escape(u['summary'])}</div>"
                f"{ui.px_bar(learned / len(GRAMMAR[stage]) * 100, f'익힌 문법 {learned} / {len(GRAMMAR[stage])}')}</div>",
                unsafe_allow_html=True)
    st.markdown("#### 🔍 지문에서 찾아보기")
    st.caption("지문에서 이 문법이 쓰인 문장이에요. 노란색 부분을 소리 내어 읽어 보세요.")
    sents = _sentences_with(stage, u["hl"])

    def block(rows):
        st.markdown("<div class='reading'>" + "".join(
            f"<p class='rl'><span class='tag'>{html.escape(t)}</span> {highlight(en, stage, False, u['hl'])}</p>"
            for t, en in rows) + "</div>", unsafe_allow_html=True)
    block(sents[:8])
    if len(sents) > 8:
        with st.expander(f"더 보기 ({len(sents) - 8}문장)"):
            block(sents[8:])
    ui.speak_bar([("예문 듣기", " ".join(en for _, en in sents[:4]))])
    st.markdown("#### 📏 규칙 정리")
    with st.container(border=True):
        st.markdown(u["rule"])
    st.markdown("#### 📝 지문 속 예문 정리")
    for ex in u["examples"]:
        st.markdown(f"- {ex}")
    done_ = store.has_event(f"G:{stage}:{uid}", "g_learn")
    if st.button("✓ 익힘 표시됨" if done_ else "✓ 이해했어요", key=f"gl:{stage}:{uid}:go", type="primary",
                 disabled=done_, **ui.BTN):
        store.log_event(f"G:{stage}:{uid}", "g_learn", XP["learn"])
        st.rerun()


def quiz_page(stage):
    """문법 퀴즈: 고르기 · 빈칸 쓰기 · 문장 배열, 못 맞힌 문제만 다시 풀기"""
    u = _unit_picker(stage, "quiz")
    uid = u["id"]
    n, done = len(u["items"]), gram_done(stage, uid)
    st.markdown(f"<div class='setcard'><div class='t pxt'>GRAMMAR QUIZ</div><div class='hero-k' style='font-size:1.3rem'>"
                f"{html.escape(u['name'])} <span class='tag lv'>{html.escape(u['tag'])}</span></div>"
                f"<div class='s'>고르기 · 빈칸 쓰기 · 문장 배열 문제가 섞여 있어요.</div>"
                f"{ui.px_bar(done / n * 100, f'맞힌 문제 {done} / {n}')}</div>", unsafe_allow_html=True)
    with st.expander("규칙 다시 보기"):
        st.markdown(u["rule"])
    only_wrong = st.toggle("아직 못 맞힌 문제만 보기", key=f"gr:{stage}:{uid}:wrong",
                           help="한 번 풀어 본 뒤 켜면 틀린 문제만 다시 풀 수 있어요.")
    shown = 0
    for k, it in enumerate(u["items"]):
        iid = f"G:{stage}:{uid}:{k}"
        if only_wrong and (practice.done_before(iid, "g") or practice.state(iid)["ok"]):
            continue
        shown += 1
        with st.container(border=True):
            badge = " · ✓ 맞힌 문제" if practice.done_before(iid, "g") else ""
            st.caption(f"{k + 1}번 · {TYPE_NAME[it['type']]}{badge}")
            xp = (XP["gram"], XP["gram_retry"])
            if it["type"] == "mc":
                practice.mc(iid, "g", it["q"], it["opts"], it["a"], it["why"], hint_example(u, it), None, xp)
            elif it["type"] == "type":
                practice.typed(iid, "g", it["q"], it["answers"], it["why"], hint_example(u, it), xp)
            else:
                practice.order(iid, "g", it["q"], it["chunks"], it["why"], hint_example(u, it), xp)
    if only_wrong and not shown:
        ui.banner("모든 문제를 맞혔어요! 다른 문법도 도전해 보세요.", "ok", "cheer")
    if all(store.has_event(i, "g_ok") for i in gram_ids(stage, uid)) and not store.has_event(f"G:{stage}:{uid}", "g_clear"):
        store.log_event(f"G:{stage}:{uid}", "g_clear", XP["unit_clear"])
        store.flash(f"'{u['name']}' 퀴즈 완료!  +{XP['unit_clear']} XP")
        ss.balloons = True
