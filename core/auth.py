"""계정: 로그인 · 새로 가입(학생 / 선생님) · 게스트 · 비밀번호."""
import hashlib
import hmac
import re
import secrets

import streamlit as st

from core import db, store

ss = st.session_state
GUEST = "__guest__"
TEMP_CHARS = "abcdefghjkmnpqrstuvwxyz23456789"


def _hash(pw, salt):
    return hashlib.pbkdf2_hmac("sha256", pw.encode(), bytes.fromhex(salt), 120_000).hex()


def hash_pw(pw):
    salt = secrets.token_hex(16)
    return salt, _hash(pw, salt)


def check_pw(pw, salt, pw_hash):
    return hmac.compare_digest(_hash(pw, salt), pw_hash or "")


def temp_password():
    return "".join(secrets.choice(TEMP_CHARS) for _ in range(6))


# ───────────── 세션 ─────────────
def current_user():
    return ss.get("user")


def is_guest():
    u = current_user()
    return bool(u and u.get("guest"))


def is_teacher():
    u = current_user()
    return bool(u and u.get("role") == "teacher")


def _start(u):
    ss.user = dict(id=u["id"], username=u["username"], name=u["display_name"], role=u["role"], guest=False)
    store.load_record(u["id"])
    for k in ("_my_classes", "_my_lists"):
        ss.pop(k, None)
    db.touch(u["id"])


def login(username, pw):
    u = db.get_user_by_username((username or "").strip())
    if not u or not check_pw(pw, u["salt"], u["pw_hash"]):
        return False
    _start(u)
    return True


def start_guest():
    ss.user = dict(id=None, username=GUEST, name="게스트", role="student", guest=True)
    ss._rec = store.empty_record()


def logout():
    keep = {k: ss[k] for k in ("accent", "rate", "font") if k in ss}
    for k in list(ss.keys()):
        del ss[k]
    ss.update(keep)


def register(user, pw, name, role="student", class_code=""):
    """새로 가입 (학생 / 선생님). 학생은 학급 코드를 넣으면 바로 그 학급에 들어가요. 오류 메시지 또는 None"""
    user = (user or "").strip()
    if not (2 <= len(user) <= 16) or user == GUEST:
        return "ID는 2~16자로 입력해 주세요."
    if len(pw) < 4:
        return "비밀번호는 4자 이상이어야 해요."
    if not (name or "").strip() or len(name.strip()) > 20:
        return "이름을 입력해 주세요 (20자 이내)."
    cls = None
    if role == "student" and (class_code or "").strip():
        cls = db.class_by_code(class_code)
        if not cls:
            return "학급 코드를 찾을 수 없어요. 선생님께 다시 확인해 주세요."
    if db.get_user_by_username(user):
        return "이미 있는 ID예요."
    salt, h = hash_pw(pw)
    try:
        u = db.create_user(user, name.strip(), role, salt, h)
    except db.DBError as e:
        return str(e)
    if cls:
        db.enroll(cls["id"], u["id"])
    _start(u)
    return None


def change_password(uid, old, new):
    u = db.get_user(uid)
    if not u or not check_pw(old, u["salt"], u["pw_hash"]):
        return "현재 비밀번호가 맞지 않아요."
    if len(new) < 4:
        return "새 비밀번호는 4자 이상이어야 해요."
    salt, h = hash_pw(new)
    db.update_user(uid, salt=salt, pw_hash=h)
    return None


def reset_password(uid):
    """선생님용: 학생에게 새 임시 비밀번호를 만들어 줌"""
    pw = temp_password()
    salt, h = hash_pw(pw)
    db.update_user(uid, salt=salt, pw_hash=h)
    return pw


def bulk_create(cid, names, prefix):
    """이름 목록으로 학생 계정을 한꺼번에 만들고 학급에 넣음 → 나눠 줄 ID·임시 비밀번호 표"""
    prefix = (prefix or "").strip()
    if not re.fullmatch(r"[A-Za-z0-9_.-]{1,12}", prefix):
        raise db.DBError("ID 앞부분은 영문·숫자 1~12자로 입력해 주세요 (예: 1-3-, kim).")
    out, k = [], 1
    for name in names:
        name = name.strip()[:20]
        if not name:
            continue
        while db.get_user_by_username(f"{prefix}{k:02d}"):
            k += 1
        username, pw = f"{prefix}{k:02d}", temp_password()
        salt, h = hash_pw(pw)
        u = db.create_user(username, name, "student", salt, h)
        no = db.enroll(cid, u["id"])
        out.append({"번호": no, "이름": name, "ID": username, "임시 비밀번호": pw})
        k += 1
    return out
