"""Dashboard page for NanoBot UI."""

import streamlit as st
import pandas as pd
import time
import os
from pathlib import Path
from nanobot.ui.utils import get_running_processes, get_system_metrics, load_config, render_sidebar, translate, run_cli
from nanobot.ui.components.status_card import render_status_card
from nanobot.ui.components.log_viewer import render_log_viewer

def render_dashboard():
    st.set_page_config(page_title=translate("dashboard"), page_icon="📊", layout="wide")
    render_sidebar()

    st.title(f"📊 {translate('dashboard')}")

    # Session state for metrics history
    if "metrics_history" not in st.session_state:
        st.session_state.metrics_history = pd.DataFrame(columns=["time", "CPU", "RAM"])

    # Auto-refresh control
    with st.sidebar:
        st.divider()
        auto_refresh = st.toggle(translate("refresh_2s"), value=True)
        if st.button(translate("refresh"), use_container_width=True):
            st.rerun()

    # System Metrics
    metrics = get_system_metrics()
    # Update history
    new_row = pd.DataFrame([{"time": time.time(), "CPU": metrics["cpu"], "RAM": metrics["ram"]}])
    st.session_state.metrics_history = pd.concat([st.session_state.metrics_history, new_row]).tail(60) # keep 60 samples

    col1, col2, col3, col4 = st.columns(4)
    with col1: st.metric(translate("cpu_usage"), f"{metrics['cpu']}%")
    with col2: st.metric(translate("ram_usage"), f"{metrics['ram']}%")
    with col3: st.metric(translate("disk_usage"), f"{metrics['disk']}%")
    with col4: st.metric(translate("messages_24h"), "1,284", delta="+12%")

    st.divider()

    # CLI & Channels Status Cards
    col_c1, col_c2 = st.columns(2)
    with col_c1:
        with st.expander("CLI Status", expanded=True):
            stdout, _, _ = run_cli(["nanobot", "status"])
            st.code(stdout if stdout else "N/A")
    with col_c2:
        with st.expander("Channels Status", expanded=True):
            stdout, _, _ = run_cli(["nanobot", "channels", "status"])
            st.code(stdout if stdout else "N/A")

    st.divider()

    # Service Status
    st.subheader(translate("status"))
    procs = get_running_processes()
    col_a, col_b, col_c = st.columns(3)
    with col_a: render_status_card("gateway", procs.get("gateway"))
    with col_b: render_status_card("agent", procs.get("agent"))
    with col_c: render_status_card("cron", procs.get("cron"))

    st.divider()

    # Resource Chart
    st.subheader(translate("metrics_history"))
    if not st.session_state.metrics_history.empty:
        chart_df = st.session_state.metrics_history.copy()
        chart_df["time"] = pd.to_datetime(chart_df["time"], unit='s')
        st.line_chart(chart_df.set_index("time"))

    st.divider()

    # Log Viewer - Tailing gateway.log
    log_path = Path.home() / ".nanobot" / "logs" / "gateway.log"
    render_log_viewer(str(log_path) if log_path.exists() else None)

    if auto_refresh:
        time.sleep(2)
        st.rerun()

if __name__ == "__main__":
    render_dashboard()
