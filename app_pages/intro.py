import streamlit as st


# =====================================
# YouTube 영상 링크
# =====================================

INTRO_VIDEO_URL = "https://youtu.be/J9jhl-U-K7U?si=MW-EBBiBK46xgZ-m"

OVERVIEW_VIDEO_URL = ""


# =====================================
# Introduction 제목
# =====================================

st.title("🎬 Introduction")

st.subheader("Lesson 3. Hello Around the World")

st.markdown(
    """
    Welcome to our English adventure!

    영어와 함께 세계 여러 나라로
    여행을 떠나 볼까요?
    """
)

st.divider()


# =====================================
# 첫 번째 영상
# =====================================

st.header("01. Refresh Time! 🌱")

st.caption("Warm-up Video · 약 10초")

st.write(
    "본격적인 영어 학습을 시작하기 전에 "
    "잠깐 몸과 마음을 깨워 봐요!"
)

if REFRESH_VIDEO_URL.strip():

    st.video(REFRESH_VIDEO_URL)

else:

    st.info("리프레쉬 영상이 준비 중입니다.")

st.divider()


# =====================================
# 두 번째 영상
# =====================================

st.header("02. Hello Around the World 🌍")

st.caption("Introduction Video · 약 3~5분")

st.write(
    "세계 여러 나라의 친구들은 "
    "어떻게 인사를 나눌까요?"
)

st.write(
    "영상을 보면서 다양한 나라의 "
    "인사 문화를 만나 보세요!"
)

if INTRO_VIDEO_URL.strip():

    st.video(INTRO_VIDEO_URL)

else:

    st.info("도입 영상이 준비 중입니다.")

st.divider()


# =====================================
# 영상 시청 후 생각해 보기
# =====================================

st.header("💭 Think About It!")

st.markdown(
    """
    - 우리나라에서는 어떻게 인사하나요?
    - 다른 나라에서는 어떻게 인사하나요?
    - 인사 방법이 서로 다른 이유는 무엇일까요?
    """
)

with st.expander("💡 Think in English!"):

    st.write(
        "How do people greet each other in Korea?"
    )

    st.write(
        "How do people say hello in other countries?"
    )

    st.write(
        "Why do people have different greetings?"
    )

st.divider()


# =====================================
# 학습 시작 안내
# =====================================

st.success(
    "🚀 Ready to learn? "
    "왼쪽 메뉴에서 자신의 학습 수준을 선택해 주세요!"
)

st.markdown(
    """
    ### Hello is different everywhere,
    ### but a smile is the same.

    인사 방법은 서로 다르지만,
    미소는 모두 같아요.
    """
)
# TODO: 앱 소개 및 사용법을 여기에 추가하세요.
