"""편지함 — 퀴즈나 카드를 한 판 끝내면 응원 편지가 도착해요"""
import html

import streamlit as st

from core import store, ui
from core.ui import BTN

ui.guard()
st.subheader("편지함")
mails = store.mail_rows()
if not mails:
    st.info("아직 편지가 없어요. 퀴즈나 카드를 한 판 끝내면 응원 편지가 도착해요.")
    st.stop()
for m in mails:
    paras = m["body"].split("\n\n")
    with st.expander(f"{'● ' if m['unread'] else ''}{m['subject']}  ·  {m['sender']}  ·  {m['day']}",
                     expanded=bool(m["unread"])):
        out = []
        for j, p in enumerate(paras):
            p = html.escape(p)
            out.append(f"<div class='big'>{p.replace(chr(10), '<br>')}</div>" if j == 2 else p.replace("\n", "<br>"))
        st.markdown("<div class='mailbody'>" + "<br><br>".join(out) + "</div>", unsafe_allow_html=True)
        if st.button("삭제", key=f"mdel{m['id']}", **BTN):
            store.mail_delete(m["id"])
            st.rerun()
store.mail_read_all()
if st.button("편지 모두 삭제", key="mail_clear"):
    store.mail_delete()
    st.rerun()
