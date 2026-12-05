"""지문 읽기 · 지문 퀴즈 — 장면별 읽기(핵심 단어 · 문법 표시 · 듣기 · 해석) · 이해 확인 · 마무리 활동.

학습 효과를 위한 구성
  · 읽기 전: 주제를 떠올리는 질문과 핵심 단어로 배경지식을 깨워요.
  · 한 장면씩 읽고, 지문 퀴즈에서 장면마다 확인 문제를 풀어요 (퀴즈에서도 장면을 다시 펼쳐 근거를 찾을 수 있어요).
  · 해석은 숨겨 두고 필요할 때만 열어요 (스스로 읽어 보는 힘을 길러요).
  · 문법 표시를 켜면 문법 학습에서 배울 표현이 지문 속에서 어떻게 쓰였는지 보여요.
  · 마무리 활동(짝짓기 · 주제 고르기)으로 전체 내용을 정리해요.
"""
import html
import re

import streamlit as st

from core import data, practice, store, ui
from core.config import XP
from core.lesson import GRAMMAR, PASSAGES

ss = st.session_state


def read_ids(stage):
    p = PASSAGES[stage]
    return [f"R:{stage}:{i}" for i in range(len(p["scenes"]))] + [f"R:{stage}:f{j}" for j in range(len(p["final"]))]


def read_done(stage):
    return sum(store.has_event(i, "r_ok") for i in read_ids(stage))


# ───────────────────────── 지문 표시 (핵심 단어 · 문법) ─────────────────────────
def _vocab_re(stage):
    """이 단계 핵심 단어(변형 · 두 단어 표현 포함)를 한 번에 찾는 정규식 + 단어별 정규식"""
    ents = sorted(data.STAGE_ENTRIES[stage], key=lambda e: -len(e["w"]))
    rx = re.compile("|".join(f"(?:{data.word_pattern(e['w'])})" for e in ents), re.I)
    return rx, [(re.compile(data.word_pattern(e["w"]), re.I), e) for e in ents]


def _mark_vocab(seg, rx, each):
    def rep(m):
        word = m.group(0)
        e = next((e for r, e in each if r.fullmatch(word)), None)
        return f"<abbr class='vw' title='{html.escape(e['w'])} · {html.escape(e['k'])}'>{word}</abbr>" if e else word
    return rx.sub(rep, seg)


def highlight(text, stage, vocab=True, grams=None):
    """지문 한 줄 → HTML (핵심 단어 밑줄 + 뜻 말풍선, 목표 문법 노란 형광펜)"""
    rx, by_stem = _vocab_re(stage)
    esc = html.escape(text, quote=False)
    vmark = (lambda s: _mark_vocab(s, rx, by_stem)) if vocab else (lambda s: s)
    if not grams:
        return vmark(esc)
    pats = sorted({html.escape(g, quote=False) for g in grams}, key=len, reverse=True)
    grx = re.compile("|".join(re.escape(g) for g in pats))
    out, pos = [], 0
    for m in grx.finditer(esc):
        out.append(vmark(esc[pos:m.start()]))
        out.append(f"<span class='gm'>{vmark(m.group(0))}</span>")
        pos = m.end()
    out.append(vmark(esc[pos:]))
    return "".join(out)


def grammar_phrases(stage):
    return [h for u in GRAMMAR[stage] for h in u["hl"]]


# ───────────────────────── 지문 읽기 페이지 ─────────────────────────
def scenes_read(stage):
    return sum(store.has_event(f"R:{stage}:{i}", "r_read") for i in range(len(PASSAGES[stage]["scenes"])))


def _scene_text(stage, sc, show_v=True, grams=None, show_k=False):
    body = []
    for en, ko in zip(sc["en"], sc["ko"]):
        body.append(f"<p class='rl'>{highlight(en, stage, show_v, grams)}</p>"
                    + (f"<p class='rk'>{html.escape(ko)}</p>" if show_k else ""))
    st.markdown(f"<div class='reading'>{''.join(body)}</div>", unsafe_allow_html=True)


def reading_page(stage):
    """장면별 읽기: 핵심 단어 표시 · 문법 표시 · 듣기 · 해석 (확인 문제는 '지문 퀴즈' 페이지)"""
    p = PASSAGES[stage]
    scenes = p["scenes"]
    n_read = scenes_read(stage)
    st.markdown(f"<div class='setcard'><div class='t pxt'>READING</div><div class='hero-k' style='font-size:1.3rem'>"
                f"{html.escape(p['title'])}</div><div class='s'>{html.escape(p['intro'])}</div>"
                f"{ui.px_bar(n_read / len(scenes) * 100, f'읽은 장면 {n_read} / {len(scenes)}')}</div>",
                unsafe_allow_html=True)
    marks_ = ["✓ " if store.has_event(f"R:{stage}:{i}", "r_read") else "" for i in range(len(scenes))]
    cur = ui.sticky_radio("장면", list(range(len(scenes))), f"rd:{stage}:scene", horizontal=True,
                          label_visibility="collapsed", format_func=lambda i: f"{marks_[i]}Scene {i + 1}")
    c1, c2, c3 = st.columns(3)
    show_v = c1.toggle("핵심 단어 표시", value=True, key=f"rd:{stage}:v")
    show_g = c2.toggle("문법 표시", value=False, key=f"rd:{stage}:g", help="문법 학습에서 배울 표현을 노란색으로 보여 줘요.")
    show_k = c3.toggle("해석 함께 보기", value=False, key=f"rd:{stage}:k", help="스스로 읽어 보다가 어려울 때 켜세요.")
    if show_v or show_g:
        st.caption(("밑줄 = 핵심 단어 (마우스를 올리면 뜻)" if show_v else "") + (" · " if show_v and show_g else "")
                   + ("노란색 = 목표 문법" if show_g else ""))
    sc = scenes[cur]
    if cur == 0:
        ui.banner(f"<b>읽기 전에</b> · {html.escape(p['before'])}", "info", "idle")
    st.markdown(f"#### {html.escape(sc['title'])}")
    ui.speak_bar([("장면 듣기", " ".join(sc["en"]))])
    _scene_text(stage, sc, show_v, grammar_phrases(stage) if show_g else None, show_k)
    if not show_k:
        with st.expander("한국어 해석 보기"):
            for ko in sc["ko"]:
                st.write(ko)
    text = " ".join(sc["en"])
    here = [e for e in data.STAGE_ENTRIES[stage] if re.search(data.word_pattern(e["w"]), text, re.I)]
    if here:
        st.markdown("<div class='chips'>" + "".join(
            f"<span class='chip'>{html.escape(e['w'])}<small>{html.escape(e['k'])}</small></span>" for e in here)
            + "</div>", unsafe_allow_html=True)
    last = cur == len(scenes) - 1
    iid = f"R:{stage}:{cur}"
    was = store.has_event(iid, "r_read")
    label = ("✓ 읽음 표시됨" if was else "✓ 읽었어요") + ("" if last else " · 다음 장면 ▶")
    if st.button(label, key=f"rd:{stage}:next{cur}", type="primary", disabled=was and last, **ui.BTN):
        if not was:
            store.log_event(iid, "r_read", XP["scene"])
        if not last:
            ui.set_sticky(f"rd:{stage}:scene", cur + 1)
        elif scenes_read(stage) == len(scenes):
            store.flash("📖 지문을 끝까지 읽었어요!")
        st.rerun()


# ───────────────────────── 지문 퀴즈 페이지 ─────────────────────────
def quiz_page(stage):
    """장면별 이해 확인 문제 + 마무리 활동 (짝짓기 · 주제 고르기)"""
    p = PASSAGES[stage]
    ids = read_ids(stage)
    done = read_done(stage)
    st.markdown(f"<div class='setcard'><div class='t pxt'>READING QUIZ</div><div class='hero-k' style='font-size:1.3rem'>"
                f"{html.escape(p['title'])}</div><div class='s'>장면마다 한 문제씩 있어요. 지문 속 근거 문장을 찾아보며 풀어 보세요.</div>"
                f"{ui.px_bar(done / len(ids) * 100, f'맞힌 문제 {done} / {len(ids)}')}</div>", unsafe_allow_html=True)
    only_wrong = st.toggle("아직 못 맞힌 문제만 보기", key=f"rq:{stage}:wrong")
    for i, sc in enumerate(p["scenes"]):
        iid = f"R:{stage}:{i}"
        if only_wrong and (practice.done_before(iid, "r") or practice.state(iid)["ok"]):
            continue
        q = sc["q"]
        with st.container(border=True):
            st.caption(f"{i + 1}번 · {sc['title']}" + (" · ✓ 맞힌 문제" if practice.done_before(iid, "r") else ""))
            with st.expander("이 장면 다시 읽기"):
                _scene_text(stage, sc)
            practice.mc(iid, "r", q["q"], q["opts"], q["a"], q["why"], "지문을 다시 읽고 근거가 되는 문장을 찾아보세요.",
                        q["evidence"], (XP["read"], XP["read_retry"]))
    st.markdown("#### 마무리 활동")
    for j, f in enumerate(p["final"]):
        iid = f"R:{stage}:f{j}"
        if only_wrong and (practice.done_before(iid, "r") or practice.state(iid)["ok"]):
            continue
        with st.container(border=True):
            if practice.done_before(iid, "r"):
                st.caption("✓ 맞힌 문제")
            if f["type"] == "match":
                _match(iid, f)
            else:
                practice.mc(iid, "r", f["q"], f["opts"], f["a"], f["why"], "이야기의 마지막 부분을 다시 읽어 보세요.",
                            None, (XP["read"], XP["read_retry"]))
    if only_wrong and all(practice.done_before(i, "r") or practice.state(i)["ok"] for i in ids):
        ui.banner("모든 문제를 맞혔어요!", "ok", "cheer")
    _clear_bonus(stage, ids)


def _match(iid, f):
    st.markdown(f["q"])
    s = practice.state(iid)
    picks = []
    for k, row in enumerate(f["rows"]):
        a, b = st.columns([2, 3])
        a.markdown(f"**{html.escape(row)}**")
        picks.append(b.selectbox(row, ["선택하세요", *practice.shuffled(iid, f["opts"])], key=f"{iid}:m{k}",
                                 label_visibility="collapsed", disabled=s["ok"]))
    ready = all(x != "선택하세요" for x in picks)
    if not s["ok"] and st.button("확인", key=f"{iid}:go", disabled=not ready, **ui.BTN):
        practice.submit(iid, "r", picks == list(f["answer"]), XP["read"], XP["read_retry"])
        st.rerun()
    if s["last"] is not None and not s["ok"]:
        wrong = [f["rows"][k] for k, (x, y) in enumerate(zip(picks, f["answer"])) if x != y]
        if wrong:
            st.caption("다시 볼 나라: " + ", ".join(wrong))
    practice.feedback(iid, f["why"], "틀린 나라의 장면을 다시 읽어 보세요.", " / ".join(
        f"{r} → {a}" for r, a in zip(f["rows"], f["answer"])))


def _clear_bonus(stage, ids):
    if all(store.has_event(i, "r_ok") for i in ids) and not store.has_event(f"R:{stage}", "r_clear"):
        store.log_event(f"R:{stage}", "r_clear", XP["unit_clear"])
        store.flash(f"지문 학습 완료!  +{XP['unit_clear']} XP")
        ss.balloons = True
