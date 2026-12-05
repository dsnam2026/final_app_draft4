"""학급과 학급 단어장 (로그인한 사용자 기준, 세션에 저장해 두고 씀)."""
import re

import streamlit as st

from core import auth, data, db, ui
from core.config import STAGES

ss = st.session_state


def my_classes(refresh=False):
    """선생님은 자기가 만든 학급, 학생은 참여한 학급(번호 포함)"""
    u = auth.current_user()
    if not u or u.get("guest") or not db.configured():
        return []
    if refresh or "_my_classes" not in ss:
        ss._my_classes = (db.classes_for_teacher(u["id"]) if u["role"] == "teacher"
                          else db.classes_of_student(u["id"]))
    return ss._my_classes


def my_lists(refresh=False):
    if refresh or "_my_lists" not in ss:
        cls = my_classes()
        ss._my_lists = db.lists_for_classes([c["id"] for c in cls]) if cls else []
    return ss._my_lists


def refresh():
    ss.pop("_my_classes", None)
    ss.pop("_my_lists", None)
    ss.pop("_mates", None)


def list_entries(lst):
    return data.dedupe([data.custom_entry(i.get("w", ""), i.get("k", ""), i.get("ex", ""))
                        for i in (lst.get("items") or []) if i.get("w")])


def registry():
    """내 학급 단어장의 모든 단어 → 항목 (저장한 단어장 단어에 선생님이 쓴 뜻을 보여 주려고)"""
    reg = {}
    for lst in my_lists():
        for e in list_entries(lst):
            reg.setdefault(e["w"], e)
    return reg


def class_label(c):
    s = c["name"]
    if c.get("stage") in STAGES:
        s += f" · {STAGES[c['stage']]['name']}"
    if c.get("serial_no") is not None and "serial_no" in c:
        s += f" · {c['serial_no']}번"
    return s


def pick_teacher_class(state_key="t_class"):
    """선생님 화면의 학급 고르기. 학급이 없으면 안내하고 멈춤."""
    cls = my_classes()
    if not cls:
        st.info("아직 학급이 없어요. **내 학급**에서 먼저 학급을 만들어 주세요.")
        st.page_link("app_pages/teacher_classes.py", label="내 학급으로 가기")
        st.stop()
    by_id = {c["id"]: c for c in cls}
    cid = ui.sticky_select("학급", list(by_id), state_key, format_func=lambda i: class_label(by_id[i]))
    return by_id[cid]


# ───────────── 단어장 입력 형식 ─────────────
_WORD_RE = re.compile(r"[A-Za-z]")


def parse_items(text):
    """한 줄에 한 단어:  word | 뜻 | 예문   (뜻·예문은 선택, 탭이나 쉼표도 가능)"""
    items, errors, seen = [], [], set()
    for n, raw in enumerate((text or "").splitlines(), start=1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if "|" in line:
            parts = [p.strip() for p in line.split("|")]
        elif "\t" in line:
            parts = [p.strip() for p in line.split("\t")]
        elif "," in line:
            parts = [p.strip() for p in line.split(",", 1)]
        else:
            parts = [line]
        w = parts[0]
        k = parts[1] if len(parts) > 1 else ""
        ex = " | ".join(parts[2:]).strip() if len(parts) > 2 else ""
        if not _WORD_RE.search(w):
            errors.append(f"{n}번째 줄: '{w}'은(는) 영어 단어가 아닌 것 같아요.")
            continue
        if len(w) > 40:
            errors.append(f"{n}번째 줄: 단어가 너무 길어요.")
            continue
        if not k:
            base = data.bank_entry(w)
            if base:
                k = base["k"]
            else:
                errors.append(f"{n}번째 줄: '{w}'은(는) Lesson 3 핵심 단어가 아니라서 뜻을 함께 적어 주세요.")
                continue
        if w.lower() in seen:
            continue
        seen.add(w.lower())
        items.append({"w": w, "k": k, "ex": ex})
    return items, errors


def items_to_text(items):
    lines = []
    for i in items or []:
        parts = [i.get("w", ""), i.get("k", "")]
        if i.get("ex"):
            parts.append(i["ex"])
        lines.append(" | ".join(parts))
    return "\n".join(lines)
