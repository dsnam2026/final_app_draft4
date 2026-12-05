"""로그인한 사용자의 학습 기록: 단어 표시 · 학습 이력(XP) · 출석 · 편지함.

로그인할 때 Supabase에서 한 번 불러와 세션에 두고, 바뀔 때마다 Supabase에도 바로 저장해요.
(화면을 다시 그릴 때마다 데이터베이스에 묻지 않아서 빨라요.) 게스트는 세션에만 남아요.
통계 함수(stats_from …)와 배지(core/badges.py)는 선생님 리포트에서도 그대로 써요.
"""
import random
import time
from datetime import date, datetime, timedelta

import pandas as pd
import streamlit as st

from core import db
from core.config import KST, STREAK_BONUS, XP, XP_PER_LEVEL

ss = st.session_state
EV_COLS = ["ts", "day", "word", "kind", "xp"]


def user():
    return ss.get("user")


def uid():
    u = user()
    return None if not u or u.get("guest") else u["id"]


def display_name():
    u = user() or {}
    return "게스트" if u.get("guest") else (u.get("name") or u.get("username") or "")


def empty_record():
    return dict(marks={"star": {}, "known": {}, "missed": {}}, events=[], att=set(), mails=[])


def load_record(user_id):
    ss._rec = dict(marks=db.load_marks(user_id),
                   events=[tuple(r[c] for c in EV_COLS) for r in db.load_events(user_id)],
                   att=db.load_attendance(user_id),
                   mails=[dict(m, unread=1 if m["unread"] else 0) for m in db.load_mails(user_id)])


def _rec():
    if "_rec" not in ss:
        ss._rec = empty_record()
    return ss._rec


def _save(fn, *args):
    """Supabase에 저장 (실패해도 학습은 계속)"""
    if uid():
        try:
            fn(uid(), *args)
        except Exception as e:
            st.toast(f"기록을 저장하지 못했어요 ({type(e).__name__}). 인터넷 연결을 확인해 주세요.")


# ───────────────────────── 단어 표시 ─────────────────────────
def marks(kind):
    """{word: n}  (kind: star / known / missed)"""
    return dict(_rec()["marks"].get(kind, {}))


def mark(word, kind):
    d = _rec()["marks"].setdefault(kind, {})
    d[word] = d.get(word, 0) + 1
    _save(db.save_mark, word, kind, d[word])


def unmark(word, kind):
    if _rec()["marks"].get(kind, {}).pop(word, None) is not None:
        _save(db.delete_mark, word, kind)


def reset_records(kinds):
    """kinds: star / known / missed (단어 표시) · events (학습 이력·XP) · att (출석)"""
    r = _rec()
    for k in kinds:
        if k == "events":
            r["events"] = []
            _save(db.delete_events)
        elif k == "att":
            r["att"] = set()
            _save(db.delete_attendance)
        else:
            r["marks"][k] = {}
    mk = [k for k in kinds if k in ("star", "known", "missed")]
    if mk:
        _save(db.delete_marks, mk)


# ───────────────────────── 출석 · XP · 이벤트 로그 ─────────────────────────
def today():
    return datetime.now(KST).date()


def flash(msg):
    ss.flash = ss.get("flash", []) + [msg]


def _ins_event(word, kind, xp):
    ts, day = time.time(), today().isoformat()
    _rec()["events"].append((ts, day, word, kind, xp))
    _save(db.add_event, ts, day, word, kind, xp)


def events_df():
    return pd.DataFrame(_rec()["events"], columns=EV_COLS)


def total_xp():
    return sum(e[4] for e in _rec()["events"])


def has_event(word, kind):
    return any(e[2] == word and e[3] == kind for e in _rec()["events"])


def level_of(xp):
    return int(xp) // XP_PER_LEVEL + 1


def att_days():
    return set(_rec()["att"])


def stamp():
    """오늘 출석 도장. 처음 찍었으면 True (+XP, 연속 출석 3·7·14·30일째면 보너스 XP)"""
    d = today().isoformat()
    if d in _rec()["att"]:
        return False
    _rec()["att"].add(d)
    _save(db.add_attendance, d)
    _ins_event("", "attend", XP["attend"])
    n = streak(_rec()["att"])
    if n in STREAK_BONUS:
        _ins_event(f"streak{n}:{d}", "streak", STREAK_BONUS[n])
        flash(f"🔥 {n}일 연속 출석 보너스!  +{STREAK_BONUS[n]} XP")
    return True


def next_streak_goal(n):
    """다음 연속 출석 목표 (일수, 보너스 XP) — 다 넘으면 None"""
    return next(((k, v) for k, v in sorted(STREAK_BONUS.items()) if k > n), None)


def log_event(word, kind, xp=0):
    """학습 기록 + XP. 오늘 첫 학습이면 자동 출석, 레벨업이면 알림"""
    old = total_xp()
    _ins_event(word, kind, xp)
    if xp and level_of(old + xp) > level_of(old):
        flash(f"⬆️ LEVEL UP!  LV {level_of(old + xp)}")
    if stamp():
        flash(f"📅 오늘 출석 완료!  +{XP['attend']} XP")


def streak(days):
    d = today()
    if d.isoformat() not in days:
        d -= timedelta(days=1)
    n = 0
    while d.isoformat() in days:
        n += 1
        d -= timedelta(days=1)
    return n


def best_streak(days):
    best = cur = 0
    prev = None
    for iso in sorted(days):
        d = date.fromisoformat(iso)
        cur = cur + 1 if prev and (d - prev).days == 1 else 1
        best = max(best, cur)
        prev = d
    return best


# ───────────────────────── 통계 · 배지 (선생님 리포트에서도 사용) ─────────────────────────
def item_stats(df, p):
    """지문(p='r') / 문법(p='g') 문항: 맞힌 문항 수, 첫 시도 정답률, 첫 시도에 틀린 문항 id, 시도한 문항 수"""
    if not len(df):
        return 0, None, [], 0
    sub = df[df["kind"].isin([f"{p}_ok", f"{p}_ng"])]
    if not len(sub):
        return 0, None, [], 0
    first = sub.groupby("word", sort=False)["kind"].first()
    done = sub.loc[sub["kind"] == f"{p}_ok", "word"].nunique()
    return int(done), float((first == f"{p}_ok").mean()), list(first[first == f"{p}_ng"].index), len(first)


def stats_from(df, days, mk):
    kinds = df["kind"] if len(df) else pd.Series([], dtype=str)
    r_done, r_acc, r_wrong, r_n = item_stats(df, "r")
    g_done, g_acc, g_wrong, g_n = item_stats(df, "g")
    first, hint, reveal = (int((kinds == k).sum()) for k in ("first", "hint", "reveal"))
    qs = first + hint + reveal
    xp = int(df["xp"].sum()) if len(df) else 0
    return dict(df=df, days=days, xp=xp, level=level_of(xp), streak=streak(days), best=best_streak(days),
                att=len(days), known=len(mk.get("known", {})), star=len(mk.get("star", {})),
                missed=len(mk.get("missed", {})), first=first, hint=hint, reveal=reveal, questions=qs,
                acc=(first / qs if qs else 0.0), wrong=int((kinds == "wrong").sum()),
                perfect=int((kinds == "perfect").sum()), r_done=r_done, r_acc=r_acc, r_wrong=r_wrong, r_n=r_n,
                g_done=g_done, g_acc=g_acc, g_wrong=g_wrong, g_n=g_n)


def compute_stats():
    return stats_from(events_df(), att_days(), _rec()["marks"])


# ───────────────────────── 편지함 · 응원 편지 ─────────────────────────
# 응원 편지: (보낸 사람, 제목, 영어 한 줄, 한국어 한 줄)
CHEER_POOL = [
    ("마리 퀴리", "노벨상을 두 번 받은 끈기", "Keep going. The signal is getting stronger.", "계속 가요. 신호가 점점 강해지고 있어요."),
    ("토머스 에디슨", "수없이 시도한 전구", "Every mistake is a message from the future you.", "모든 실수는 미래의 당신이 보낸 메시지예요."),
    ("에이다 러브레이스", "컴퓨터보다 먼저 쓰인 프로그램", "You are building a bridge, one word at a time.", "당신은 한 단어씩 다리를 놓고 있어요."),
    ("헬렌 켈러", "손끝으로 배운 언어", "Words remember those who practice them.", "단어는 연습한 사람을 기억해요."),
    ("레오나르도 다 빈치", "질문으로 가득한 공책", "Keep your curiosity switched on.", "호기심의 불을 계속 켜 두세요."),
    ("갈릴레오 갈릴레이", "작은 망원경과 큰 하늘", "Look how far the words have carried you.", "단어들이 당신을 얼마나 멀리 데려왔는지 보세요."),
    ("아이작 뉴턴", "왜 떨어질까? 계속 물었다", "You are closer than you think.", "생각보다 더 가까이 왔어요."),
    ("알베르트 아인슈타인", "답보다 호기심", "Learning is just listening, repeated.", "배움이란 되풀이해서 듣는 일일 뿐이에요."),
    ("플로렌스 나이팅게일", "긴 밤을 밝힌 작은 등불", "Well done. The night is a little brighter.", "잘했어요. 밤이 조금 더 밝아졌어요."),
    ("넬슨 만델라", "27년의 인내", "Patience is a language too.", "인내도 하나의 언어예요."),
    ("어밀리아 에어하트", "혼자 건넌 대서양", "You showed up. That is the hardest part.", "당신은 와 주었어요. 그게 가장 어려운 일이에요."),
    ("오빌 라이트", "하늘을 바꾼 12초", "Small steps still cross the stars.", "작은 걸음도 별을 건너요."),
    ("루트비히 판 베토벤", "세상이 조용해진 뒤에 쓴 음악", "Not all progress is loud.", "모든 발전이 시끄러운 것은 아니에요."),
    ("프리다 칼로", "아파도 느낀 대로 그리기", "Courage is typing the word you are unsure of.", "용기란 확신 없는 단어를 직접 써 보는 것이에요."),
    ("찰스 다윈", "바다 위 5년, 하나의 큰 생각", "Today's effort will answer tomorrow's question.", "오늘의 노력이 내일의 질문에 답해 줄 거예요."),
    ("알렉산더 그레이엄 벨", "최초의 전화 통화", "Every reply begins with a single word.", "모든 답장은 한 단어에서 시작돼요."),
    ("사뮈엘 모스", "점과 선으로 보낸 첫 장거리 편지", "Someone out there is listening.", "저 너머에서 누군가 귀 기울이고 있어요."),
    ("요하네스 구텐베르크", "모두를 위한 활자", "Every word you keep opens a new door.", "간직한 단어 하나하나가 새로운 문을 열어요."),
    ("로절린드 프랭클린", "숨겨진 것을 본 사진 51번", "Do not fear the blank spaces. Fill them slowly.", "빈칸을 두려워하지 마세요. 천천히 채우면 돼요."),
    ("세종대왕", "모두가 읽을 수 있는 새 글자", "You did it. One more word is yours.", "해냈어요. 단어 하나가 더 당신의 것이 되었어요."),
    ("장영실", "비를 재던 발명가", "Trust the process, and trust yourself.", "과정을 믿고, 당신 자신을 믿으세요."),
    ("이순신", "파도가 높아도 침착하게", "Rest if you must, but do not forget the way.", "쉬어도 좋지만 길을 잊지는 마세요."),
    ("히파티아", "고대 알렉산드리아의 선생님", "Your voice is clearer than yesterday.", "당신의 목소리는 어제보다 또렷해요."),
    ("소크라테스", "좋은 질문을 던지는 기술", "What you learn tonight will speak for you tomorrow.", "오늘 배운 것이 내일 당신 대신 말해 줄 거예요."),
    ("니콜라우스 코페르니쿠스", "하늘을 보는 새로운 방법", "Great work. Take a breath and smile.", "훌륭해요. 숨을 고르고 웃어 보세요."),
    ("니콜라 테슬라", "번개처럼 오는 아이디어", "One more round, one more light.", "한 번 더, 또 하나의 불빛이에요."),
    ("루이 파스퇴르", "작은 것들이 만든 큰 발견", "A quiet day of study is never wasted.", "조용한 공부의 하루는 결코 헛되지 않아요."),
    ("애니 설리번", "손바닥에 글자를 써 준 선생님", "Someone out there is proud of you.", "어딘가에서 누군가가 당신을 자랑스러워해요."),
    ("해리엇 터브먼", "북극성을 따라 걷기", "You are not behind. You are on your way.", "뒤처진 게 아니에요. 가는 중이에요."),
    ("마하트마 간디", "작은 걸음으로 이룬 긴 행진", "A long walk is made of small steps.", "긴 길도 작은 걸음으로 이루어져요."),
]


def mail_rows():
    return list(reversed(_rec()["mails"]))


def mail_unread():
    return sum(1 for m in _rec()["mails"] if m["unread"])


def mail_add(sender, subject, body):
    day = today().isoformat()
    m = dict(id=max([m["id"] for m in _rec()["mails"]], default=0) + 1, day=day, sender=sender, subject=subject,
             body=body, unread=1)
    if uid():
        try:
            saved = db.add_mail(uid(), day, sender, subject, body)
            if saved:
                m["id"] = saved["id"]
        except Exception:
            pass
    _rec()["mails"].append(m)


def mail_read_all():
    if any(m["unread"] for m in _rec()["mails"]):
        for m in _rec()["mails"]:
            m["unread"] = 0
        _save(db.read_all_mails)


def mail_delete(mid=None):
    _rec()["mails"] = [m for m in _rec()["mails"] if mid is not None and m["id"] != mid]
    _save(db.delete_mail, mid)


def send_cheer(summary):
    """학습 한 판을 마치면 응원 편지를 편지함으로 보낸다 (지난 편지와 겹치지 않게 돌려 쓴다)"""
    seen = ss.get("mail_seen", [])
    left = [i for i in range(len(CHEER_POOL)) if i not in seen] or list(range(len(CHEER_POOL)))
    if len(left) == len(CHEER_POOL):
        seen = []
    i = random.choice(left)
    ss.mail_seen = seen + [i]
    sender, subject, en, ko = CHEER_POOL[i]
    mail_add(sender, subject, f"{display_name()}님, 수고했어요!\n\n{summary}\n\n{en}\n{ko}\n\n- {sender}")
    flash("응원 편지가 도착했어요 · 편지함을 확인해 보세요")
