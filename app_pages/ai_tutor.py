"""🤖 AI 튜터 — 레슨·학습·앱에 관한 무엇이든: 튜터 대화 · 학습 피드백 · 공부 방법 · 단어 질문 · 앱 사용법 · 문장 첨삭

ChatGPT · Gemini · Claude 중 Secrets에 키가 있는 모델을 써요 (core/ai.py 참고).
튜터는 이 학생의 실제 학습 기록(정답률 · 자주 틀린 단어 · 못 맞힌 문제)과 레슨 내용(단어 · 문법 · 지문)을 알고 답해요.
"""
from pathlib import Path

import streamlit as st

import html

from core import ai, classroom, store, ui
from core.config import STAGES
from core.stage import LEVEL_ICON

ss = st.session_state
u = ui.guard()
AVATAR = str(Path(__file__).resolve().parent.parent / "assets" / "mascot.png")
LIMIT = 15 if u.get("guest") else 60          # 한 번 접속(세션)에서 보낼 수 있는 질문 수 — 비용 보호용
LANGS = {"ko": "한국어 설명 + 영어 예문", "mix": "영어 + 한국어 번역", "en": "영어로만"}

ss.setdefault("ai_msgs", [])
ss.setdefault("ai_used", 0)

ui.hero("AI TUTOR", "🤖 AI 튜터",
        "단어 뜻, 문장 첨삭, 공부 방법, 내 학습 피드백, 앱 사용법, 영어 대화까지 무엇이든 물어보세요. "
        "튜터는 Lesson 3 내용과 내 학습 기록을 알고 있어요.", "cheer")

providers = ai.available()
if not providers:
    st.info("AI 튜터가 아직 꺼져 있어요. 관리자가 Streamlit Cloud의 **Settings → Secrets**에 "
            "Gemini · ChatGPT · Claude 중 하나의 API 키를 넣으면 켜져요.")
    st.code('[ai]\ngemini_key = "여기에 Google AI Studio 키"\n# openai_key = "sk-..."\n# anthropic_key = "sk-ant-..."',
            language="toml")
    st.stop()

# ── 튜터 설정
first_stage = next((c.get("stage") for c in classroom.my_classes() if c.get("stage") in STAGES), "elementary")
ss.setdefault("ai_focus", first_stage)
with st.expander("⚙️ 튜터 설정", expanded=False):
    c1, c2 = st.columns(2)
    focus = c1.selectbox("공부하는 수준", list(STAGES), key="ai_focus",
                         format_func=lambda k: f"{LEVEL_ICON[k]} {STAGES[k]['name']}")
    lang = c2.selectbox("답변 언어", list(LANGS), key="ai_lang", format_func=LANGS.get)
    if len(providers) > 1:
        st.selectbox("AI 모델", providers, key="ai_provider",
                     format_func=lambda p: f"{ai.PROVIDERS[p]['name']} · {ai.model_for(p)}")
focus = ss.get("ai_focus", first_stage)
lang = ss.get("ai_lang", "ko")
provider = ss.get("ai_provider") if ss.get("ai_provider") in providers else providers[0]

# ── 빠른 질문 (누르면 바로 튜터에게 보내요)
QUICK = [
    ("📊 내 학습 피드백", "지금까지 내 학습 기록을 보고 잘한 점, 보완할 점, 오늘 해 볼 활동을 알려 줘."),
    ("✍️ 문장 첨삭", "내가 쓴 영어 문장을 첨삭받고 싶어. 어떻게 보내면 되는지 알려 주고, 이 레슨 주제로 써 볼 만한 문장 주제도 하나 추천해 줘."),
    ("🔤 단어 질문", "내 수준의 핵심 단어 중에서 내가 자주 틀리거나 헷갈릴 만한 단어 하나를 골라 뜻과 예문으로 설명해 줘."),
    ("📚 공부 방법", "이 앱으로 이 레슨을 효과적으로 공부하는 방법을 알려 줘."),
    ("🗣️ 영어 대화 연습", "Let's practice English conversation about greetings around the world. Please start with an easy question for my level."),
    ("❓ 앱 사용법", "이 앱의 주요 기능과 메뉴를 간단히 소개해 줘."),
]
pending = None
cols = st.columns(3)
for i, (label, prompt) in enumerate(QUICK):
    if cols[i % 3].button(label, key=f"ai_q{i}", **ui.BTN):
        pending = prompt


# ── 대화
def bubble(role, text):
    with st.chat_message(role, avatar=AVATAR if role == "assistant" else "🧑‍🎓"):
        st.markdown(text)


if not ss.ai_msgs:
    bubble("assistant", f"안녕하세요, **{html.escape(store.display_name())}**님! 👋 "
                        f"저는 HELLO WORLD AI 튜터예요. 단어, 문장 첨삭, 공부 방법, 앱 사용법… 무엇이든 물어보세요. "
                        f"위 버튼을 눌러 시작해도 좋아요.")
for m in ss.ai_msgs:
    bubble(m["role"], m["content"])

typed = st.chat_input("무엇이든 물어보세요 (예: 'respect'는 무슨 뜻이야? / I has a friend from France. 고쳐 줘)",
                      disabled=ss.ai_used >= LIMIT, max_chars=1000)
question = typed or pending
if question:
    if ss.ai_used >= LIMIT:
        st.warning("이번 접속에서 질문할 수 있는 횟수를 다 썼어요. 새로고침 후 다시 이용해 주세요.")
    else:
        ss.ai_msgs.append({"role": "user", "content": question})
        bubble("user", question)
        with st.chat_message("assistant", avatar=AVATAR):
            with st.spinner("튜터가 생각하는 중…"):
                try:
                    answer = ai.chat(provider, ai.system_prompt(focus, lang), ss.ai_msgs)
                    ss.ai_used += 1
                except ai.AIError as e:
                    answer = None
                    st.error(str(e))
                except Exception as e:  # 예상하지 못한 오류도 화면이 멈추지 않게
                    answer = None
                    st.error(f"AI 튜터에 문제가 생겼어요 ({type(e).__name__}). 잠시 후 다시 시도해 주세요.")
            if answer:
                st.markdown(answer)
                ss.ai_msgs.append({"role": "assistant", "content": answer})
            else:
                ss.ai_msgs.pop()   # 실패한 질문은 기록에서 빼서 다시 보낼 수 있게

# ── 아래쪽 도구
st.divider()
c1, c2 = st.columns([1, 2])
if c1.button("🧹 대화 새로 시작", key="ai_clear", disabled=not ss.ai_msgs, **ui.BTN):
    ss.ai_msgs = []
    st.rerun()
c2.caption(f"{ai.PROVIDERS[provider]['name']} · {ai.model_for(provider)} · 남은 질문 {max(0, LIMIT - ss.ai_used)}회  \n"
           "AI 답변은 틀릴 수 있어요. 이름·전화번호 같은 개인정보는 쓰지 마세요. 대화는 새로고침하면 사라져요.")
