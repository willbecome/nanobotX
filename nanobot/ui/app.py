"""
Main entry point for NanoBot UI.
"""

import streamlit as st
import sys
import os
from pathlib import Path

# Add current dir to path to allow absolute imports if needed
sys.path.append(str(Path(__file__).parent.parent.parent))

from nanobot.ui.utils import get_running_processes, kill_process, start_process, render_sidebar, translate

def render_ui():
    """Thực hiện render giao diện Streamlit."""
    st.set_page_config(
        page_title="NanoBot Dashboard",
        page_icon="🐈",
        layout="wide",
        initial_sidebar_state="expanded"
    )

    # Render shared sidebar
    render_sidebar()

    # Main Content
    st.title(translate("welcome"))

    # Top Bar Status
    procs = get_running_processes()
    is_gateway_running = procs.get("gateway") is not None
    is_agent_running = procs.get("agent") is not None

    col1, col2, col3 = st.columns(3)

    with col1:
        status_text = translate("running") if is_gateway_running else translate("stopped")
        st.metric(translate("gateway_status"), status_text)
        if is_gateway_running:
            if st.button(translate("stop") + " Gateway", key="stop_gw_main"):
                kill_process("gateway")
                st.rerun()
        else:
            if st.button(translate("start") + " Gateway", key="start_gw_main", type="primary"):
                start_process(["nanobot", "gateway"])
                st.rerun()

    with col2:
        status_text = translate("running") if is_agent_running else translate("stopped")
        st.metric(translate("agent_status"), status_text)
        if is_agent_running:
            if st.button(translate("stop") + " Agent", key="stop_agent_main"):
                kill_process("agent")
                st.rerun()
        else:
            if st.button(translate("start") + " Agent", key="start_agent_main", type="primary"):
                start_process(["nanobot", "agent"])
                st.rerun()

    with col3:
        st.metric(translate("system_load"), translate("normal"))
        if st.button(translate("refresh")):
            st.rerun()

    st.divider()

    # Quick Guide
    st.markdown(f"### {translate('quick_guide')}")
    st.markdown(f"1. **{translate('setup_wizard')}**: {translate('guide_setup', 'Nếu đây là lần đầu, hãy dùng Wizard để thiết lập nhanh.')}")
    st.markdown(f"2. **{translate('configuration')}**: {translate('guide_config', 'Thay đổi API Key, Models, hoặc bật các kênh chat.')}")
    st.markdown(f"3. **{translate('dashboard')}**: {translate('guide_dashboard', 'Xem trạng thái thời gian thực và log của bot.')}")
    st.markdown(f"4. **{translate('advanced')}**: {translate('guide_advanced', 'Tùy chỉnh sâu hơn file JSON hoặc export cấu hình.')}")

    if not is_gateway_running and not is_agent_running:
        st.warning(translate("warn_stopped", "⚠️ Cả Gateway và Agent đều đang dừng. Hãy bắt đầu chúng để bot hoạt động."))

def main():
    """Entry point cho script nanobot-ui."""
    import streamlit.web.cli as stcli

    if os.environ.get("STREAMLIT_RUNNING") == "true":
        render_ui()
    else:
        # Khởi chạy streamlit
        os.environ["STREAMLIT_RUNNING"] = "true"
        sys.argv = [
            "streamlit",
            "run",
            __file__,
            "--server.port=8501",
            "--server.address=0.0.0.0",
        ]
        sys.exit(stcli.main())

if __name__ == "__main__":
    try:
        from streamlit.runtime.scriptrunner import get_script_run_ctx
        if get_script_run_ctx():
            render_ui()
        else:
            main()
    except ImportError:
        main()
