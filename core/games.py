"""🎮 게임 — 가입한 플레이어끼리 겨루는 랭킹전 (게임 화면은 components/hw_game/index.html)

  · quick  ⏱️ 10초 단어 고르기: 맞힌 개수가 많을수록 위, 같으면 걸린 시간이 짧을수록 위 (수준별 랭킹)
  · match  🔗 단어 짝 맞추기: 3분 동안 얻은 점수 (수준별 랭킹)
  · crash  ☄️ 단어 크래시: 점수 (Lv.1 초등 → Lv.2 중학교 → Lv.3 고등학교 → Lv.4·5 전체, 하나의 랭킹)

게임은 HTML(JS)로 iframe 안에서 돌아가고, 끝나면 결과를 Python으로 보내요(Streamlit 컴포넌트).
Python은 결과를 Supabase game_scores 표에 저장하고, 새 랭킹을 다시 게임 화면에 보내 줘요.
게스트는 연습만 할 수 있고 랭킹에는 오르지 않아요.
"""
import html
import re
from pathlib import Path

import streamlit as st

from core import auth, classroom, data, db, store, ui
from core.config import XP

ss = st.session_state
COMP_DIR = Path(__file__).resolve().parent.parent / "components" / "hw_game"
GAMES = {
    "quick": dict(name="10초 단어 고르기", icon="⏱️", file="quick_10s.py", height=560, levels=True,
                  tag="QUICK PICK", sub="뜻과 예문을 보고 10초 안에 알맞은 단어를 골라요."),
    "match": dict(name="단어 짝 맞추기", icon="🔗", file="match_words.py", height=600, levels=True,
                  tag="MATCHING", sub="영어 단어와 뜻을 짝지어요. 맞힌 자리에는 새 카드가 생겨요. 제한 시간 3분!"),
    "crash": dict(name="단어 크래시", icon="☄️", file="word_crash.py", height=620, levels=False,
                  tag="WORD CRASH", sub="지구로 떨어지는 단어 운석을 입력해서 막아요. 목숨은 3개!"),
}
LEVELS = {"elementary": "초등", "middle": "중학교", "high": "고등학교", "all": "전체"}
MEDAL = {1: "🥇", 2: "🥈", 3: "🥉"}

_component = None


def component():
    global _component
    if _component is None:
        import streamlit.components.v1 as components
        _component = components.declare_component("hw_game", path=str(COMP_DIR))
    return _component


# ───────────────────────── 단어 묶음 (게임에 보내는 데이터) ─────────────────────────
def words_payload():
    out = []
    for stg, ents in data.STAGE_ENTRIES.items():
        for e in ents:
            ex = (data.examples_for(e) or [""])[0]
            if ex:
                ex = re.sub(data.word_pattern(e["w"]), "_____", ex, flags=re.I)
            out.append(dict(w=e["w"], k=e["k"], s=stg, ex=ex))
    return out


# ───────────────────────── 랭킹 계산 ─────────────────────────
def sort_key(game, r):
    if game == "quick":
        return (-r["score"], r["ms"])
    if game == "crash":
        return (-r["score"], -r["reach"], r["ms"])
    return (-r["score"], -(r["correct"] / r["total"] if r["total"] else 0))


def score_text(game, r):
    if game == "quick":
        return f"{r['correct']}/{r['total']} 정답 · {r['ms'] / 1000:.1f}초"
    if game == "crash":
        return f"{r['score']}점 · Lv.{r['reach']}"
    return f"{r['score']}점 · {r['correct']}쌍"


@st.cache_data(ttl=30, show_spinner=False)
def _rows(game):
    rows = db.game_scores(game)
    names = {u["id"]: u for u in db.get_users({r["user_id"] for r in rows})} if rows else {}
    for r in rows:
        u = names.get(r["user_id"], {})
        r["name"] = u.get("display_name") or u.get("username") or "?"
        r["teacher"] = u.get("role") == "teacher"
    return rows


def all_rows(game):
    if not db.configured():
        return []
    try:
        return _rows(game)
    except Exception:
        return []


def board(game, level, rows=None, only=None):
    """사람마다 최고 기록 1개 → 순위표 [dict(rank, user_id, name, text, …)]"""
    rows = all_rows(game) if rows is None else rows
    best = {}
    for r in rows:
        if r["level"] != level or (only is not None and r["user_id"] not in only):
            continue
        cur = best.get(r["user_id"])
        if cur is None or sort_key(game, r) < sort_key(game, cur):
            best[r["user_id"]] = r
    out = sorted(best.values(), key=lambda r: sort_key(game, r))
    rank, prev = 0, None
    for i, r in enumerate(out, 1):
        k = sort_key(game, r)
        if k != prev:
            rank, prev = i, k
        out[i - 1] = dict(r, rank=rank, text=score_text(game, r))
    return out


def classmates():
    """우리 학급 사람들의 id (학생: 참여한 학급, 선생님: 만든 학급) — 없으면 None"""
    u = auth.current_user()
    if not u or u.get("guest"):
        return None
    if "_mates" not in ss:
        ids = {u["id"]}
        try:
            for c in classroom.my_classes():
                ids |= {s["id"] for s in db.roster(c["id"])}
                if c.get("teacher_id"):
                    ids.add(c["teacher_id"])
        except Exception:
            pass
        ss._mates = ids if len(ids) > 1 else None
    return ss._mates


# ───────────────────────── 화면 ─────────────────────────
def board_html(rows, me=None, limit=10):
    if not rows:
        return "<div class='lb'><div class='r'><span class='no'>·</span><span class='nm'>아직 기록이 없어요. 첫 주인공이 되어 보세요!</span></div></div>"
    shown = rows[:limit]
    mine = next((r for r in rows if r["user_id"] == me), None)
    if mine and mine not in shown:
        shown = shown + [None, mine]
    cells = []
    for r in shown:
        if r is None:
            cells.append("<div class='r'><span class='no'>⋮</span><span></span><span></span><span></span></div>")
            continue
        cls = "r" + (f" top{r['rank']}" if r["rank"] <= 3 else "") + (" me" if r["user_id"] == me else "")
        who = html.escape(r["name"]) + (" <small>· 선생님</small>" if r.get("teacher") else "") + \
            (" <small>· 나</small>" if r["user_id"] == me else "")
        sc, tm = r["text"].split(" · ", 1) if " · " in r["text"] else (r["text"], "")
        cells.append(f"<div class='{cls}'><span class='no'>{MEDAL.get(r['rank'], r['rank'])}</span>"
                     f"<span class='nm'>{who}</span><span class='sc'>{html.escape(sc)}</span>"
                     f"<span class='tm'>{html.escape(tm)}</span></div>")
    return "<div class='lb'>" + "".join(cells) + "</div>"


def show_board(game, level, key, me=None, limit=10):
    mates = classmates()
    scope = "전체 플레이어"
    if mates:
        scope = st.radio("범위", ["전체 플레이어", "우리 학급"], horizontal=True, key=f"{key}:scope",
                         label_visibility="collapsed")
    rows = board(game, level, only=mates if scope == "우리 학급" else None)
    st.markdown(board_html(rows, me, limit), unsafe_allow_html=True)
    st.caption(f"참가 {len(rows)}명 · 사람마다 최고 기록 1개로 순위를 매겨요.")


def save_result(game, res):
    """게임 결과 저장 (같은 판은 한 번만). 새 기록이면 랭킹 정보를 돌려줘요."""
    seen = ss.setdefault("_game_seen", set())
    if not isinstance(res, dict) or not res.get("nonce") or res["nonce"] in seen or res.get("game") != game:
        return
    seen.add(res["nonce"])
    level = res.get("level") if res.get("level") in LEVELS else "all"
    if not GAMES[game]["levels"]:
        level = "all"
    vals = {k: max(0, int(res.get(k) or 0)) for k in ("score", "correct", "total", "ms", "reach")}
    store.log_event(f"GAME:{game}:{level}", "game", XP["game"])
    ss[f"_game_last_level:{game}"] = level
    uid = store.uid()
    last = dict(nonce=res["nonce"], level=level, rank=None, players=0, best="", new_best=False)
    if uid:
        before = next((r for r in board(game, level) if r["user_id"] == uid), None)
        try:
            db.add_game_score(uid, game, level, **vals)
        except Exception as e:
            st.toast(f"랭킹에 저장하지 못했어요 ({type(e).__name__}). 관리자에게 supabase_schema.sql을 다시 실행해 달라고 해 주세요.")
        _rows.clear()
        rows = board(game, level)
        mine = next((r for r in rows if r["user_id"] == uid), None)
        if mine:
            last.update(rank=mine["rank"], players=len(rows), best=mine["text"],
                        new_best=before is None or sort_key(game, dict(vals, level=level)) < sort_key(game, before))
            if last["new_best"]:
                store.flash(f"🏆 {GAMES[game]['name']} 새 최고 기록! {LEVELS[level]} {mine['rank']}위")
    ss[f"_game_last:{game}"] = last
    ui.set_sticky(f"gm:{game}:lv", level)
    store.flash(f"🎮 게임 한 판 완료!  +{XP['game']} XP")
    st.rerun()


def page(game):
    u = ui.guard()
    g = GAMES[game]
    ui.hero(g["tag"], f"{g['icon']} {g['name']}", html.escape(g["sub"]), "cheer")
    ranked = not u.get("guest")
    uid = store.uid()
    levels = list(LEVELS) if g["levels"] else ["all"]
    rows = all_rows(game) if ranked else []
    boards, mine = {}, {}
    for lv in levels:
        b = board(game, lv, rows)
        boards[lv] = [dict(name=r["name"], text=r["text"], me=r["user_id"] == uid) for r in b[:3]]
        m = next((r for r in b if r["user_id"] == uid), None)
        if m:
            mine[lv] = dict(text=m["text"], rank=m["rank"])
    try:
        res = component()(game=game, words=words_payload(), mascot=ui.MASCOT_URI, ranked=ranked, boards=boards,
                          mine=mine, last=ss.get(f"_game_last:{game}"), level=ss.get(f"_game_last_level:{game}"),
                          height=g["height"], file=g["file"], key=f"hw_game_{game}", default=None)
    except Exception as e:
        st.error(f"게임 화면을 불러오지 못했어요 ({type(e).__name__}). components 폴더가 GitHub에 함께 올라갔는지 확인해 주세요.")
        res = None
    if res:
        save_result(game, res)
    if not ranked:
        st.info("게스트는 연습만 할 수 있어요. 가입하고 로그인하면 랭킹전에 참가해요.")
    st.markdown("#### 🏆 랭킹")
    if not db.configured():
        st.caption("Supabase가 연결되면 랭킹이 보여요.")
        return
    lv = "all"
    if g["levels"]:
        if f"gm:{game}:lv" not in ss:
            ss[f"gm:{game}:lv"] = ss.get(f"_game_last_level:{game}") or "elementary"
        lv = ui.sticky_radio("수준", levels, f"gm:{game}:lv", horizontal=True, label_visibility="collapsed",
                             format_func=lambda k: LEVELS[k])
    show_board(game, lv, f"gm:{game}", uid)


def rank_page():
    """🏆 게임 랭킹: 세 게임의 상위 5명씩 한눈에"""
    ui.guard()
    uid = store.uid()
    ui.hero("HALL OF FAME", "🏆 게임 랭킹", "가입한 플레이어끼리 겨루는 랭킹전이에요. 게임마다 사람별 최고 기록으로 순위를 매겨요.",
            "cheer")
    if not db.configured():
        st.caption("Supabase가 연결되면 랭킹이 보여요.")
        return
    mates = classmates()
    scope = "전체 플레이어"
    if mates:
        scope = st.radio("범위", ["전체 플레이어", "우리 학급"], horizontal=True, key="hof:scope",
                         label_visibility="collapsed")
    only = mates if scope == "우리 학급" else None
    lv = ui.sticky_radio("수준", list(LEVELS), "hof:lv", horizontal=True, format_func=lambda k: LEVELS[k],
                         help="10초 단어 고르기와 단어 짝 맞추기는 수준마다 랭킹이 따로 있어요.")
    for game, g in GAMES.items():
        level = lv if g["levels"] else "all"
        st.markdown(f"#### {g['icon']} {g['name']}" + ("" if g["levels"] else " <small>(모든 레벨 통합)</small>"),
                    unsafe_allow_html=True)
        st.markdown(board_html(board(game, level, only=only), uid, limit=5), unsafe_allow_html=True)
        st.page_link(f"app_pages/game_{game}.py", label=f"{g['name']} 하러 가기", icon=g["icon"])
