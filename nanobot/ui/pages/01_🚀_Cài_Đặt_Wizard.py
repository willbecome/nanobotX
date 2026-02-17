"""Wizard setup page for NanoBot UI."""

import streamlit as st
import time
from nanobot.ui.utils import load_config, save_config, run_cli, render_sidebar, translate

def render_wizard():
    st.set_page_config(page_title=translate("setup_wizard"), page_icon="🚀", layout="wide")
    render_sidebar()

    st.title(f"🚀 {translate('setup_wizard')}")
    st.markdown(translate("welcome_msg"))

    if 'wizard_step' not in st.session_state:
        st.session_state.wizard_step = 1

    steps = [
        translate("env_check"),
        translate("choose_method"),
        translate("config_ai"),
        translate("select_channels"),
        translate("complete")
    ]

    st.progress(st.session_state.wizard_step / len(steps),
                text=f"{translate('step')} {st.session_state.wizard_step}: {steps[st.session_state.wizard_step-1]}")

    config = load_config()

    if st.session_state.wizard_step == 1:
        st.header(f"1️⃣ {translate('env_check')}")
        cols = st.columns(3)
        with cols[0]: st.success("Python 3.11+ ✅")
        with cols[1]: st.success("Pip ✅")
        with cols[2]: st.info("Docker (Optional)")
        if st.button(translate("next")):
            st.session_state.wizard_step = 2
            st.rerun()

    elif st.session_state.wizard_step == 2:
        st.header(f"2️⃣ {translate('choose_method')}")
        method = st.radio(
            translate("how_to_run"),
            ["Local (Pip)", "Docker Container", "Development (Editable)"]
        )
        col1, col2 = st.columns(2)
        with col1:
            if st.button(translate("back")):
                st.session_state.wizard_step = 1
                st.rerun()
        with col2:
            if st.button(translate("next")):
                st.session_state.wizard_step = 3
                st.rerun()

    elif st.session_state.wizard_step == 3:
        st.header(f"3️⃣ {translate('config_ai')}")
        preset = st.selectbox("Presets", ["OpenRouter (Recommended)", "OpenAI", "Anthropic", "Local (Ollama/vLLM)"])

        api_key = st.text_input("API Key", type="password")
        model = st.text_input(translate("default_model"), value="openrouter/auto" if "OpenRouter" in preset else "")

        if api_key:
            provider = preset.split(" ")[0].lower()
            if "providers" not in config: config["providers"] = {}
            config["providers"][provider] = {"apiKey": api_key}
            if "agents" not in config: config["agents"] = {"defaults": {}}
            config["agents"]["defaults"]["model"] = model

        col1, col2 = st.columns(2)
        with col1:
            if st.button(translate("back")):
                st.session_state.wizard_step = 2
                st.rerun()
        with col2:
            if st.button(translate("next")):
                save_config(config)
                st.session_state.wizard_step = 4
                st.rerun()

    elif st.session_state.wizard_step == 4:
        st.header(f"4️⃣ {translate('select_channels')}")

        preset_chan = st.radio("Channel Presets", ["Telegram Only", "Full Channels", "Custom"])

        channels = ["telegram", "discord", "whatsapp", "feishu", "slack", "email"]
        if preset_chan == "Telegram Only": selected = ["telegram"]
        elif preset_chan == "Full Channels": selected = channels
        else: selected = st.multiselect(translate("select_channels"), channels)

        if "channels" not in config: config["channels"] = {}
        for c in channels:
            config["channels"][c] = {"enabled": c in selected}

        col1, col2 = st.columns(2)
        with col1:
            if st.button(translate("back")):
                st.session_state.wizard_step = 3
                st.rerun()
        with col2:
            if st.button(translate("next")):
                save_config(config)
                st.session_state.wizard_step = 5
                st.rerun()

    elif st.session_state.wizard_step == 5:
        st.header(f"5️⃣ {translate('complete')}")
        st.balloons()
        st.success(translate("basic_setup_done"))

        if st.button(translate("finish_onboard")):
            with st.spinner("nanobot onboard..."):
                stdout, stderr, code = run_cli(["nanobot", "onboard"])
                if code == 0:
                    st.success(f"Success! Config: {run_cli(['nanobot', 'status'])[0]}")
                    time.sleep(3)
                    st.session_state.wizard_step = 1
                    st.switch_page("app.py")
                else:
                    st.error(f"Error: {stderr}")

if __name__ == "__main__":
    render_wizard()
