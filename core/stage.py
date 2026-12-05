"""수준별 하위 페이지 (초등 / 중학교 / 고등학교 × 6쪽).

학습에는 정해진 순서가 없어요. 단어 학습 · 단어 퀴즈 · 지문 읽기 · 지문 퀴즈 · 문법 학습 · 문법 퀴즈 중
어느 쪽에서 시작해도 돼요. 모든 쪽 맨 위에 이 수준의 학습 현황판이 있고, 맨 아래에 다른 학습으로 가는 바로가기가 있어요.
"""
import html

import streamlit as st

from core import data, grammar, reading, store, study, ui
from core.config import STAGES
from core.lesson import GRAMMAR, PASSAGES

ss = st.session_state
PARTS = [("words", "단어 학습"), ("wquiz", "단어 퀴즈"), ("read", "지문 읽기"),
         ("rquiz", "지문 퀴즈"), ("gram", "문법 학습"), ("gquiz", "문법 퀴즈")]
PART_NAME = dict(PARTS)
PART_ICON = {"words": "🃏", "wquiz": "✏️", "read": "📖", "rquiz": "🔎", "gram": "📐", "gquiz": "✅"}
LEVEL_ICON = {"elementary": "🌱", "middle": "🌿", "high": "🌳"}


def path(stage, part):
    return f"app_pages/{stage}_{part}.py"


def progress(stage):
    """각 학습의 (한 것, 전체)"""
    ents = data.STAGE_ENTRIES[stage]
    known = store.marks("known")
    quizzed = sum(store.has_event(e["w"], "first") or store.has_event(e["w"], "hint") for e in ents)
    g_units = GRAMMAR[stage]
    return {
        "words": (sum(e["w"] in known for e in ents), len(ents)),
        "wquiz": (quizzed, len(ents)),
        "read": (reading.scenes_read(stage), len(PASSAGES[stage]["scenes"])),
        "rquiz": (reading.read_done(stage), len(reading.read_ids(stage))),
        "gram": (sum(store.has_event(f"G:{stage}:{u['id']}", "g_learn") for u in g_units), len(g_units)),
        "gquiz": (grammar.gram_done(stage), len(grammar.gram_ids(stage))),
    }


def header(stage, part):
    info = STAGES[stage]
    prog = progress(stage)
    st.markdown(f"<div class='crumb pxt'>~/lesson3/{stage}/{part}</div>"
                f"<h3 style='margin:.1rem 0 .4rem'>{LEVEL_ICON[stage]} {info['name']} · "
                f"{PART_ICON[part]} {PART_NAME[part]}</h3>"
                f"<div class='s' style='color:var(--sub);font-size:.85rem'>{html.escape(PASSAGES[stage]['title'])} · "
                f"문법: {html.escape(info['grammar'])}</div>", unsafe_allow_html=True)
    cells = []
    for p, name in PARTS:
        d, n = prog[p]
        cls = "step" + (" done" if n and d >= n else "") + (" cur" if p == part else "")
        cells.append(f"<div class='{cls}'><b>{PART_ICON[p]} {name}</b><small>{d}/{n}"
                     f"{' ✓' if n and d >= n else ''}</small>"
                     f"<i style='width:{(d / n * 100) if n else 0:.0f}%'></i></div>")
    st.markdown("<div class='steps'>" + "".join(cells) + "</div>", unsafe_allow_html=True)


def footer(stage, part):
    st.divider()
    st.markdown(f"<div class='crumb pxt'>{LEVEL_ICON[stage]} {STAGES[stage]['name']} · 다른 학습 바로가기</div>",
                unsafe_allow_html=True)
    others = [p for p, _ in PARTS if p != part]
    cols = st.columns(3)
    for j, p in enumerate(others):
        with cols[j % 3]:
            st.page_link(path(stage, p), label=PART_NAME[p], icon=PART_ICON[p])


def page(stage, part):
    ui.guard()
    header(stage, part)
    ents = data.STAGE_ENTRIES[stage]
    if part in ("words", "wquiz"):
        star, miss = store.marks("star"), store.marks("missed")
        sources = {f"{STAGES[stage]['name']} 핵심 단어": ents,
                   "★ 저장한 단어": [e for e in ents if e["w"] in star],
                   "✕ 틀린 단어": [e for e in ents if e["w"] in miss]}
        pages = {"cards": path(stage, "words"), "quiz": path(stage, "wquiz")}
        modes = ("cards", "list") if part == "words" else ("quiz",)
        study.study_area(f"st_{stage}", sources, modes, pages)
    elif part == "read":
        reading.reading_page(stage)
    elif part == "rquiz":
        reading.quiz_page(stage)
    elif part == "gram":
        grammar.learn_page(stage)
    else:
        grammar.quiz_page(stage)
    footer(stage, part)
