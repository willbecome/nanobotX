"""Status card component for NanoBot UI."""

import streamlit as st
from nanobot.ui.utils import kill_process, start_process, translate

def render_status_card(name: str, pid: int = None):
    """Hiển thị thẻ trạng thái cho một service."""

    is_running = pid is not None
    status_text = translate("🟢 Đang chạy", "🟢 Running") if is_running else translate("🔴 Đang dừng", "🔴 Stopped")
    color = "green" if is_running else "red"

    with st.container(border=True):
        cols = st.columns([2, 1])
        with cols[0]:
            st.markdown(f"### {name.capitalize()}")
            st.markdown(f"{translate('Trạng thái', 'Status')}: :{color}[{status_text}]")
            if is_running:
                st.caption(f"PID: {pid}")

        with cols[1]:
            st.write("") # Padding
            if is_running:
                if st.button(f"{translate('Dừng', 'Stop')} {name}", key=f"stop_{name}", use_container_width=True):
                    kill_process(name)
                    st.rerun()
            else:
                if st.button(f"{translate('Bắt đầu', 'Start')} {name}", key=f"start_{name}", type="primary", use_container_width=True):
                    if name == "agent":
                        start_process(["nanobot", "agent"])
                    elif name == "gateway":
                        start_process(["nanobot", "gateway"])
                    st.rerun()
