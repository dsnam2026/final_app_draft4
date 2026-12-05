"""단어 데이터 — Lesson 3 핵심 어휘 (초등 15 · 중학교 15 · 고등학교 20).

단어 항목(entry)은 dict:
  {w, no, level(단계 이름), stage, k(뜻), pos, var(관련 형태), syn(유의어), ant(반의어),
   ex[예문], ko(예문 해석), src(예문 출처), custom(학급 단어장 단어인지)}
내용은 core/lesson.py 에서 고치면 돼요.
"""
import difflib
import random
import re

from core.config import STAGES
from core.lesson import VOCAB

POS_NAMES = {"n": "명사", "v": "동사", "adj": "형용사", "adv": "부사", "prep": "전치사", "conj": "접속사",
             "pron": "대명사", "det": "한정사", "modal": "조동사", "num": "수사", "interj": "감탄사"}
POS_ABBR = {"n": "n.", "v": "v.", "adj": "adj.", "adv": "adv.", "prep": "prep.", "conj": "conj.",
            "pron": "pron.", "det": "det.", "modal": "modal", "num": "num.", "interj": "interj."}
POS_BY_NAME = {v: k for k, v in POS_NAMES.items()}


def guess_pos(w, k):
    """학급 단어장에 새로 넣은 단어의 품사 추정 (뜻의 끝 글자로)"""
    k = k or ""
    if k.endswith("다"):
        return "v"
    if k.endswith(("의", "인", "한", "은", "는", "운", "된", "런", "운")):
        return "adj"
    if w.lower().endswith("ly") and k.endswith(("히", "게", "이", "로")):
        return "adv"
    return "n"


def _build():
    stage_entries, no = {}, 0
    for key, words in VOCAB.items():
        out = []
        for v in words:
            no += 1
            out.append(dict(w=v["w"], no=no, level=STAGES[key]["name"], stage=key, k=v["k"], pos=v["pos"],
                            var=v.get("forms", ""), syn=v.get("syn", ""), ant=v.get("ant", ""),
                            ex=[v["ex"]] if v.get("ex") else [], ko=v.get("ko", ""), src=v.get("src", ""),
                            custom=False))
        stage_entries[key] = out
    return stage_entries


STAGE_ENTRIES = _build()
LEVEL_NAMES = [STAGES[k]["name"] for k in STAGES]
LEVEL_WORDS = {STAGES[k]["name"]: [e["w"] for e in STAGE_ENTRIES[k]] for k in STAGES}
W = {}
for _k in STAGES:
    for _e in STAGE_ENTRIES[_k]:
        W.setdefault(_e["w"], _e)
ALL = list(W)
_LOWER = {w.lower(): w for w in ALL}


def stem(w):
    """변형(countries, greeted, smiles …)까지 찾기 위한 줄기: 5글자 이상이고 e/y로 끝나면 마지막 글자를 뺌"""
    return w[:-1] if len(w) > 4 and w[-1:] in "ey" else w


def word_pattern(w):
    """문장에서 단어(변형 포함)를 찾는 정규식. 두 단어 표현도 지원: hold out → holds out, held out …
    (Python과 JavaScript에서 똑같이 쓸 수 있는 문법만 써요)"""
    parts = w.split()
    first = parts[0]
    if first.lower() == "hold":
        head = r"\b(?:hold|held)\w*"
    else:
        head = r"\b" + re.escape(stem(first)) + r"\w*"
    return head + "".join(r"\s+" + re.escape(p) + r"\b" for p in parts[1:])


def entry(x):
    """단어 문자열 또는 항목 → 항목"""
    return x if isinstance(x, dict) else W[x]


def pos_label(x):
    p = entry(x)["pos"]
    return f"{POS_NAMES[p]} ({POS_ABBR[p]})"


def bank_entry(word):
    w = word if word in W else _LOWER.get(word.strip().lower())
    return W[w] if w else None


def custom_entry(word, meaning="", example=""):
    """학급 단어장 단어 → 항목 (Lesson 3 단어면 비어 있는 정보를 채워 줌)"""
    word = word.strip()
    base = bank_entry(word)
    meaning = (meaning or "").strip() or (base["k"] if base else "")
    example = (example or "").strip()
    e = dict(base) if base else dict(w=word, no=0, level="학급 단어장", stage=None, pos=guess_pos(word, meaning), var="",
                                     syn="", ant="", ex=[], ko="", src="")
    e.update(w=word, k=meaning, custom=True)
    if example:
        e.update(ex=[example], ko="", src="선생님")
    return e


def resolve(word, registry=None):
    """저장된 단어 → 항목 (학급 단어장 먼저, 다음 Lesson 3 단어)"""
    if registry and word in registry:
        return registry[word]
    return bank_entry(word) or custom_entry(word, "—")


def dedupe(entries):
    seen, out = set(), []
    for e in entries:
        if e["w"].lower() not in seen:
            seen.add(e["w"].lower())
            out.append(e)
    return out


# ───────────────────────── 예문 ─────────────────────────
def examples_for(x):
    return list(entry(x).get("ex") or [])


def example_source(x):
    src = entry(x).get("src") or ""
    if src.startswith("Scene"):
        return f"예문 출처 · 지문 {src}"
    if src == "선생님":
        return "예문 출처 · 선생님"
    return "학습용 예문" if src else ""


def ko_for(x, sentence):
    """예문의 한국어 해석 (없으면 빈 문자열)"""
    e = entry(x)
    return e.get("ko", "") if e.get("ex") and sentence == e["ex"][0] else ""


# ───────────────────────── 보기 만들기 ─────────────────────────
def make_options(e, deck=()):
    """정답 + 오답 3개 (같은 묶음 → 같은 단계 → 전체 순서, 뜻이 같거나 철자가 비슷한 단어는 제외)"""
    word = e["w"]
    chosen, seen = [e], {e["k"]}

    def ok(x):
        if x["w"].lower() == word.lower() or x["k"] in seen or not x["k"] or x["k"] == "—":
            return False
        return difflib.SequenceMatcher(None, x["w"].lower(), word.lower()).ratio() < 0.8

    same_stage = STAGE_ENTRIES.get(e.get("stage"), [])
    everything = [x for k in STAGE_ENTRIES for x in STAGE_ENTRIES[k]]
    for pool in (list(deck), same_stage, everything):
        for x in random.sample(pool, len(pool)):
            if len(chosen) == 4:
                break
            if ok(x):
                chosen.append(x)
                seen.add(x["k"])
    random.shuffle(chosen)
    return chosen
