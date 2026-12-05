"""카드 · 퀴즈 · 단어장 — 단어 학습 엔진.

단계별 '단어 학습'·'단어 퀴즈' 페이지, 학급 단어장, 내 단어가 모두 이 코드를 함께 써요.
ns(이름표)마다 진행 상황을 따로 저장해서, 다른 페이지에 다녀와도 보던 카드·문제가 그대로 있어요.
"""
import difflib
import html
import random
import re
import string

import pandas as pd
import streamlit as st

from core import data, store, ui
from core.config import SIZES, XP
from core.ui import BTN, DF, FSB

ss = st.session_state

MENU = {"cards": "카드", "quiz": "퀴즈", "list": "단어장"}
KIND_LABEL = {"en2ko": "영어 → 뜻 고르기", "ko2en": "뜻 → 영어 고르기", "spell": "철자 쓰기"}


def _k(ns, name):
    return f"{ns}:{name}"


def study_area(ns, sources, modes=tuple(MENU), pages=None):
    """sources: {이름: [단어 항목]} — 첫 번째가 기본.
    modes: 보여 줄 메뉴 (카드 / 퀴즈 / 단어장). 하나뿐이면 메뉴 없이 바로 보여 줘요.
    pages: {"cards": 페이지 경로, "quiz": 페이지 경로} — 카드↔퀴즈를 다른 페이지로 이어 줄 때"""
    ss[_k(ns, "pages")] = pages or {}
    goto = ss.pop(_k(ns, "goto"), None)
    if goto in modes:
        ui.set_sticky(_k(ns, "menu"), goto)
    if len(modes) > 1:
        menu = ui.sticky_radio("메뉴", list(modes), _k(ns, "menu"), format_func=MENU.get, horizontal=True,
                               label_visibility="collapsed")
    else:
        menu = modes[0]
    if menu == "cards":
        page_cards(ns, sources)
    elif menu == "quiz":
        page_quiz(ns, sources)
    else:
        page_list(ns, sources)


def _go(ns, mode):
    """카드 ↔ 퀴즈 이동: 다른 페이지면 그 페이지로, 같은 페이지면 메뉴만 바꿔요."""
    target = ss.get(_k(ns, "pages"), {}).get(mode)
    ss[_k(ns, "goto")] = mode
    if target:
        st.switch_page(target)
    st.rerun()


# ───────────────────────── 학습 범위(세트) 선택 ─────────────────────────
def _sel(ns):
    return ss.setdefault(_k(ns, "sel"), dict(src=None, size=20, setno=0, shuffle=False, show_k=True))


def current_set(ns, sources):
    sel = _sel(ns)
    src = sel["src"] if sel["src"] in sources else next(iter(sources))
    ents = sources[src]
    sets = [ents[i:i + sel["size"]] for i in range(0, len(ents), sel["size"])]
    if not sets:
        return [], ""
    j = min(sel["setno"], len(sets) - 1)
    return sets[j], f"{src} · 세트 {j + 1}"


def chips_html(ents, known, miss, star, show_k):
    out = []
    for e in ents:
        w = e["w"]
        cls = "chip" + (" k" if w in known else "") + (" m" if w in miss else "")
        mark_ = ("★ " if w in star else "") + ("✓ " if w in known else "")
        label = f"{mark_}{html.escape(w)}"
        if show_k:
            label += f"<small>{html.escape(e['k'])}</small>"
        out.append(f"<span class='{cls}'>{label}</span>")
    return "<div class='chips'>" + "".join(out) + "</div>"


def render_picker(ns, sources):
    sel = _sel(ns)
    star, miss, known = store.marks("star"), store.marks("missed"), store.marks("known")
    names = {s: f"{s} ({len(v):,})" for s, v in sources.items()}
    codes = list(names)
    if sel["src"] not in codes:
        sel["src"] = codes[0]
    sel["src"] = st.radio("공부할 단어", codes, index=codes.index(sel["src"]), format_func=names.get,
                          horizontal=True, label_visibility="collapsed", key=_k(ns, "w_src"))
    c1, c2 = st.columns([1, 3])
    sel["size"] = c1.selectbox("세트 크기", SIZES, index=SIZES.index(sel["size"]), key=_k(ns, "w_size"))
    ents = sources[sel["src"]]
    sets = [ents[i:i + sel["size"]] for i in range(0, len(ents), sel["size"])]
    if not sets:
        st.info("아직 이 목록에 단어가 없어요. 다른 단어 묶음을 골라 보세요.")
        return
    sel["setno"] = min(sel["setno"], len(sets) - 1)

    def label(j):
        s = sets[j]
        return f"세트 {j + 1} · {s[0]['w']} ~ {s[-1]['w']} · ✓ {sum(e['w'] in known for e in s)}/{len(s)}"
    sel["setno"] = c2.selectbox("세트", list(range(len(sets))), index=sel["setno"], format_func=label,
                                key=_k(ns, "w_setno"))
    t1, t2 = st.columns(2)
    sel["shuffle"] = t1.toggle("순서 섞기", value=sel["shuffle"], key=_k(ns, "w_shuffle"))
    sel["show_k"] = t2.toggle("단어 뜻도 보기", value=sel.get("show_k", True), key=_k(ns, "w_showk"))
    cur = sets[sel["setno"]]
    done = sum(e["w"] in known for e in cur)
    st.markdown(
        f"<div class='setcard'><div class='t pxt'>SET {sel['setno'] + 1}</div>"
        f"<div class='s'>{html.escape(sel['src'])} · 단어 {len(cur)}개 · 외운 단어 {done}개</div>"
        f"{chips_html(cur, known, miss, star, sel.get('show_k', True))}"
        f"<div class='legend'>회색 = 외운 단어 · 빨강 = 틀린 단어 · ★ = 저장</div></div>", unsafe_allow_html=True)
    st.markdown(ui.px_bar(done / len(cur) * 100, f"CLEAR {done} / {len(cur)}", "var(--acc)"), unsafe_allow_html=True)


def ordered(ns, ents):
    return random.sample(ents, len(ents)) if _sel(ns)["shuffle"] else list(ents)


# ───────────────────────── 플래시카드 ─────────────────────────
def start_cards(ns, deck, label):
    if deck:
        ss[_k(ns, "fc")] = dict(order=ordered(ns, deck), i=0, label=label)


def toggle_known(w, known):
    if w in known:
        store.unmark(w, "known")
    else:
        store.mark(w, "known")
        if not store.has_event(w, "known"):
            store.log_event(w, "known", XP["known"])
        elif store.stamp():
            store.flash(f"오늘 출석 완료!  +{XP['attend']} XP")


def page_cards(ns, sources):
    fc = ss.get(_k(ns, "fc"))
    if not fc:
        render_picker(ns, sources)
        deck, label = current_set(ns, sources)
        if st.button("플래시카드 시작", type="primary", disabled=not deck, key=_k(ns, "fc_start"), **BTN):
            start_cards(ns, deck, label)
            st.rerun()
        return
    run_cards(ns)


def run_cards(ns):
    fc = ss[_k(ns, "fc")]
    order, i = fc["order"], fc["i"]
    n, e = len(order), order[fc["i"]]
    w = e["w"]
    a, b = st.columns([4, 1])
    a.markdown(ui.px_bar((i + 1) / n * 100, f"{i + 1} / {n} · {fc['label']}", "var(--acc)"), unsafe_allow_html=True)
    if b.button("✕ 나가기", key=_k(ns, "fc_exit"), **BTN):
        ss.pop(_k(ns, "fc"), None)
        st.rerun()
    star, known = store.marks("star"), store.marks("known")
    ui.show_card(e)
    if ss.show_ex and data.examples_for(e):
        st.caption(data.example_source(e))
    p1, p2 = st.columns(2)
    if p1.button("◀ 이전", key=_k(ns, "fc_prev"), disabled=i == 0, **BTN):
        fc["i"] -= 1
        st.rerun()
    if p2.button("다음 ▶", key=_k(ns, "fc_next"), type="primary", disabled=i == n - 1, **BTN):
        fc["i"] += 1
        st.rerun()
    c2, c3 = st.columns(2)
    if c2.button("★ 저장됨" if w in star else "☆ 저장", key=_k(ns, "fc_star"), **BTN):
        (store.unmark if w in star else store.mark)(w, "star")
        st.rerun()
    if c3.button("■ 외웠어요" if w in known else "□ 외웠어요", key=_k(ns, "fc_known"), **BTN):
        was_known = w in known
        toggle_known(w, known)
        if not was_known and i < n - 1:  # 외웠다고 표시하면 바로 다음 카드로
            fc["i"] += 1
        st.rerun()
    if i == n - 1:
        if not fc.get("mailed"):
            fc["mailed"] = True
            store.send_cheer(f"'{fc['label']}' 카드 {n}장을 끝까지 넘겨 봤어요.")
        ui.banner("마지막 카드예요! 이어서 퀴즈로 실력을 확인해 볼까요?", "info", "cheer")
        x, y = st.columns(2)
        if x.button("↺ 처음부터 다시", key=_k(ns, "fc_again"), **BTN):
            fc["i"] = 0
            st.rerun()
        if y.button("이 세트 퀴즈 풀기", key=_k(ns, "fc_to_quiz"), type="primary", **BTN):
            ss.pop(_k(ns, "fc"), None)
            start_quiz(ns, list(order), fc["label"])
            _go(ns, "quiz")
    ui.show_lexical(e)


# ───────────────────────── 퀴즈 (영→한 / 한→영 / 철자) ─────────────────────────
def new_question(qz):
    e = qz["order"][qz["i"]]
    q = dict(e=e, wrong=[], status=None)
    if qz["kind"] != "spell":
        q["opts"] = data.make_options(e, qz["deck"])
    qz["q"] = q


def start_quiz(ns, deck, label, kind=None):
    """deck/label로 퀴즈를 시작 (틀린 단어 복습에도 써요)"""
    deck = data.dedupe(deck)
    if not deck:
        return
    qz = dict(order=ordered(ns, deck), deck=deck, i=0, label=label, kind=kind or ss.get(_k(ns, "qkind"), "en2ko"),
              res={}, done=False, celebrated=False)
    new_question(qz)
    ss[_k(ns, "qz")] = qz


def hint_text(e, kind):
    """틀렸을 때 힌트: 지문 속 예문 한 문장만 (해석 · 첫 글자 · 글자 수는 알려 주지 않는다)"""
    ex = data.examples_for(e)[:1]
    if not ex:
        return "이 단어는 예문이 없어요. 문제를 다시 살펴보세요."
    sent = ex[0]
    if kind != "en2ko":  # 정답 단어는 가린다 (countries, greeted 같은 변형도)
        sent = re.sub(data.word_pattern(e["w"]), "＿＿＿", sent, flags=re.I)
    return f"예문: *{sent}*"


def finish_question(qz, status):
    q = qz["q"]
    w = q["e"]["w"]
    q["status"] = status
    qz["res"][w] = status
    if status == "first":
        store.mark(w, "known")
        store.unmark(w, "missed")
        store.log_event(w, "first", XP["first"])
    elif status == "revealed":
        store.log_event(w, "reveal", XP["reveal"])
    else:
        store.log_event(w, "hint", XP["hint"])


def answer_question(qz, ok, choice=None):
    q = qz["q"]
    if ok:
        k = len(q["wrong"])
        finish_question(qz, "first" if k == 0 else "second" if k == 1 else "later")
    else:
        q["wrong"].append(choice)
        store.log_event(q["e"]["w"], "wrong", XP["wrong"])
        if len(q["wrong"]) == 1:
            store.mark(q["e"]["w"], "missed")


def page_quiz(ns, sources):
    qz = ss.get(_k(ns, "qz"))
    if not qz:
        return quiz_ready(ns, sources)
    run_quiz(ns)


def run_quiz(ns):
    qz = ss[_k(ns, "qz")]
    if qz["done"]:
        return quiz_summary(ns, qz)
    quiz_run(ns, qz)


def quiz_ready(ns, sources):
    render_picker(ns, sources)
    ui.sticky_radio("문제 유형", list(KIND_LABEL), _k(ns, "qkind"), horizontal=True, format_func=KIND_LABEL.get)
    deck, label = current_set(ns, sources)
    if st.button("퀴즈 시작", type="primary", disabled=not deck, key=_k(ns, "qz_start"), **BTN):
        start_quiz(ns, deck, label)
        st.rerun()


def quiz_run(ns, qz):
    n, i, q, kind = len(qz["order"]), qz["i"], qz["q"], qz["kind"]
    e = q["e"]
    w = e["w"]
    a, b = st.columns([4, 1])
    a.markdown(ui.px_bar(i / n * 100, f"STAGE {i + 1} / {n} · {qz['label']}", "var(--acc)"), unsafe_allow_html=True)
    if b.button("✕ 나가기", key=_k(ns, "qz_exit"), **BTN):
        qz["done"] = True
        st.rerun()
    answered = q["status"] is not None
    if kind == "en2ko":
        st.markdown(f"<div class='qcard'><div class='bigw'>{html.escape(w)}</div>"
                    f"<span class='tag'>{data.pos_label(e)}</span></div>", unsafe_allow_html=True)
        ui.speak_bar([("듣기", w)])
    else:
        st.markdown(f"<div class='qcard'><div class='bigk'>{html.escape(e['k'])}</div>"
                    f"<span class='tag'>{data.pos_label(e)}</span></div>", unsafe_allow_html=True)
    if kind == "spell":
        if not answered:
            with st.form(_k(ns, f"sp_{i}_{len(q['wrong'])}")):
                typed = st.text_input("영어 철자를 입력하세요", key=_k(ns, f"spin_{i}_{len(q['wrong'])}"))
                sub = st.form_submit_button("확인", type="primary", **FSB)
            if sub and typed.strip():
                guess = " ".join(typed.split())
                answer_question(qz, guess.lower() == w.lower(), guess)
                st.rerun()
    else:
        label = (lambda o: o["k"]) if kind == "en2ko" else (lambda o: o["w"])
        cols = st.columns(2)
        for j, o in enumerate(q["opts"]):
            if cols[j % 2].button(label(o), key=_k(ns, f"qo{i}_{j}"), disabled=answered or o["w"] in q["wrong"],
                                  **BTN):
                answer_question(qz, o["w"] == w, o["w"])
                st.rerun()
    nw = len(q["wrong"])
    if not answered:
        if nw >= 1:
            ui.banner("아쉬워요! 힌트를 보고 다시 도전해 보세요.", "bad", "sad")
            st.markdown(hint_text(e, kind))
        if nw >= 2 and st.button("정답 보기", key=_k(ns, f"rev{i}"), **BTN):
            finish_question(qz, "revealed")
            st.rerun()
        return
    safe = f"<b>{html.escape(w)}</b> — {html.escape(e['k'])}"
    if q["status"] == "revealed":
        ui.banner(f"정답은 {safe} ({data.pos_label(e)})", "info", "idle")
    elif q["status"] == "first":
        ui.banner(f"정답! 한 번에 맞혔어요  <b>+{XP['first']} XP</b>", "ok", "cheer")
    else:
        ui.banner(f"정답! (힌트를 보고 맞혔어요)  <b>+{XP['hint']} XP</b>", "ok", "idle")
    if kind != "en2ko":  # 영→뜻 문제는 위에 이미 '듣기'가 있어요
        ui.speak_bar([("듣기", w)])
    ui.show_examples(e)
    ui.show_lexical(e)
    last = i == n - 1
    if st.button("결과 보기 ▶" if last else "다음 ▶", key=_k(ns, f"nx{i}"), type="primary", **BTN):
        if last:
            qz["done"] = True
            first_ = sum(v == "first" for v in qz["res"].values())
            store.send_cheer(f"'{qz['label']}' 퀴즈를 끝냈어요. {n}문제 중 {first_}문제를 한 번에 맞혔어요.")
        else:
            qz["i"] += 1
            new_question(qz)
        st.rerun()


def quiz_summary(ns, qz):
    res, total = qz["res"], len(qz["order"])
    first = sum(v == "first" for v in res.values())
    hinted = sum(v in ("second", "later") for v in res.values())
    shown = sum(v == "revealed" for v in res.values())
    perfect = len(res) == total and first == total and total >= 5
    if perfect and not qz.get("celebrated"):
        qz["celebrated"] = True
        store.log_event("", "perfect", XP["perfect"])
        store.flash(f"PERFECT CLEAR!  +{XP['perfect']} XP")
        ss.balloons = True
        st.rerun()
    st.markdown(f"<div class='hero'>{ui.sprite_html('cheer' if first >= total / 2 else 'idle', 6)}<div>"
                f"<div class='hero-t pxt'>{'PERFECT!' if perfect else 'STAGE CLEAR'}</div>"
                f"<div class='hero-k'>{first} / {total}</div>"
                f"<div class='hero-p'>{html.escape(qz['label'])} · {html.escape(KIND_LABEL[qz['kind']])}</div></div></div>",
                unsafe_allow_html=True)
    c = st.columns(3)
    c[0].metric("한 번에 정답", first)
    c[1].metric("힌트 후 정답", hinted)
    c[2].metric("정답 확인", shown)
    by_w = {e["w"]: e for e in qz["deck"]}
    wrong = [by_w[w] for w, v in res.items() if v != "first" and w in by_w]
    if wrong:
        st.write("다시 볼 단어 (✕ 틀린 단어에 저장됐어요)")
        st.dataframe(pd.DataFrame([{"단어": e["w"], "품사": data.pos_label(e), "뜻": e["k"]} for e in wrong]),
                     hide_index=True, **DF)
    if wrong and st.button(f"틀린 단어 {len(wrong)}개만 다시 풀기", key=_k(ns, "qz_retry_wrong"), type="primary", **BTN):
        start_quiz(ns, wrong, "틀린 단어 복습", qz["kind"])
        st.rerun()
    x, y, z = st.columns(3)
    if x.button("↺ 같은 세트 다시", key=_k(ns, "qz_again"), **BTN):
        start_quiz(ns, qz["deck"], qz["label"], qz["kind"])
        st.rerun()
    if y.button("카드로 복습", key=_k(ns, "qz_cards"), **BTN):
        ss.pop(_k(ns, "qz"), None)
        start_cards(ns, qz["deck"], qz["label"])
        _go(ns, "cards")
    if z.button("세트 다시 고르기", key=_k(ns, "qz_reset"), **BTN):
        ss.pop(_k(ns, "qz"), None)
        st.rerun()


# ───────────────────────── 단어장 (필터 · 검색 · 행 선택 → 상세) ─────────────────────────
def status_icons(w, star, known, miss):
    return ("★" if w in star else "") + ("■" if w in known else "") + ("✕" if w in miss else "")


def word_table(ents, key, height=320, extra=None):
    """표에서 행을 누르면 그 단어 항목을 돌려줌 (Streamlit 1.35+). 구버전이면 선택 상자로 대체"""
    star, known, miss = store.marks("star"), store.marks("known"), store.marks("missed")
    rows = []
    for e in ents:
        row = {"단어": e["w"], "수준": e["level"], "품사": data.POS_NAMES[e["pos"]], "뜻": e["k"],
               "표시": status_icons(e["w"], star, known, miss)}
        if extra:
            row.update(extra.get(e["w"], {}))
        rows.append(row)
    df = pd.DataFrame(rows)
    try:
        ev = st.dataframe(df, hide_index=True, height=height, on_select="rerun", selection_mode="single-row",
                          key=key, **DF)
        picked = ev.selection.rows
        return ents[picked[0]] if picked and 0 <= picked[0] < len(ents) else None
    except TypeError:
        st.dataframe(df, hide_index=True, height=height, **DF)
        by_w = {e["w"]: e for e in ents}
        return by_w.get(st.selectbox("자세히 볼 단어", list(by_w), key=key + "_sb"))


def show_word_detail(e, pfx):
    w = e["w"]
    star, known = store.marks("star"), store.marks("known")
    var = f"<div class='wd-v'>변형 · {html.escape(e['var'])}</div>" if e.get("var") else ""
    st.markdown(
        f"<div class='wd'><div class='wd-h'><span class='wd-w'>{html.escape(w)}</span>"
        f"<span class='tag'>{data.pos_label(e)}</span><span class='tag lv'>{html.escape(e['level'])}</span></div>"
        f"<div class='wd-k'>{html.escape(e['k'])}</div>{var}</div>", unsafe_allow_html=True)
    ui.speak_bar([("듣기", w)])
    ui.show_examples(e)
    b1, b2 = st.columns(2)
    if b1.button("★ 저장됨" if w in star else "☆ 저장", key=f"{pfx}_star", **BTN):
        (store.unmark if w in star else store.mark)(w, "star")
        st.rerun()
    if b2.button("■ 외웠어요" if w in known else "□ 외웠어요", key=f"{pfx}_known", **BTN):
        toggle_known(w, known)
        st.rerun()
    ui.show_lexical(e, expanded=True)


def filter_words(ents, q, pos, letter, state, sort):
    if pos != "전체":
        code = data.POS_BY_NAME[pos]
        ents = [e for e in ents if e["pos"] == code]
    if letter != "전체":
        ents = [e for e in ents if e["w"][:1].upper() == letter]
    if state != "전체":
        star, known, miss = store.marks("star"), store.marks("known"), store.marks("missed")
        if state == "★ 저장":
            ents = [e for e in ents if e["w"] in star]
        elif state == "✕ 틀린 단어":
            ents = [e for e in ents if e["w"] in miss]
        elif state == "■ 외운 단어":
            ents = [e for e in ents if e["w"] in known]
        else:
            ents = [e for e in ents if e["w"] not in known]
    if q:
        ql, scored = q.lower(), []
        for e in ents:
            lw = e["w"].lower()
            if lw == ql:
                s = 0
            elif lw.startswith(ql):
                s = 1
            elif ql in lw:
                s = 2
            elif ql in (e.get("var") or "").lower() or ql in e["k"]:
                s = 3
            else:
                continue
            scored.append((s, lw, e))
        return [e for _, _, e in sorted(scored, key=lambda x: (x[0], x[1]))]
    if sort == "글자 수 짧은 순":
        return sorted(ents, key=lambda e: (len(e["w"]), e["w"].lower()))
    if sort == "글자 수 긴 순":
        return sorted(ents, key=lambda e: (-len(e["w"]), e["w"].lower()))
    return sorted(ents, key=lambda e: e["w"].lower())


def page_list(ns, sources):
    ents = next(iter(sources.values()))
    c1, c2 = st.columns([3, 2])
    q = c1.text_input("검색", key=_k(ns, "w_f_q"), placeholder="영어·한국어·변형 (예: greet, 인사)").strip()
    sort = c2.selectbox("정렬", ["알파벳순", "글자 수 짧은 순", "글자 수 긴 순"], key=_k(ns, "w_f_sort"))
    c3, c4, c5 = st.columns(3)
    used = {e["pos"] for e in ents}
    pos = c3.selectbox("품사", ["전체", *[data.POS_NAMES[p] for p in data.POS_NAMES if p in used]], key=_k(ns, "w_f_pos"))
    letter = c4.selectbox("시작 글자", ["전체", *string.ascii_uppercase], key=_k(ns, "w_f_letter"))
    state = c5.selectbox("상태", ["전체", "★ 저장", "✕ 틀린 단어", "■ 외운 단어", "아직 안 외움"], key=_k(ns, "w_f_state"))
    found = filter_words(ents, q, pos, letter, state, sort)
    st.caption(f"검색 결과 {len(found):,}개 · 표에서 단어를 누르면 아래에 상세 정보가 나타나요.")
    if not found:
        if q:
            near = difflib.get_close_matches(q.lower(), [e["w"].lower() for e in ents], n=5, cutoff=0.6)
            st.info("결과가 없어요." + (f" 혹시 이 단어? {' · '.join(near)}" if near else " 필터를 줄여 보세요."))
        else:
            st.info("조건에 맞는 단어가 없어요. 필터를 바꿔 보세요.")
        return
    picked = word_table(found, _k(ns, "lst_" + str(abs(hash((q, pos, letter, state, sort))))))
    show_word_detail(picked or found[0], _k(ns, "ls"))
