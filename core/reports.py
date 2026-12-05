"""학습 리포트 — 학생 '리포트' 화면과 선생님의 '개인 리포트'가 같은 화면을 함께 써요."""
import html
from datetime import timedelta

import pandas as pd
import streamlit as st

from core import data, lesson, store, ui
from core.config import APP_NAME, STAGES
from core.data import STAGE_ENTRIES
from core.ui import DF, DLB

ss = st.session_state


def daily_frame(df, days=14):
    labels = [(store.today() - timedelta(days=i)) for i in range(days - 1, -1, -1)]
    idx = [d.isoformat() for d in labels]
    cnt = df.groupby(["day", "kind"]).size().unstack(fill_value=0) if len(df) else pd.DataFrame()
    xp = df.groupby("day")["xp"].sum() if len(df) else pd.Series(dtype=float)
    out = pd.DataFrame(index=[d.strftime("%m-%d") for d in labels])
    for col, name in (("first", "한 번에 맞힘"), ("hint", "힌트 후 맞힘"), ("wrong", "틀린 시도")):
        out[name] = [int(cnt[col].get(i, 0)) if col in cnt else 0 for i in idx]
    out["지문·문법 정답"] = [sum(int(cnt[c].get(i, 0)) for c in ("r_ok", "g_ok") if c in cnt) for i in idx]
    out["XP"] = [int(xp.get(i, 0)) for i in idx]
    return out


def coach_text(s):
    if s["questions"] == 0 and not s["r_done"] and not s["g_done"]:
        return "아직 학습 기록이 없어요. 단어 · 지문 · 문법 중 끌리는 것부터 골라 시작해 보세요. 첫걸음이 가장 어려워요!"
    if s["questions"] == 0:
        return (f"지문 {s['r_done']}문제, 문법 {s['g_done']}문제를 해결했어요. 단어 퀴즈도 풀어 보면 지문이 더 쉬워져요.")
    msg = [f"지금까지 {s['questions']}문제를 풀었고 첫 시도 정답률은 {s['acc'] * 100:.0f}%예요."]
    if s["acc"] >= 0.8:
        msg.append("아주 좋아요! '철자 쓰기'나 다른 수준에도 도전해 보세요.")
    elif s["acc"] >= 0.5:
        msg.append("꾸준히 늘고 있어요. 틀린 단어는 카드로 한 번 더 보고 '틀린 단어' 퀴즈로 복습해 보세요.")
    else:
        msg.append("어려워도 괜찮아요. 단어 학습 카드로 세트를 훑어보면 정답률이 훨씬 올라가요.")
    if s["g_acc"] is not None and s["g_acc"] < 0.6:
        msg.append("문법은 '지문에서 찾아보기'의 예문을 소리 내어 읽은 뒤 '못 맞힌 문제만 보기'로 다시 풀어 보세요.")
    elif s["r_acc"] is not None and s["r_acc"] < 0.6:
        msg.append("지문 문제는 근거 문장을 찾아 표시해 보세요. 해석은 스스로 읽어 본 뒤에 확인해요.")
    if s["streak"] >= 3:
        msg.append(f"{s['streak']}일 연속 출석 중! 이 흐름을 이어가세요. ")
    elif s["att"] > 0:
        msg.append("매일 10분씩만 해도 효과가 커요. 오늘 한 세트만 해 볼까요?")
    return " ".join(msg)


ITEMS = lesson.item_index()


def stage_progress(df, mk):
    """단계별 진행: {stage: (외운 단어, 전체 단어, 지문 맞힘, 지문 전체, 문법 맞힘, 문법 전체)}"""
    known = mk.get("known", {})
    ok = set(df.loc[df["kind"].isin(["r_ok", "g_ok"]), "word"]) if len(df) else set()
    out = {}
    for k in STAGES:
        r_all = [i for i, v in ITEMS.items() if v[0] == k and i.startswith("R:")]
        g_all = [i for i, v in ITEMS.items() if v[0] == k and i.startswith("G:")]
        ents = STAGE_ENTRIES[k]
        out[k] = (sum(e["w"] in known for e in ents), len(ents), sum(i in ok for i in r_all), len(r_all),
                  sum(i in ok for i in g_all), len(g_all))
    return out


def review_items(s):
    """첫 시도에 틀린 지문·문법 문항 (지금 맞혔는지 함께)"""
    ok = set(s["df"].loc[s["df"]["kind"].isin(["r_ok", "g_ok"]), "word"]) if len(s["df"]) else set()
    rows = []
    for iid in s["r_wrong"] + s["g_wrong"]:
        if iid in ITEMS:
            stg, kind, label = ITEMS[iid]
            rows.append({"단계": STAGES[stg]["name"], "영역": kind, "문항": label, "지금": "✓ 다시 풀어 맞힘" if iid in ok else "✕ 아직"})
    return rows


def pct(x):
    return "—" if x is None else f"{x * 100:.0f}%"


def weak_words(df, top=10):
    if not len(df):
        return pd.Series(dtype=int)
    bad = df[df["kind"].isin(["wrong", "reveal"]) & (df["word"] != "")]
    return bad.groupby("word").size().sort_values(ascending=False).head(top)


def report_md(s, weak, name, mk, registry=None):
    lines = [f"# {APP_NAME} 학습 리포트", "", f"- 학습자: {name}", f"- 작성일: {store.today().isoformat()} (KST)", "",
             "## 요약", f"- 레벨 LV {s['level']} · 누적 XP {s['xp']}",
             f"- 출석 {s['att']}일 (현재 연속 {s['streak']}일 · 최장 {s['best']}일)",
             f"- 푼 문제 {s['questions']}개 · 첫 시도 정답률 {s['acc'] * 100:.0f}%",
             f"- 한 번에 맞힘 {s['first']} · 힌트 후 맞힘 {s['hint']} · 정답 확인 {s['reveal']} · 틀린 시도 {s['wrong']}",
             f"- 외운 단어 {s['known']}개 · 저장 {s['star']}개 · 틀린 단어 {s['missed']}개",
             f"- 지문 이해 확인 {s['r_done']}문제 (첫 시도 정답률 {pct(s['r_acc'])}) · "
             f"문법 연습 {s['g_done']}문제 (첫 시도 정답률 {pct(s['g_acc'])})", "", "## 단계별 진행 (단어 · 지문 · 문법)"]
    for k, (w, wn, r, rn, g, gn) in stage_progress(s["df"], mk).items():
        lines.append(f"- {STAGES[k]['name']}: 단어 {w}/{wn} · 지문 {r}/{rn} · 문법 {g}/{gn}")
    rv = review_items(s)
    if rv:
        lines += ["", "## 다시 볼 지문·문법 문항"] + [f"- [{r['단계']} {r['영역']}] {r['문항']} ({r['지금']})" for r in rv]
    if len(weak):
        lines += ["", "## 자주 틀린 단어"] + [f"- {w} ({data.resolve(w, registry)['k']}) · {n}회" for w, n in weak.items()]
    lines += ["", "## 코멘트", coach_text(s), ""]
    return "\n".join(lines)


def render_report(s, mk, name, key="me", registry=None):
    """리포트 화면 본문"""
    df = s["df"]
    st.markdown(f"<div class='hero'>{ui.sprite_html('cheer', 6)}<div><div class='hero-t pxt'>REPORT</div>"
                f"<div class='hero-k'>LV {s['level']}</div>"
                f"<div class='hero-p'>{html.escape(name)} · 누적 {s['xp']:,} XP · 출석 {s['att']}일 · "
                f"외운 단어 {s['known']}개</div></div></div>", unsafe_allow_html=True)
    m = st.columns(4)
    m[0].metric("푼 문제", s["questions"])
    m[1].metric("첫 시도 정답률", f"{s['acc'] * 100:.0f}%")
    m[2].metric("틀린 시도", s["wrong"])
    m[3].metric("퍼펙트", s["perfect"])
    if len(df) == 0 or s["questions"] + s["known"] == 0:
        st.info("아직 학습 기록이 없어요. 카드나 퀴즈를 시작하면 여기에 리포트가 쌓여요.")
    st.markdown("#### 최근 14일")
    frame = daily_frame(df)
    t1, t2 = st.tabs(["학습량", "획득 XP"])
    with t1:
        try:
            st.bar_chart(frame[["한 번에 맞힘", "힌트 후 맞힘", "틀린 시도", "지문·문법 정답"]],
                         color=["#c62828", "#b5b5b5", "#555555", "#e0a800"])
        except TypeError:
            st.bar_chart(frame[["한 번에 맞힘", "힌트 후 맞힘", "틀린 시도", "지문·문법 정답"]])
    with t2:
        st.bar_chart(frame[["XP"]])
    m2 = st.columns(4)
    m2[0].metric("지문 이해 확인", f"{s['r_done']}문제")
    m2[1].metric("지문 첫 시도 정답률", pct(s["r_acc"]))
    m2[2].metric("문법 연습", f"{s['g_done']}문제")
    m2[3].metric("문법 첫 시도 정답률", pct(s["g_acc"]))
    st.markdown("#### 단계별 진행도 (단어 · 지문 · 문법)")
    for k, (w, wn, r, rn, g, gn) in stage_progress(df, mk).items():
        st.markdown(f"**{STAGES[k]['name']}**")
        c = st.columns(3)
        c[0].markdown(ui.px_bar(w / wn * 100, f"단어 {w}/{wn}"), unsafe_allow_html=True)
        c[1].markdown(ui.px_bar(r / rn * 100, f"지문 {r}/{rn}"), unsafe_allow_html=True)
        c[2].markdown(ui.px_bar(g / gn * 100, f"문법 {g}/{gn}"), unsafe_allow_html=True)
    rv = review_items(s)
    if rv:
        st.markdown("#### 처음에 틀렸던 지문·문법 문항")
        st.dataframe(pd.DataFrame(rv), hide_index=True, **DF)
    weak = weak_words(df)
    if len(weak):
        st.markdown("#### 자주 틀리는 단어 TOP 10")
        st.dataframe(pd.DataFrame([{"단어": w, "뜻": data.resolve(w, registry)["k"], "틀린 횟수": int(n)}
                                   for w, n in weak.items()]), hide_index=True, **DF)
    st.markdown("#### 코치 한마디")
    st.info(coach_text(s))
    st.download_button("리포트 내려받기 (.md)", report_md(s, weak, name, mk, registry).encode("utf-8"),
                       f"hello-world-report-{name}-{store.today().isoformat()}.md", "text/markdown",
                       key=f"{key}_md", **DLB)
    if len(df):
        out = df.copy()
        out["time"] = (pd.to_datetime(out["ts"], unit="s", utc=True).dt.tz_convert("Asia/Seoul")
                       .dt.strftime("%Y-%m-%d %H:%M:%S"))
        st.download_button("학습 기록 내려받기 (.csv)",
                           out[["time", "word", "kind", "xp"]].to_csv(index=False).encode("utf-8-sig"),
                           f"hello-world-log-{name}-{store.today().isoformat()}.csv", "text/csv",
                           key=f"{key}_csv", **DLB)
