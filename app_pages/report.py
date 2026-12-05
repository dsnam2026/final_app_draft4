"""리포트 — 정답률 · 최근 14일 학습량 · 수준별 진행도 · 자주 틀리는 단어 · 내려받기"""
import streamlit as st

from core import auth, classroom, reports, store, ui

ui.guard()
reg = {} if auth.is_guest() else classroom.registry()
reports.render_report(store.compute_stats(), store._rec()["marks"], store.display_name(), "me", reg)
