"""업적 배지 — 등급(브론즈 · 실버 · 골드)이 있는 메달 배지와 특별 배지.

stats_from()이 만든 통계(s)만으로 계산해요. 그래서 학생 본인 화면과 선생님 리포트에서 똑같이 써요.
새 배지를 얻으면 app.py가 check_new()로 알림을 띄워요.
"""
import html
from datetime import date, datetime

import streamlit as st

from core import data
from core.config import KST

ss = st.session_state
TIERS = [("bronze", "브론즈", "I"), ("silver", "실버", "II"), ("gold", "골드", "III")]


def _count(s, kind):
    df = s["df"]
    return int(df.loc[df["kind"] == kind, "word"].nunique()) if len(df) else 0


def _hours(s):
    df = s["df"]
    if not len(df):
        return []
    sub = df[~df["kind"].isin(["attend", "streak", "perfect"])]
    return [datetime.fromtimestamp(float(t), KST).hour for t in sub["ts"]]


def _weekend(s):
    wd = {date.fromisoformat(d).weekday() for d in s["days"]}
    return 5 in wd and 6 in wd


def _stages_touched(s):
    df = s["df"]
    if not len(df):
        return 0
    words = set(df["word"])
    seen = set()
    for stg, ents in data.STAGE_ENTRIES.items():
        if any(w.startswith((f"R:{stg}", f"G:{stg}")) for w in words) or words & {e["w"] for e in ents}:
            seen.add(stg)
    return len(seen)


# (id, 이모지, 이름, 설명(단위 포함), 값 함수, [브론즈, 실버, 골드] 기준)
FAMILIES = [
    ("att", "📅", "출석 도장", "출석한 날 {n}일", lambda s: s["att"], [1, 7, 20]),
    ("streak", "🔥", "불꽃 연속 출석", "{n}일 연속 출석", lambda s: s["best"], [3, 7, 14]),
    ("known", "🃏", "단어 수집가", "외운 단어 {n}개", lambda s: s["known"], [10, 30, 50]),
    ("first", "🎯", "백발백중", "단어 퀴즈 한 번에 정답 {n}번", lambda s: s["first"], [10, 30, 60]),
    ("scene", "📖", "책벌레", "지문 장면 {n}개 읽기", lambda s: _count(s, "r_read"), [6, 12, 18]),
    ("read", "🔎", "지문 탐정", "지문 퀴즈 {n}문제 해결", lambda s: s["r_done"], [8, 16, 24]),
    ("gram", "📐", "문법 장인", "문법 퀴즈 {n}문제 해결", lambda s: s["g_done"], [8, 24, 48]),
    ("perfect", "💯", "퍼펙트", "단어 퀴즈 퍼펙트 {n}번", lambda s: s["perfect"], [1, 3, 10]),
    ("clear", "🌏", "지구 한 바퀴", "지문·문법 완료 {n}개", lambda s: _count(s, "r_clear") + _count(s, "g_clear"), [1, 4, 9]),
    ("xp", "⭐", "경험치 부자", "XP {n}", lambda s: s["xp"], [200, 600, 1500]),
    ("game", "🎮", "게임 마니아", "게임 {n}판", lambda s: int((s["df"]["kind"] == "game").sum()) if len(s["df"]) else 0, [1, 10, 30]),
]

# 특별 배지 (한 번만): (id, 이모지, 이름, 조건 설명, 조건 함수)
SPECIALS = [
    ("owl", "🌙", "올빼미", "밤 10시 이후에 공부하기", lambda s: any(h >= 22 for h in _hours(s))),
    ("early", "🌅", "얼리버드", "아침 7시 전에 공부하기", lambda s: any(h < 7 for h in _hours(s))),
    ("weekend", "🗓️", "주말 전사", "토요일과 일요일에 모두 출석하기", _weekend),
    ("explorer", "🧭", "세 수준 탐험가", "초등·중학교·고등학교를 모두 공부하기", lambda s: _stages_touched(s) >= 3),
]


def evaluate(s):
    """배지 목록: dict(id, emoji, name, tier(-1=아직), tier_name, value, desc, next, pct, special)"""
    out = []
    for bid, emo, name, desc, fn, th in FAMILIES:
        try:
            v = int(fn(s) or 0)
        except Exception:
            v = 0
        tier = sum(v >= t for t in th) - 1
        nxt = th[tier + 1] if tier + 1 < len(th) else None
        lo = th[tier] if tier >= 0 else 0
        pct = 100 if nxt is None else max(0, min(100, (v - lo) / (nxt - lo) * 100))
        out.append(dict(id=bid, emoji=emo, name=name, tier=tier, value=v, special=False,
                        tier_name=TIERS[tier][1] if tier >= 0 else "잠김",
                        desc=desc.format(n=th[max(tier, 0)]), next=nxt,
                        next_desc=desc.format(n=nxt) if nxt else "", pct=pct, th=th))
    for bid, emo, name, cond, fn in SPECIALS:
        try:
            ok = bool(fn(s))
        except Exception:
            ok = False
        out.append(dict(id=bid, emoji=emo, name=name, tier=3 if ok else -1, value=int(ok), special=True,
                        tier_name="특별" if ok else "잠김", desc=cond, next=None, next_desc="", pct=100 if ok else 0, th=[1]))
    return out


def earned_keys(s):
    return {f"{b['id']}:{b['tier']}" for b in evaluate(s) if b["tier"] >= 0}


def summary(s):
    bs = evaluate(s)
    got = [b for b in bs if b["tier"] >= 0]
    gold = sum(b["tier"] == 2 for b in got)
    return len(got), len(bs), gold


def check_new(s):
    """지난번보다 새로 얻은(또는 등급이 오른) 배지 → 알림 문구 목록"""
    keys = earned_keys(s)
    seen = ss.get("_bdg_seen")
    ss._bdg_seen = keys
    if seen is None:
        return []
    msgs = []
    for b in evaluate(s):
        if b["tier"] >= 0 and f"{b['id']}:{b['tier']}" not in seen:
            msgs.append(f"🏅 새 배지! {b['emoji']} {b['name']} · {b['tier_name']}")
    return msgs


def _cls(b):
    if b["special"]:
        return "special" if b["tier"] >= 0 else "locked"
    return TIERS[b["tier"]][0] if b["tier"] >= 0 else "locked"


def card_html(b, compact=False):
    cls = _cls(b)
    roman = ("★" if b["special"] else TIERS[b["tier"]][2]) if b["tier"] >= 0 else ""
    lock = "<span class='lk'>🔒</span>" if b["tier"] < 0 else ""
    stars = "" if b["special"] else "".join(
        f"<i class='{'on' if k <= b['tier'] else ''}'>★</i>" for k in range(3))
    if b["special"]:
        status = "특별 배지 획득!" if b["tier"] >= 0 else "특별 배지 · 잠김"
        foot = f"<div class='bq'>{html.escape(b['desc'])}</div>"
    else:
        status = f"{b['tier_name']} · {html.escape(b['desc'])}" if b["tier"] >= 0 else f"잠김 · {html.escape(b['desc'])}"
        if b["next"] is None:
            foot = "<div class='bp'><i style='width:100%'></i></div><div class='bq'>최고 등급 달성! 🎉</div>"
        elif b["tier"] < 0:
            foot = (f"<div class='bp'><i style='width:{b['pct']:.0f}%'></i></div>"
                    f"<div class='bq'>브론즈까지 {b['value']} / {b['next']}</div>")
        else:
            foot = (f"<div class='bp'><i style='width:{b['pct']:.0f}%'></i></div>"
                    f"<div class='bq'>{TIERS[b['tier'] + 1][1]}까지 {b['value']} / {b['next']}</div>")
    title = f"{b['name']} — {b['desc']}"
    if compact:
        return (f"<div class='bdg {cls} c' title='{html.escape(title)}'><div class='medal'><span class='emo'>{b['emoji']}</span>"
                f"{lock}<span class='rm'>{roman}</span></div><div class='bn'>{html.escape(b['name'])}</div></div>")
    return (f"<div class='bdg {cls}' title='{html.escape(title)}'><div class='medal'><span class='emo'>{b['emoji']}</span>"
            f"{lock}<span class='rm'>{roman}</span></div><div class='bn'>{html.escape(b['name'])}</div>"
            f"<div class='bs'>{stars}</div><div class='bt'>{status}</div>{foot}</div>")


def render(s, compact=False, only_earned=False):
    bs = evaluate(s)
    if only_earned:
        bs = [b for b in bs if b["tier"] >= 0]
    st.markdown("<div class='bdgs" + (" c" if compact else "") + "'>" + "".join(card_html(b, compact) for b in bs)
                + "</div>", unsafe_allow_html=True)
