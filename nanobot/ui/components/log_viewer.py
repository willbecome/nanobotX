"""Log viewer component for NanoBot UI."""

import streamlit as st
import os
from pathlib import Path
from nanobot.ui.utils import translate

def render_log_viewer(log_path: str = None, height: int = 400):
    """Hiển thị trình xem log."""

    st.subheader(f"📝 {translate('live_logs')}")

    if log_path is None:
        log_dir = Path.home() / ".nanobot" / "logs"
        if log_dir.exists():
            log_files = sorted(list(log_dir.glob("*.log")), key=os.path.getmtime, reverse=True)
            if log_files:
                log_path = str(log_files[0])

    if not log_path or not os.path.exists(log_path):
        st.info(translate("no_logs_found", "Chưa tìm thấy file log."))
        return

    # Filter
    col1, col2 = st.columns([1, 1])
    with col1:
        log_level = st.selectbox(translate("filter_level", "Lọc mức độ"), ["ALL", "INFO", "ERROR", "DEBUG", "WARNING"])

    try:
        with open(log_path, "r", encoding="utf-8") as f:
            lines = f.readlines()[-200:] # Show more lines

            if log_level != "ALL":
                lines = [line for line in lines if log_level in line]

            log_text = "".join(lines)

            st.code(log_text, language="text")

    except Exception as e:
        st.error(f"Error reading log: {e}")

    if st.button(translate("refresh")):
        st.rerun()
