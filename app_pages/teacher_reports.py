"""선생님 · 학급 리포트 — 학급 전체 현황 · 많이 틀린 단어 · 학생 개인 리포트"""
import html

import pandas as pd
import streamlit as st

from core import badges, classroom, data, db, lesson, reports, store, ui
from core.config import STAGES
from core.store import EV_COLS
from core.ui import BTN, DF, DLB

ss = st.session_state
u = ui.guard(role="teacher")
st.subheader("학급 리포트")
cls = classroom.pick_teacher_class("tr_class")
cid = cls["id"]


@st.cache_data(ttl=60, show_spinner="학급 기록을 불러오는 중…")
def load(cid):
    roster = db.roster(cid)
    ids = [s["id"] for s in roster]
    evs = db.events_for_users(ids) if ids else []
    by = {i: [] for i in ids}
    for e in evs:
        by.setdefault(e["user_id"], []).append(tuple(e[c] for c in EV_COLS))
    return roster, by, (db.marks_for_users(ids) if ids else {}), (db.attendance_for_users(ids) if ids else {})


if st.button("새로고침", key="tr_refresh", **BTN):
    load.clear()
    st.rerun()
roster, ev_by, marks_by, att_by = load(cid)
if not roster:
    st.info("아직 학생이 없어요. '학생 관리'에서 학생을 등록해 주세요.")
    st.stop()
reg = {e["w"]: e for l in classroom.my_lists() if l["class_id"] == cid for e in classroom.list_entries(l)}


def stats(sid):
    df = pd.DataFrame(ev_by.get(sid, []), columns=EV_COLS)
    return store.stats_from(df, att_by.get(sid, set()), marks_by.get(sid, {}))


def status(s):
    if not len(s["df"]):
        return "○ 시작 전"
    last = max(s["df"]["day"])
    if (store.today() - pd.Timestamp(last).date()).days >= 7:
        return "△ 7일 넘게 쉬는 중"
    if (s["questions"] >= 10 and s["acc"] < 0.6) or (s["r_n"] >= 4 and s["r_acc"] < 0.5) \
            or (s["g_n"] >= 6 and s["g_acc"] < 0.5):
        return "✕ 도움 필요"
    return "● 잘하고 있어요"


view = ui.sticky_radio("보기", ["class", "student"], "tr_view", horizontal=True, label_visibility="collapsed",
                       format_func={"class": "학급 전체", "student": "개인 리포트"}.get)
all_stats = {s["id"]: stats(s["id"]) for s in roster}

if view == "class":
    rows = []
    for s in roster:
        x = all_stats[s["id"]]
        rows.append({"번호": s["serial_no"], "이름": s["display_name"], "ID": s["username"], "상태": status(x),
                     "레벨": x["level"], "XP": x["xp"], "출석": x["att"], "연속": x["streak"],
                     "외운 단어": x["known"], "틀린 단어": x["missed"],
                     "단어 퀴즈 정답률": round(x["acc"] * 100) if x["questions"] else None,
                     "지문 해결": x["r_done"], "지문 정답률": round(x["r_acc"] * 100) if x["r_acc"] is not None else None,
                     "문법 해결": x["g_done"], "문법 정답률": round(x["g_acc"] * 100) if x["g_acc"] is not None else None,
                     "마지막 학습": max(x["df"]["day"]) if len(x["df"]) else "—"})
    df = pd.DataFrame(rows)
    today = store.today().isoformat()
    qs = sum(x["questions"] for x in all_stats.values())
    acc = sum(x["first"] for x in all_stats.values()) / qs if qs else None
    m = st.columns(4)
    m[0].metric("학생", len(roster))
    m[1].metric("오늘 출석", sum(today in x["days"] for x in all_stats.values()))
    m[2].metric("단어 퀴즈 정답률", f"{acc * 100:.0f}%" if acc is not None else "—")
    m[3].metric("학급 XP 합계", f"{sum(x['xp'] for x in all_stats.values()):,}")
    st.caption(" · ".join(f"{k} {v}명" for k, v in df["상태"].value_counts().items()))
    c1, c2 = st.columns([3, 2])
    q = c1.text_input("검색 (번호 · 이름 · ID)", key="tr_q").strip().lower()
    fil = c2.multiselect("상태만 보기", sorted(df["상태"].unique()), key="tr_fil")
    view_df = df
    if q:
        view_df = view_df[view_df["번호"].astype(str).eq(q) | view_df["이름"].str.lower().str.contains(q, regex=False)
                          | view_df["ID"].str.lower().str.contains(q, regex=False)]
    if fil:
        view_df = view_df[view_df["상태"].isin(fil)]
    pc = {c: st.column_config.ProgressColumn(c, format="%d%%", min_value=0, max_value=100)
          for c in ("단어 퀴즈 정답률", "지문 정답률", "문법 정답률")}
    st.dataframe(view_df, hide_index=True, column_config=pc, **DF)
    st.caption("정답률은 모두 첫 시도 기준 · 지문 해결/문법 해결 = 맞힌 문항 수 · "
               "✕ 도움 필요 = 단어 퀴즈 10문제 이상에서 60% 미만, 또는 지문 4문항·문법 6문항 이상 풀고 첫 시도 정답률 50% 미만")
    st.download_button("학급 리포트 내려받기 (.csv)", df.to_csv(index=False).encode("utf-8-sig"),
                       f"학급리포트_{cls['name']}_{today}.csv", "text/csv", **DLB)

    st.markdown("#### 우리 반이 처음에 많이 틀린 지문·문법 문항")
    items = lesson.item_index()
    cnt_i = {}
    for x in all_stats.values():
        for iid in x["r_wrong"] + x["g_wrong"]:
            cnt_i[iid] = cnt_i.get(iid, 0) + 1
    top_i = sorted(cnt_i, key=lambda i: -cnt_i[i])[:10]
    if not top_i:
        st.caption("아직 지문·문법 기록이 없어요.")
    else:
        st.dataframe(pd.DataFrame([{"단계": STAGES[items[i][0]]["name"], "영역": items[i][1], "문항": items[i][2],
                                    "처음에 틀린 학생 수": cnt_i[i]} for i in top_i if i in items]), hide_index=True, **DF)
        st.caption("수업 시간에 이 문항들을 함께 다시 보면 좋아요.")

    st.markdown("#### 우리 반이 많이 틀린 단어")
    cnt, times = {}, {}
    for mk in marks_by.values():
        for w, n in (mk.get("missed") or {}).items():
            cnt[w] = cnt.get(w, 0) + 1
            times[w] = times.get(w, 0) + n
    hard = sorted(cnt, key=lambda w: (-cnt[w], -times[w], w))[:15]
    if not hard:
        st.caption("아직 틀린 단어가 없어요.")
    else:
        st.dataframe(pd.DataFrame([{"단어": w, "뜻": data.resolve(w, reg)["k"], "틀린 학생 수": cnt[w], "틀린 횟수": times[w]}
                                   for w in hard]), hide_index=True, **DF)
        st.caption("학생이 그 단어를 퀴즈에서 한 번에 맞히면 목록에서 빠져요.")
        if st.button("이 단어들로 복습 단어장 만들기", key="tr_review", **BTN):
            title = f"복습 단어 · {store.today():%m/%d}"
            db.create_list(cid, title, [{"w": w, "k": data.resolve(w, reg)["k"], "ex": ""} for w in hard])
            classroom.refresh()
            ui.banner(f"'{html.escape(title)}' 단어장을 만들었어요. 학생은 '학급 단어장'에서 볼 수 있어요.", "ok", "cheer")
else:
    q = st.text_input("학생 찾기 (번호 · 이름 · ID)", key="tr_sq").strip().lower()
    pool = [s for s in roster if not q or (q.isdigit() and s["serial_no"] == int(q))
            or q in s["display_name"].lower() or q in s["username"].lower()]
    if not pool:
        st.warning("검색 결과가 없어요.")
        st.stop()
    by_id = {s["id"]: s for s in pool}
    sid = ui.sticky_select("학생", list(by_id), "tr_student",
                           format_func=lambda i: f"{by_id[i]['serial_no']}번 {by_id[i]['display_name']} ({by_id[i]['username']})")
    s = by_id[sid]
    x = all_stats[sid]
    st.caption(f"{cls['name']} · {s['serial_no']}번 · ID {s['username']} · {status(x)}")
    reports.render_report(x, marks_by.get(sid, {}), f"{s['serial_no']}번 {s['display_name']}", f"t_{sid}", reg)
    with st.expander("업적 배지 · 틀린 단어 목록"):
        got, total, gold = badges.summary(x)
        st.caption(f"배지 {got} / {total}개 · 골드 {gold}개")
        badges.render(x, compact=True)
        miss = (marks_by.get(sid, {}).get("missed") or {})
        if miss:
            st.dataframe(pd.DataFrame([{"단어": w, "뜻": data.resolve(w, reg)["k"], "틀린 횟수": n}
                                       for w, n in sorted(miss.items(), key=lambda kv: -kv[1])]), hide_index=True, **DF)
        else:
            st.caption("지금 틀린 단어 목록은 비어 있어요.")
