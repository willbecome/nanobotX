"""Advanced tools page for NanoBot UI."""

import streamlit as st
import json
import os
from pathlib import Path
from nanobot.ui.utils import get_config_path, load_config, save_config, render_sidebar, translate

def render_advanced():
    st.set_page_config(page_title=translate("advanced"), page_icon="🔧", layout="wide")
    render_sidebar()

    st.title(f"🔧 {translate('advanced')}")

    config = load_config()

    tabs = st.tabs([
        translate("raw_editor"),
        translate("import_export"),
        translate("system"),
        translate("ui_settings")
    ])

    with tabs[0]: # Raw Editor
        st.header(translate("direct_editor"))

        col1, col2 = st.columns([3, 1])
        with col2:
            st.subheader(translate("presets"))
            if st.button("Reset to minimal"):
                config = {"agents": {"defaults": {"model": "openrouter/auto"}}}
                st.rerun()
            if st.button("Telegram + OpenRouter"):
                config = {
                    "providers": {"openrouter": {"apiKey": "YOUR_KEY"}},
                    "agents": {"defaults": {"model": "openrouter/auto"}},
                    "channels": {"telegram": {"enabled": True, "token": "YOUR_TOKEN"}}
                }
                st.rerun()
            if st.button("Local Ollama/vLLM"):
                config = {
                    "providers": {"custom": {"apiBase": "http://localhost:11434/v1", "apiKey": "ollama"}},
                    "agents": {"defaults": {"model": "custom/llama3"}}
                }
                st.rerun()

        with col1:
            raw_json = st.text_area("config.json", value=json.dumps(config, indent=2), height=500)
            if st.button(translate("format_validate")):
                try:
                    config = json.loads(raw_json)
                    st.success(translate("valid_json"))
                    st.rerun()
                except Exception as e:
                    st.error(f"Error: {e}")

            if st.button(translate("save"), type="primary"):
                try:
                    new_cfg = json.loads(raw_json)
                    save_config(new_cfg)
                    st.success(translate("saved"))
                except: st.error(translate("invalid_json"))

    with tabs[1]: # Import/Export
        st.header(translate("import_export"))
        col1, col2 = st.columns(2)
        with col1:
            st.subheader("Export")
            st.download_button(translate("export_config"), data=json.dumps(config, indent=2), file_name="nanobot_config.json", mime="application/json")
        with col2:
            st.subheader("Import")
            uploaded = st.file_uploader(translate("import_config"), type="json")
            if uploaded:
                try:
                    imported = json.load(uploaded)
                    if st.button(translate("save")):
                        save_config(imported)
                        st.success(translate("saved"))
                        st.rerun()
                except: st.error(translate("invalid_json"))

    with tabs[2]: # System
        st.header(translate("system"))
        if st.button(translate("clear_logs")):
            log_dir = Path.home() / ".nanobot" / "logs"
            if log_dir.exists():
                import shutil
                shutil.rmtree(log_dir)
                log_dir.mkdir(parents=True, exist_ok=True)
                st.success(translate("logs_cleared"))

        st.divider()
        st.subheader(translate("danger_zone"))
        if st.button(translate("reset_config"), type="secondary"):
            st.warning(translate("reset_confirm"))
            if st.button("YES, RESET EVERYTHING"):
                save_config({})
                st.rerun()

    with tabs[3]: # UI
        st.header(translate("ui_settings"))
        st.info("Theme is forced to Dark in .streamlit/config.toml")

        # Architecture diagram if available
        st.markdown("### Architecture")
        st.code("""
[User] <-> [Channel: Telegram/Discord]
                ^
                |
        [NanoBot Gateway] <-> [MCP Tools]
                ^
                |
        [NanoBot Agent] <-> [LLM: OpenRouter/DeepSeek]
        """, language="text")

if __name__ == "__main__":
    render_advanced()
