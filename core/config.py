"""앱 전체 설정 — 이 파일의 값만 바꿔도 앱을 손볼 수 있어요."""
from datetime import timedelta, timezone

APP_NAME = "HELLO WORLD"

# 📌 3~5분 영상 투어 링크 (YouTube 등). 넣으면 사이드바와 로그인 화면에 버튼이 생겨요.
VIDEO_URL = ""

KST = timezone(timedelta(hours=9))
SIZES = [5, 10, 15, 20]

# 단계별 페이지 (Lesson 3 · Hello Around the World) — 단계마다 단어 · 지문 · 문법이 달라요
STAGES = {
    "elementary": dict(name="초등", grammar="3인칭 단수 · 의문문(what, how)"),
    "middle": dict(name="중학교", grammar="현재완료 · 수동태"),
    "high": dict(name="고등학교", grammar="관계대명사 · 분사구문"),
}

# 게임 규칙: 행동별 XP / 레벨당 필요 XP
#   단어 퀴즈: first(한 번에) · hint(힌트 후) · 지문 확인 문제 / 문법 연습: 한 번에 맞히면 5, 다시 풀어 맞히면 2
XP = dict(first=10, hint=5, reveal=0, wrong=0, known=3, attend=20, perfect=20,
          read=5, read_retry=2, gram=5, gram_retry=2, unit_clear=20, scene=2, learn=5, game=5)
XP_PER_LEVEL = 100

# 출석: 연속 출석 보너스 XP (연속 일수: 보너스) · 한 주 목표 출석일
STREAK_BONUS = {3: 10, 7: 30, 14: 50, 30: 100}
WEEK_GOAL = 5
