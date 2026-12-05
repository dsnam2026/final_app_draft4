"""Supabase 저장소 — 모든 데이터베이스 작업을 여기서 처리해요.

표는 supabase_schema.sql 로 만들어요. 앱은 service_role(secret) 키로 접속하는데, 이 키는
Streamlit 서버에만 있고 학생 브라우저로는 가지 않아요. 표에는 RLS가 켜져 있고 정책이 없어서
공개용 anon 키로는 아무것도 읽을 수 없어요.
"""
import secrets
from datetime import datetime, timezone

import streamlit as st

PAGE = 1000          # Supabase는 한 번에 최대 1,000행을 돌려줘요
ID_CHUNK = 100       # .in_() 주소가 너무 길어지지 않게
CODE_CHARS = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"  # 헷갈리는 0/O/1/I 제외


class DBError(Exception):
    """사용자에게 보여 줄 오류"""


def now_iso():
    return datetime.now(timezone.utc).isoformat()


# ───────────────────────── 연결 설정 (Secrets) ─────────────────────────
URL_NAMES = ("url", "URL", "SUPABASE_URL", "supabase_url")
KEY_NAMES = ("key", "KEY", "SUPABASE_KEY", "supabase_key", "service_role", "SERVICE_ROLE_KEY",
             "SUPABASE_SERVICE_ROLE_KEY", "secret_key", "SUPABASE_SECRET_KEY")


def _pick(d, names):
    for n in names:
        try:
            v = d.get(n) if hasattr(d, "get") else None
        except Exception:
            v = None
        if v:
            return str(v).strip()
    return ""


def credentials():
    """Secrets에서 (url, key) 찾기. 아래 형식을 모두 받아요.
       [supabase] url/key  ·  [connections.supabase] SUPABASE_URL/SUPABASE_KEY  ·  맨 위 SUPABASE_URL/SUPABASE_KEY"""
    try:
        sec = st.secrets
        places = [sec.get("supabase"), sec.get("SUPABASE"), (sec.get("connections") or {}).get("supabase"), sec]
    except Exception:
        return "", ""
    for d in places:
        if d is None:
            continue
        url, key = _pick(d, URL_NAMES), _pick(d, KEY_NAMES)
        if url and key:
            return url.rstrip("/"), key
    return "", ""


def configured():
    url, key = credentials()
    return bool(url and key) and "YOUR-" not in url + key


def secrets_problem():
    """연결이 안 될 때 무엇이 문제인지 사람이 읽을 수 있게 (키 값은 보여 주지 않아요)"""
    try:
        names = list(st.secrets.keys())
    except Exception as e:
        return (f"Secrets를 읽지 못했어요 ({type(e).__name__}). Secrets 칸의 TOML 형식을 확인하세요: "
                "따옴표 짝, [supabase] 줄, '=' 기호가 맞는지 보세요.")
    if not names:
        return "Secrets가 비어 있어요. Streamlit Cloud → 앱 → Settings → Secrets에 Supabase 주소와 키를 넣고 Save를 누르세요."
    url, key = credentials()
    if not url or not key:
        return (f"Secrets에서 이런 항목만 찾았어요: {', '.join(map(str, names))}. "
                "[supabase] 아래에 url = \"…\" 와 key = \"…\" 두 줄이 있어야 해요.")
    if "YOUR-" in url + key:
        return "Secrets에 예시 값(YOUR-…)이 그대로 있어요. 진짜 Supabase 주소와 키로 바꿔 주세요."
    if not url.startswith("https://") or ".supabase.co" not in url:
        return "url은 https://(프로젝트 ID).supabase.co 형식이어야 해요. (뒤에 /rest/v1 같은 것은 붙이지 마세요)"
    return ""


@st.cache_resource(show_spinner=False)
def _client(url, key):
    from supabase import create_client
    return create_client(url, key)


def client():
    return _client(*credentials())


@st.cache_data(ttl=60, show_spinner=False)
def health(url):
    """실제로 표를 하나 읽어 봐서 연결을 확인해요. (정상: '', 문제: 사람이 읽을 안내문)"""
    try:
        client().table("app_users").select("id").limit(1).execute()
        return ""
    except Exception as e:
        msg = str(e)
        low = msg.lower()
        if "invalid api key" in low or "401" in low or "jwt" in low or "unauthorized" in low:
            return "Supabase 키가 맞지 않아요. 삭제한 예전 키가 아닌지, service_role(또는 sb_secret_) 키를 넣었는지 확인하세요."
        if "app_users" in low and ("does not exist" in low or "not find" in low or "42p01" in low or "pgrst205" in low):
            return "Supabase에 표가 아직 없어요. SQL Editor에서 supabase_schema.sql 전체를 실행하세요."
        if "name or service not known" in low or "getaddrinfo" in low or "connect" in low or "resolve" in low:
            return "Supabase 주소에 접속하지 못했어요. url의 프로젝트 ID가 맞는지, 프로젝트가 일시 정지(Paused)되지 않았는지 확인하세요."
        if "permission denied" in low or "42501" in low:
            return "권한이 없어요. anon(public) 키가 아니라 service_role(또는 sb_secret_) 키를 넣어야 해요."
        return f"Supabase 연결 오류: {msg[:200]}"


def connection_problem():
    """Secrets 형식 → 실제 접속 순서로 확인. 문제가 없으면 빈 문자열"""
    p = secrets_problem()
    if p:
        return p
    return health(credentials()[0])


def _t(name):
    return client().table(name)


def _rows(query):
    return query.execute().data or []


def _all(make_query):
    """1,000행씩 끝까지 가져오기. make_query()는 매번 새로 만든, 정렬된 쿼리여야 해요."""
    out, start = [], 0
    while True:
        chunk = make_query().range(start, start + PAGE - 1).execute().data or []
        out.extend(chunk)
        if len(chunk) < PAGE:
            return out
        start += PAGE


def _chunks(items, size=ID_CHUNK):
    items = list(items)
    for i in range(0, len(items), size):
        yield items[i:i + size]


def is_duplicate(err):
    s = str(err).lower()
    return "23505" in s or "duplicate" in s


# ───────────────────────── 계정 ─────────────────────────
def get_user_by_username(username):
    r = _rows(_t("app_users").select("*").eq("username", username).limit(1))
    return r[0] if r else None


def get_user(uid):
    r = _rows(_t("app_users").select("*").eq("id", uid).limit(1))
    return r[0] if r else None


def get_users(ids):
    out = []
    for part in _chunks(set(ids)):
        out += _rows(_t("app_users").select("id, username, display_name, role, created_at, last_seen")
                     .in_("id", part))
    return out


def create_user(username, display_name, role, salt, pw_hash):
    try:
        r = _rows(_t("app_users").insert(dict(username=username, display_name=display_name, role=role,
                                              salt=salt, pw_hash=pw_hash)))
    except Exception as e:
        if is_duplicate(e):
            raise DBError("이미 있는 ID예요.") from e
        raise
    return r[0]


def update_user(uid, **fields):
    _t("app_users").update(fields).eq("id", uid).execute()


def touch(uid):
    try:
        update_user(uid, last_seen=now_iso())
    except Exception:
        pass


# ───────────────────────── 학급 ─────────────────────────
def _new_code():
    return "".join(secrets.choice(CODE_CHARS) for _ in range(6))


def create_class(teacher_id, name, stage, note=""):
    for _ in range(8):
        try:
            return _rows(_t("classes").insert(dict(teacher_id=teacher_id, name=name, stage=stage, note=note,
                                                   join_code=_new_code())))[0]
        except Exception as e:
            if not is_duplicate(e):
                raise
    raise DBError("학급 코드를 만들지 못했어요. 다시 시도해 주세요.")


def classes_for_teacher(teacher_id):
    return _rows(_t("classes").select("*").eq("teacher_id", teacher_id).order("created_at"))


def class_by_code(code):
    code = (code or "").strip().upper()
    if not code:
        return None
    r = _rows(_t("classes").select("*").eq("join_code", code).limit(1))
    return r[0] if r else None


def get_classes(ids):
    out = []
    for part in _chunks(set(ids)):
        out += _rows(_t("classes").select("*").in_("id", part))
    return out


def update_class(cid, **fields):
    _t("classes").update(fields).eq("id", cid).execute()


def regenerate_code(cid):
    for _ in range(8):
        code = _new_code()
        try:
            update_class(cid, join_code=code)
            return code
        except Exception as e:
            if not is_duplicate(e):
                raise
    raise DBError("학급 코드를 만들지 못했어요. 다시 시도해 주세요.")


def delete_class(cid):
    _t("classes").delete().eq("id", cid).execute()


# ───────────────────────── 학급 명단 (번호) ─────────────────────────
def roster(cid):
    """학급 학생 목록 (번호순): [{id, username, display_name, last_seen, serial_no, joined_at}]"""
    enr = _all(lambda: _t("enrollments").select("*").eq("class_id", cid).order("serial_no"))
    users = {u["id"]: u for u in get_users([e["student_id"] for e in enr])}
    out = [dict(users[e["student_id"]], serial_no=e["serial_no"], joined_at=e["joined_at"])
           for e in enr if e["student_id"] in users]
    return sorted(out, key=lambda r: r["serial_no"])


def enroll(cid, sid):
    """학생을 학급에 넣고 다음 빈 번호를 줘요. 번호를 돌려줘요."""
    for _ in range(5):
        enr = _rows(_t("enrollments").select("student_id, serial_no").eq("class_id", cid))
        for e in enr:
            if e["student_id"] == sid:
                return e["serial_no"]
        nxt = max([e["serial_no"] for e in enr if e["serial_no"] > 0], default=0) + 1
        try:
            _t("enrollments").insert(dict(class_id=cid, student_id=sid, serial_no=nxt)).execute()
            return nxt
        except Exception as e:
            if not is_duplicate(e):
                raise
    raise DBError("번호를 정하지 못했어요. 다시 시도해 주세요.")


def unenroll(cid, sid):
    _t("enrollments").delete().eq("class_id", cid).eq("student_id", sid).execute()


def _set_no(cid, sid, no):
    _t("enrollments").update(dict(serial_no=no)).eq("class_id", cid).eq("student_id", sid).execute()


def set_serial(cid, sid, new_no):
    """번호 바꾸기. 그 번호를 다른 학생이 쓰고 있으면 두 학생의 번호를 맞바꿔요."""
    enr = _rows(_t("enrollments").select("student_id, serial_no").eq("class_id", cid))
    mine = next((e for e in enr if e["student_id"] == sid), None)
    if not mine or mine["serial_no"] == new_no:
        return None
    other = next((e for e in enr if e["serial_no"] == new_no), None)
    if other:
        _set_no(cid, other["student_id"], -new_no - 100000)   # 잠깐 비켜 두기
        _set_no(cid, sid, new_no)
        _set_no(cid, other["student_id"], mine["serial_no"])
        return other["student_id"]
    _set_no(cid, sid, new_no)
    return None


def renumber(cid, ordered_ids):
    """주어진 순서대로 1, 2, 3 … 번호를 다시 매겨요."""
    for i, sid in enumerate(ordered_ids, start=1):
        _set_no(cid, sid, -i)
    for i, sid in enumerate(ordered_ids, start=1):
        _set_no(cid, sid, i)


def classes_of_student(sid):
    enr = _rows(_t("enrollments").select("class_id, serial_no").eq("student_id", sid))
    cls = {c["id"]: c for c in get_classes([e["class_id"] for e in enr])}
    out = [dict(cls[e["class_id"]], serial_no=e["serial_no"]) for e in enr if e["class_id"] in cls]
    return sorted(out, key=lambda c: c.get("created_at") or "")


# ───────────────────────── 단어 표시 (저장 / 외운 / 틀린) ─────────────────────────
def load_marks(uid):
    out = {"star": {}, "known": {}, "missed": {}}
    for r in _all(lambda: _t("marks").select("word, kind, n").eq("user_id", uid).order("word").order("kind")):
        out.setdefault(r["kind"], {})[r["word"]] = r["n"]
    return out


def marks_for_users(uids):
    out = {u: {"star": {}, "known": {}, "missed": {}} for u in uids}
    for part in _chunks(uids):
        for r in _all(lambda: _t("marks").select("user_id, word, kind, n").in_("user_id", part)
                      .order("user_id").order("word").order("kind")):
            out.setdefault(r["user_id"], {}).setdefault(r["kind"], {})[r["word"]] = r["n"]
    return out


def save_mark(uid, word, kind, n):
    _t("marks").upsert(dict(user_id=uid, word=word, kind=kind, n=n), on_conflict="user_id,word,kind").execute()


def delete_mark(uid, word, kind):
    _t("marks").delete().eq("user_id", uid).eq("word", word).eq("kind", kind).execute()


def delete_marks(uid, kinds):
    _t("marks").delete().eq("user_id", uid).in_("kind", list(kinds)).execute()


# ───────────────────────── 학습 이력 (XP) · 출석 ─────────────────────────
def add_event(uid, ts, day, word, kind, xp):
    _t("events").insert(dict(user_id=uid, ts=ts, day=day, word=word, kind=kind, xp=xp)).execute()


def load_events(uid):
    return _all(lambda: _t("events").select("ts, day, word, kind, xp").eq("user_id", uid).order("id"))


def events_for_users(uids, since_day=None):
    out = []
    for part in _chunks(uids):
        def q(part=part):
            query = _t("events").select("user_id, ts, day, word, kind, xp").in_("user_id", part)
            if since_day:
                query = query.gte("day", since_day)
            return query.order("id")
        out += _all(q)
    return out


def delete_events(uid):
    _t("events").delete().eq("user_id", uid).execute()


def load_attendance(uid):
    return {r["day"] for r in _all(lambda: _t("attendance").select("day").eq("user_id", uid).order("day"))}


def attendance_for_users(uids):
    out = {u: set() for u in uids}
    for part in _chunks(uids):
        for r in _all(lambda: _t("attendance").select("user_id, day").in_("user_id", part)
                      .order("user_id").order("day")):
            out.setdefault(r["user_id"], set()).add(r["day"])
    return out


def add_attendance(uid, day):
    _t("attendance").upsert(dict(user_id=uid, day=day), on_conflict="user_id,day").execute()


def delete_attendance(uid):
    _t("attendance").delete().eq("user_id", uid).execute()


# ───────────────────────── 편지함 ─────────────────────────
def load_mails(uid):
    return _all(lambda: _t("mails").select("id, day, sender, subject, body, unread").eq("user_id", uid).order("id"))


def add_mail(uid, day, sender, subject, body):
    r = _rows(_t("mails").insert(dict(user_id=uid, day=day, sender=sender, subject=subject, body=body, unread=True)))
    return r[0] if r else None


def read_all_mails(uid):
    _t("mails").update(dict(unread=False)).eq("user_id", uid).eq("unread", True).execute()


def delete_mail(uid, mid=None):
    q = _t("mails").delete().eq("user_id", uid)
    if mid is not None:
        q = q.eq("id", mid)
    q.execute()


# ───────────────────────── 학급 단어장 ─────────────────────────
def lists_for_classes(cids):
    out = []
    for part in _chunks(set(cids)):
        out += _rows(_t("word_lists").select("*").in_("class_id", part).order("created_at"))
    return out


def create_list(cid, title, items):
    r = _rows(_t("word_lists").insert(dict(class_id=cid, title=title, items=items)))
    return r[0] if r else None


def update_list(lid, **fields):
    _t("word_lists").update(dict(fields, updated_at=now_iso())).eq("id", lid).execute()


def delete_list(lid):
    _t("word_lists").delete().eq("id", lid).execute()


# ───────────────────────── 게임 랭킹 ─────────────────────────
def add_game_score(uid, game, level, score, correct, total, ms, reach):
    _t("game_scores").insert(dict(user_id=uid, game=game, level=level, score=int(score), correct=int(correct),
                                  total=int(total), ms=int(ms), reach=int(reach))).execute()


def game_scores(game):
    """한 게임의 모든 기록 (랭킹은 core/games.py에서 사람마다 최고 기록만 골라 계산)"""
    return _all(lambda: _t("game_scores").select("user_id, level, score, correct, total, ms, reach, created_at")
                .eq("game", game).order("id"))


def delete_game_scores(uid):
    _t("game_scores").delete().eq("user_id", uid).execute()
