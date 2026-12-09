"""HELLO WORLD — Lesson 3 'Hello Around the World' 영어 학습 앱 (Streamlit 멀티페이지 · Supabase)

  · 🌍 앱 소개 (맨 위)
  · 수준별 구역 🌱 초등 · 🌿 중학교 · 🌳 고등학교 — 구역마다 하위 페이지 6쪽
      🃏 단어 학습 · ✏️ 단어 퀴즈 · 📖 지문 읽기 · 🔎 지문 퀴즈 · 📐 문법 학습 · ✅ 문법 퀴즈  (정해진 순서 없음)
  · 🎮 게임: ⏱️ 10초 단어 고르기 · 🔗 단어 짝 맞추기 · ☄️ 단어 크래시 · 🏆 게임 랭킹 (가입한 플레이어끼리 랭킹전)
  · 내 학습: ⭐ 내 단어 · 📅 출석 · 🏅 배지 · 📊 리포트 · 💌 편지함
  · 우리 학급: 📚 학급 단어장 · 🥇 학급 순위   /   선생님: 내 학급 · 학생 관리 · 학급 단어장 관리 · 학급 리포트

실행:  streamlit run app.py      (준비 방법은 README.md)
"""
from pathlib import Path

import streamlit as st

from core import auth, badges, classroom, store, ui
from core.config import APP_NAME, STAGES
from core.stage import LEVEL_ICON, PART_ICON, PARTS, path

ss = st.session_state
ICON = Path(__file__).resolve().parent / "assets" / "mascot.png"

st.set_page_config(page_title=f"{APP_NAME} · Lesson 3", page_icon=str(ICON), layout="centered")
ui.init_state()
if ss.get("w_font") in ui.FONTS:  # 설정에서 바꾼 글꼴을 바로 반영
    ss.font = ss.w_font
ui.apply_style()


def page(file, title, icon, default=False):
    return st.Page(f"app_pages/{file}", title=title, icon=icon, default=default)


user = auth.current_user()

if not user:
    nav = st.navigation([page("login.py", "로그인", "🔑", default=True)], position="hidden")
else:
    teacher, guest = user["role"] == "teacher", user.get("guest")
    # 처음 화면: 선생님은 '내 학급', 학생은 자기 학급 수준의 '단어 학습'
    first_stage = next((c.get("stage") for c in classroom.my_classes() if c.get("stage") in STAGES), "elementary")
    sections = [(None, [page("about.py", "About this App", "💻"), page("intro.py", "Introduction", "🎬")])]
    if teacher:
        sections.append(("👩‍🏫 선생님", [page("teacher_classes.py", "내 학급", "🏫", default=True),
                                       page("teacher_students.py", "학생 관리", "👥"),
                                       page("teacher_lists.py", "학급 단어장 관리", "🗂️"),
                                       page("teacher_reports.py", "학급 리포트", "📈")]))
    for key, info in STAGES.items():
        sections.append((f"{LEVEL_ICON[key]} {info['name']}", [
            st.Page(path(key, part), title=name, icon=PART_ICON[part],
                    default=(not teacher and key == first_stage and part == "words"))
            for part, name in PARTS]))
    sections.append(("🎮 게임", [page("game_quick.py", "10초 단어 고르기", "⏱️"),
                                page("game_match.py", "단어 짝 맞추기", "🔗"),
                                page("game_crash.py", "단어 크래시", "☄️"),
                                page("game_rank.py", "게임 랭킹", "🏆")]))
    sections.append(("🌟 Bonus", [page("world_greetings.py", "Greetings Map", "🗺️")]))
    unread = store.mail_unread()
    sections.append(("📚 내 학습", [page("ai_tutor.py", "AI 튜터", "🤖"), page("my_words.py", "내 단어", "⭐"), page("attendance.py", "출석", "📅"),
                                  page("badges.py", "배지", "🏅"), page("report.py", "리포트", "📊"),
                                  page("mail.py", f"편지함 ({unread})" if unread else "편지함", "💌")]))
    if not guest:
        sections.append(("🏫 우리 학급", [page("class_lists.py", "학급 단어장", "📒"),
                                       page("class_rank.py", "학급 순위", "🥇")]))
    sections.append(("⚙️ 설정", [page("settings.py", "설정", "⚙️")]))
    # 메뉴는 사이드바에 직접 그려요 (기본 메뉴는 페이지가 많으면 '더 보기'로 접혀서 중학교·고등학교가 숨어요)
    nav = st.navigation([p for _, pages in sections for p in pages], position="hidden")
    for msg in badges.check_new(store.compute_stats()):
        store.flash(msg)
    ui.sidebar(user, sections)
    ui.render_hud()
    ui.show_flash()

nav.run()
