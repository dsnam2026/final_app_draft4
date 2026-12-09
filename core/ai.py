"""🤖 AI 튜터 연결 — ChatGPT(OpenAI) · Gemini(Google) · Claude(Anthropic) 중 키가 있는 것을 써요.

Streamlit Cloud → Settings → Secrets 에 아래 중 하나 이상을 넣으면 켜져요 (키는 절대 GitHub에 올리지 마세요).

    [ai]
    gemini_key = "AIza..."          # Google AI Studio 키
    openai_key = "sk-..."           # OpenAI 키
    anthropic_key = "sk-ant-..."    # Anthropic 키
    # 선택: 모델을 바꾸고 싶을 때만
    # gemini_model = "gemini-3.6-flash"   (무료 등급 모델 · 막히면 자동으로 gemini-3.5-flash-lite로 다시 시도)
    # openai_model = "gpt-6-luna"
    # anthropic_model = "claude-haiku-5-5"
    # provider = "gemini"           # 키가 여러 개일 때 기본으로 쓸 회사

추가 라이브러리 없이 requests(Streamlit에 이미 들어 있음)로 각 회사 API를 직접 불러요.
"""
import requests
import streamlit as st

from core import data, reports, store
from core.config import APP_NAME, STAGES
from core.lesson import GRAMMAR, PASSAGES

PROVIDERS = {
    "gemini": dict(name="Gemini (Google)", key="gemini_key", model="gemini_model", default="gemini-3.6-flash",
                   env=("GEMINI_API_KEY", "GOOGLE_API_KEY")),
    "openai": dict(name="ChatGPT (OpenAI)", key="openai_key", model="openai_model", default="gpt-6-luna",
                   env=("OPENAI_API_KEY",)),
    "anthropic": dict(name="Claude (Anthropic)", key="anthropic_key", model="anthropic_model",
                      default="claude-haiku-5-5", env=("ANTHROPIC_API_KEY",)),
}
TIMEOUT = 60
MAX_OUT = 1200        # 답변 길이 상한 (토큰)
HISTORY = 16          # 모델에 보내는 최근 대화 수


class AIError(Exception):
    """사용자에게 그대로 보여 줄 한국어 오류"""


def _secrets():
    try:
        return st.secrets
    except Exception:
        return {}


def _get(name):
    s = _secrets()
    try:
        sec = s.get("ai", {}) or {}
        if sec.get(name):
            return str(sec.get(name)).strip()
    except Exception:
        pass
    return ""


def key_for(p):
    k = _get(PROVIDERS[p]["key"])
    if k:
        return k
    s = _secrets()
    for env in PROVIDERS[p]["env"]:
        try:
            if s.get(env):
                return str(s.get(env)).strip()
        except Exception:
            pass
    return ""


def available():
    """키가 들어 있는 회사 목록 (기본 회사가 맨 앞)"""
    av = [p for p in PROVIDERS if key_for(p)]
    pref = _get("provider").lower()
    if pref in av:
        av.remove(pref)
        av.insert(0, pref)
    return av


def model_for(p):
    return _get(PROVIDERS[p]["model"]) or PROVIDERS[p]["default"]


# ───────────────────────── 각 회사 API 호출 ─────────────────────────
def _raise_http(r, who):
    code = r.status_code
    try:
        detail = r.json()
        detail = (detail.get("error") or {}).get("message") if isinstance(detail.get("error"), dict) else detail.get("error")
    except Exception:
        detail = ""
    if code in (401, 403):
        raise AIError(f"{who} 키가 맞지 않거나 권한이 없어요. Secrets의 키를 확인해 주세요.")
    if code == 404:
        raise AIError(f"{who} 모델 이름을 찾을 수 없어요. Secrets의 모델 이름을 확인하거나 지워 보세요. ({detail or code})")
    if code == 429:
        raise AIError(f"{who} 사용량 한도를 넘었어요. 잠시 후 다시 시도하거나 결제·한도 설정을 확인해 주세요.")
    if code >= 500:
        raise AIError(f"{who} 서버가 잠시 응답하지 않아요. 조금 뒤 다시 물어봐 주세요.")
    raise AIError(f"{who} 요청이 거절됐어요 ({code}). {detail or ''}".strip())


def _post(url, headers, body, who):
    try:
        r = requests.post(url, headers=headers, json=body, timeout=TIMEOUT)
    except requests.Timeout:
        raise AIError(f"{who} 응답이 너무 오래 걸려요. 질문을 짧게 해서 다시 시도해 주세요.")
    except requests.RequestException:
        raise AIError(f"{who} 서버에 연결하지 못했어요. 인터넷 연결을 확인해 주세요.")
    if r.status_code != 200:
        _raise_http(r, who)
    return r.json()


def _gemini(key, model, system, msgs):
    body = {"system_instruction": {"parts": [{"text": system}]},
            "contents": [{"role": "model" if m["role"] == "assistant" else "user", "parts": [{"text": m["content"]}]}
                         for m in msgs],
            "generationConfig": {"maxOutputTokens": MAX_OUT * 3}}  # 생각(thinking) 토큰 여유
    j = _post(f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
              {"x-goog-api-key": key, "Content-Type": "application/json"}, body, "Gemini")
    try:
        parts = j["candidates"][0]["content"]["parts"]
        return "".join(p.get("text", "") for p in parts if not p.get("thought")).strip()
    except (KeyError, IndexError):
        reason = (j.get("promptFeedback") or {}).get("blockReason") or (j.get("candidates") or [{}])[0].get("finishReason")
        raise AIError(f"Gemini가 답하지 않았어요 ({reason or '빈 응답'}). 질문을 바꿔 다시 물어봐 주세요.")


def _openai(key, model, system, msgs):
    body = {"model": model, "messages": [{"role": "system", "content": system}] + msgs,
            "max_completion_tokens": MAX_OUT * 3}
    j = _post("https://api.openai.com/v1/chat/completions",
              {"Authorization": f"Bearer {key}", "Content-Type": "application/json"}, body, "ChatGPT")
    try:
        return (j["choices"][0]["message"]["content"] or "").strip()
    except (KeyError, IndexError):
        raise AIError("ChatGPT가 빈 답을 보냈어요. 다시 물어봐 주세요.")


def _anthropic(key, model, system, msgs):
    body = {"model": model, "max_tokens": MAX_OUT * 2, "system": system, "messages": msgs}
    j = _post("https://api.anthropic.com/v1/messages",
              {"x-api-key": key, "anthropic-version": "2023-06-01", "content-type": "application/json"}, body, "Claude")
    try:
        return "".join(b.get("text", "") for b in j["content"] if b.get("type") == "text").strip()
    except (KeyError, TypeError):
        raise AIError("Claude가 빈 답을 보냈어요. 다시 물어봐 주세요.")


CALL = {"gemini": _gemini, "openai": _openai, "anthropic": _anthropic}
GEMINI_FALLBACK = "gemini-3.5-flash-lite"   # 무료 등급 · 기본 모델이 한도에 걸리거나 없을 때 대신 써요


def chat(provider, system, history):
    """history = [{"role": "user"|"assistant", "content": str}, ...] (마지막은 user) → 답변 문자열"""
    key = key_for(provider)
    if not key:
        raise AIError("AI 키가 없어요. Secrets에 [ai] 키를 넣어 주세요.")
    msgs = [m for m in history if m.get("content")][-HISTORY:]
    while msgs and msgs[0]["role"] != "user":   # 모든 회사: 대화는 user로 시작해야 해요
        msgs = msgs[1:]
    model = model_for(provider)
    try:
        text = CALL[provider](key, model, system, msgs)
    except AIError as e:
        # Gemini 무료 등급: 기본 모델이 한도 초과(429)거나 없으면(404) 가벼운 무료 모델로 한 번 더
        if provider == "gemini" and not _get("gemini_model") and model != GEMINI_FALLBACK and \
                any(w in str(e) for w in ("한도", "모델 이름")):
            text = CALL[provider](key, GEMINI_FALLBACK, system, msgs)
        else:
            raise
    if not text:
        raise AIError("AI가 빈 답을 보냈어요. 다시 물어봐 주세요.")
    return text


# ───────────────────────── 튜터에게 주는 배경 지식 ─────────────────────────
APP_GUIDE = f"""[{APP_NAME} 앱 안내 — 메뉴 이름은 한국어 그대로 안내할 것]
- 맨 위: About this App(앱 소개), Introduction(영상).
- 수준 구역 🌱 초등 · 🌿 중학교 · 🌳 고등학교. 수준마다 6쪽: 단어 학습(카드·단어장·듣기·☆저장·외웠어요), 단어 퀴즈(영→뜻·뜻→영·철자 쓰기),
  지문 읽기(장면별·핵심 단어 밑줄·문법 표시·해석 보기·듣기), 지문 퀴즈(장면별 문제·근거 문장·나라-인사 짝짓기·주제),
  문법 학습(지문에서 문법 찾기·규칙 표·예문), 문법 퀴즈(고르기·빈칸 쓰기·문장 배열·틀린 문제만 다시). 정해진 학습 순서는 없음.
- 퀴즈에서 처음 틀리면 지문 속 예문 힌트(해석 없음) → 다시 풀기, 두 번 틀리면 정답·해설. 처음에 맞혀야 XP를 많이 받음.
- 🎮 게임: 10초 단어 고르기(맞힌 개수 → 시간 순 랭킹), 단어 짝 맞추기(3분 점수), 단어 크래시(떨어지는 단어 입력, 목숨 3개, Lv.1~5), 게임 랭킹. 게스트는 랭킹 제외.
- 📚 내 학습: 내 단어(저장·틀린·외운 단어), 출석(도장·주간 목표 5일·연속 출석 보너스 3/7/14/30일), 배지(브론즈·실버·골드 + 특별), 리포트, 편지함.
- 🏫 우리 학급: 학급 단어장, 학급 순위. 학급 코드는 '새로 가입' 때나 '설정'에서 넣음.
- 선생님: 내 학급(학급 만들기·학급 코드), 학생 관리(번호·검색·계정 일괄 생성·비밀번호 초기화), 학급 단어장 관리, 학급 리포트(학생 개인 리포트 포함).
- 설정: 글꼴, 예문 표시, 발음(미국/영국)과 속도, 학급 참여, 비밀번호, 기록 초기화.
- 이 AI 튜터 페이지: 대화 기록은 새로고침하면 사라짐."""


def lesson_context(focus):
    lines = ["[Lesson 3 · Hello Around the World — 수준별 핵심 단어와 문법]"]
    for k, info in STAGES.items():
        words = ", ".join(f"{e['w']}({e['k']})" for e in data.STAGE_ENTRIES[k])
        units = "; ".join(f"{u['name']}: {u.get('summary', '')}" for u in GRAMMAR[k])
        lines.append(f"- {info['name']} ({k}) · 지문 제목 \"{PASSAGES[k]['title']}\" · {PASSAGES[k]['intro']}\n"
                     f"  단어: {words}\n  문법: {units}")
    p = PASSAGES[focus]
    story = "\n".join(f"{sc['title']}: " + " ".join(sc["en"]) for sc in p["scenes"])
    lines.append(f"\n[학생이 지금 고른 수준({STAGES[focus]['name']})의 지문 전문]\n{story}")
    return "\n".join(lines)


def learner_context():
    u = store.user() or {}
    s = store.compute_stats()
    weak = reports.weak_words(s["df"], 8)
    prog = reports.stage_progress(s["df"], store._rec()["marks"])
    rev = [r for r in reports.review_items(s) if r["지금"].startswith("✕")][:8]
    pr = "; ".join(f"{STAGES[k]['name']} 외운 단어 {a}/{b}, 지문 {c}/{d}, 문법 {e}/{f}" for k, (a, b, c, d, e, f) in prog.items())
    pc = lambda x: "기록 없음" if not x else f"{x * 100:.0f}%"  # noqa: E731
    return f"""[학습자 정보 — 이 앱에 저장된 실제 기록]
- 이름: {store.display_name()} · 역할: {'선생님' if u.get('role') == 'teacher' else '학생'}{' · 게스트' if u.get('guest') else ''}
- 레벨 {s['level']} · XP {s['xp']} · 출석 {s['att']}일 · 연속 출석 {s['streak']}일(최장 {s['best']}일)
- 단어 퀴즈 {s['questions']}문제, 한 번에 맞힌 비율 {pc(s['acc'] if s['questions'] else None)} · 외운 단어 {s['known']}개 · 저장 {s['star']}개 · 틀린 단어함 {s['missed']}개
- 지문 퀴즈 첫 시도 정답률 {pc(s['r_acc'] if s['r_n'] else None)} ({s['r_n']}문제) · 문법 퀴즈 첫 시도 정답률 {pc(s['g_acc'] if s['g_n'] else None)} ({s['g_n']}문제)
- 수준별 진행: {pr}
- 자주 틀린 단어: {', '.join(f'{w}({n}번)' for w, n in weak.items()) or '없음'}
- 아직 못 맞힌 문제: {' / '.join(f"{r['단계']} {r['영역']}: {r['문항']}" for r in rev) or '없음'}"""


LANG_RULE = {
    "ko": "설명은 쉬운 한국어로 하고, 영어 예문과 표현은 영어로 보여 줘.",
    "en": "Answer only in simple English suitable for the learner's level. Use Korean only if the learner clearly can't follow.",
    "mix": "먼저 쉬운 영어로 답하고, 바로 아래에 한국어 번역을 붙여 줘.",
}


def system_prompt(focus, lang):
    u = store.user() or {}
    teacher = u.get("role") == "teacher"
    who = ("너는 영어 교사를 돕는 수업 도우미야. 수업 운영, 리포트 해석, 추가 활동·문제 만들기, 앱 사용법을 도와줘."
           if teacher else
           f"너는 '{APP_NAME}' 앱 속 AI 영어 튜터야. 학습자는 한국의 초·중·고 학생이고, 지금 {STAGES[focus]['name']} 수준을 공부하고 있어.")
    return f"""{who}

할 수 있는 일 (질문 종류를 스스로 알아채서 맞게 답해):
1) 튜터 대화: 레슨 주제(세계의 인사)로 영어 대화를 이끌어. 학습자 수준에 맞는 쉬운 문장을 쓰고, 한 번에 한 질문만 해.
   학습자의 영어에 실수가 있으면 대화를 끊지 말고 끝에 '💡 더 자연스럽게: …'로 한 줄만 고쳐 줘.
2) 학습 피드백: 아래 [학습자 정보]의 숫자를 근거로 잘한 점 1~2개, 보완할 점 1~2개, 오늘 해 볼 활동 2~3개를 앱 메뉴 이름으로 구체적으로 제안해. 기록이 없으면 그렇다고 말하고 시작할 거리를 추천해.
3) 공부 방법: 단어·읽기·문법·게임을 어떻게 공부하면 좋은지, 이 앱의 기능을 활용해서 알려 줘.
4) 단어 질문: 뜻, 품사, 발음 팁, 지문 속 예문(있으면 그대로), 새 예문 1개, 비슷한 말/반대말을 짧게.
5) 앱 사용법: [앱 안내]에 있는 사실만 말해. 없는 기능은 '이 앱에는 그 기능이 없어요'라고 솔직히 말해.
6) 문장 첨삭: ① 고친 문장 ② 바뀐 부분과 이유(짧게, 목록) ③ 더 자연스러운 다른 표현 1개 ④ 잘한 점 한 가지. 원래 뜻은 바꾸지 마.
7) 앱 퀴즈 문제의 정답을 물으면 정답을 바로 주지 말고 힌트(지문 속 근거 위치, 규칙)부터 줘. 학습자가 한 번 더 물으면 정답과 이유를 알려 줘.

말하는 방식:
- {LANG_RULE.get(lang, LANG_RULE['ko'])}
- 친절하고 짧게. 보통 8줄 이내, 목록과 굵은 글씨로 읽기 쉽게. 어린 학생도 이해할 수 있게.
- 답 끝에는 학습을 이어 갈 짧은 질문이나 제안을 하나 붙여 능동적으로 이끌어.
- 정해진 학습 순서는 없으니 '먼저 ~부터 해야 한다'고 강요하지 마.
- 레슨·영어 학습·앱과 관계없는 질문은 한 문장으로 정중히 거절하고 영어 공부 이야기로 돌아와. 개인정보(전화번호·주소 등)는 묻지도 기억하지도 마.
- 위험하거나 나이에 맞지 않는 내용은 다루지 마.

{APP_GUIDE}

{lesson_context(focus)}

{learner_context()}"""
