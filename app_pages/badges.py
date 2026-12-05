"""🏅 배지 — 등급 배지(브론즈 · 실버 · 골드)와 특별 배지, 다음 등급까지 남은 양"""
import streamlit as st

from core import badges, store, ui

ui.guard()
s = store.compute_stats()
got, total, gold = badges.summary(s)
ui.hero("BADGES", f"🏅 배지 {got} / {total}",
        f"골드 {gold}개 · 배지마다 브론즈 → 실버 → 골드 3등급이 있어요. 카드에 마우스를 올리면 조건이 보여요.",
        "cheer" if got else "idle")
st.markdown(ui.px_bar(got / total * 100, f"배지 모으기 {got} / {total}", "var(--grn)"), unsafe_allow_html=True)
show = st.radio("보기", ["전체", "모은 배지", "아직 못 모은 배지"], horizontal=True, key="bdg_view",
                label_visibility="collapsed")
st.markdown("#### 🥇 등급 배지")
evals = badges.evaluate(s)
pick = {"전체": lambda b: True, "모은 배지": lambda b: b["tier"] >= 0, "아직 못 모은 배지": lambda b: b["tier"] < 0}[show]
fam = [b for b in evals if not b["special"] and pick(b)]
spc = [b for b in evals if b["special"] and pick(b)]
st.markdown("<div class='bdgs'>" + "".join(badges.card_html(b) for b in fam) + "</div>" if fam
            else "<small>해당하는 배지가 없어요.</small>", unsafe_allow_html=True)
st.markdown("#### ✨ 특별 배지")
st.markdown("<div class='bdgs'>" + "".join(badges.card_html(b) for b in spc) + "</div>" if spc
            else "<small>해당하는 배지가 없어요.</small>", unsafe_allow_html=True)
