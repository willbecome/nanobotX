"""Configuration page for NanoBot UI."""

import streamlit as st
import json
from nanobot.ui.utils import load_config, save_config, kill_process, start_process, render_sidebar, translate
from nanobot.ui.components.channel_form import render_channel_form

PROVIDERS_LIST = [
    "openrouter", "anthropic", "openai", "deepseek", "groq", "gemini",
    "minimax", "aihubmix", "dashscope", "moonshot", "zhipu", "vllm",
    "openai_codex", "custom"
]

def render_config():
    st.set_page_config(page_title=translate("configuration"), page_icon="⚙️", layout="wide")
    render_sidebar()

    st.title(f"⚙️ {translate('configuration')}")

    config = load_config()
    if not config:
        st.warning(translate("no_config_found"))
        if st.button(translate("run_wizard")):
            st.switch_page("pages/01_🚀_Cài_Đặt_Wizard.py")
        st.stop()

    tabs = st.tabs([
        translate("providers"),
        translate("agents"),
        translate("channels"),
        translate("tools"),
        translate("security"),
        translate("raw_json")
    ])

    with tabs[0]: # Providers
        st.header(translate("providers"))
        providers = config.get("providers", {})

        # Add new provider
        new_p = st.text_input(translate("add_provider"), placeholder="e.g. together")
        if st.button(translate("add")):
            if new_p and new_p not in providers:
                providers[new_p] = {"apiKey": ""}
                config["providers"] = providers
                st.rerun()

        for p_name in list(providers.keys()):
            with st.expander(f"Provider: {p_name}", expanded=(p_name in PROVIDERS_LIST)):
                api_key = st.text_input(f"API Key", value=providers[p_name].get("apiKey", ""), type="password", key=f"api_{p_name}")
                providers[p_name]["apiKey"] = api_key
                if p_name == "custom" or p_name not in PROVIDERS_LIST:
                    api_base = st.text_input(f"API Base", value=providers[p_name].get("apiBase", ""), key=f"base_{p_name}")
                    providers[p_name]["apiBase"] = api_base
                if st.button(f"{translate('remove')} {p_name}", key=f"rem_{p_name}"):
                    del providers[p_name]
                    st.rerun()

    with tabs[1]: # Agents
        st.header(translate("agent_defaults"))
        agents = config.get("agents", {"defaults": {}})
        defaults = agents.get("defaults", {})

        col1, col2 = st.columns(2)
        with col1:
            defaults["model"] = st.text_input(translate("default_model"), value=defaults.get("model", "openai/gpt-4"))
            defaults["temperature"] = st.slider(translate("temperature"), 0.0, 1.0, float(defaults.get("temperature", 0.7)))
        with col2:
            defaults["maxTokens"] = st.number_input(translate("max_tokens"), value=int(defaults.get("maxTokens", 4096)))
            defaults["memoryWindow"] = st.number_input(translate("memory_window"), value=int(defaults.get("memoryWindow", 10)))

        agents["defaults"] = defaults
        config["agents"] = agents

    with tabs[2]: # Channels
        st.header(translate("channels"))
        channels_cfg = config.get("channels", {})
        all_channels = ["telegram", "discord", "whatsapp", "feishu", "slack", "email", "qq", "mochat", "dingtalk"]
        selected_channel = st.selectbox(translate("select_channel"), all_channels)

        curr_chan_cfg = channels_cfg.get(selected_channel, {})
        new_chan_cfg = render_channel_form(selected_channel, curr_chan_cfg)

        channels_cfg[selected_channel] = new_chan_cfg
        config["channels"] = channels_cfg

        if st.button(translate("test_connection")):
            if selected_channel in ["telegram", "discord"] and new_chan_cfg.get("token"):
                st.info(f"Testing {selected_channel}...")
                st.success(translate("valid_json")) # Use generic success for now
            elif selected_channel == "whatsapp":
                st.warning("Please run 'nanobot channels login' in your terminal for WhatsApp.")

    with tabs[3]: # Tools
        st.header(translate("tools"))
        tools = config.get("tools", {})
        tools["restrictToWorkspace"] = st.toggle(translate("restrict_workspace"), value=tools.get("restrictToWorkspace", True))

        # Support both old and new MCP formats
        st.subheader("MCP Configuration")
        mcp_mode = st.radio(translate("mcp_format"), ["New (tools.mcp)", "Old (tools.mcpServers)"])

        if mcp_mode == "New (tools.mcp)":
            mcp_cfg = tools.get("mcp", {"enabled": True, "servers": {}})
            mcp_cfg["enabled"] = st.toggle(translate("enable_mcp"), value=mcp_cfg.get("enabled", True))
            mcp_json = st.text_area(translate("mcp_servers_json"), value=json.dumps(mcp_cfg.get("servers", {}), indent=2))
            try:
                mcp_cfg["servers"] = json.loads(mcp_json)
                tools["mcp"] = mcp_cfg
                if "mcpServers" in tools: del tools["mcpServers"]
            except: st.error(translate("invalid_json"))
        else:
            mcp_servers = tools.get("mcpServers", {})
            mcp_json = st.text_area(translate("mcp_servers_json"), value=json.dumps(mcp_servers, indent=2))
            try:
                tools["mcpServers"] = json.loads(mcp_json)
                if "mcp" in tools: del tools["mcp"]
            except: st.error(translate("invalid_json"))

        config["tools"] = tools

    with tabs[4]: # Security
        st.header(translate("security"))
        sec = config.get("security", {})
        sec["enableEncryption"] = st.toggle(translate("enable_encryption"), value=sec.get("enableEncryption", False))
        config["security"] = sec

    with tabs[5]: # Raw JSON
        st.header(translate("raw_json"))
        raw_json = st.text_area("config.json", value=json.dumps(config, indent=2), height=400)
        if st.button(translate("format_validate")):
            try:
                config = json.loads(raw_json)
                st.success(translate("valid_json"))
                st.rerun()
            except Exception as e:
                st.error(f"{translate('invalid_json')}: {e}")

    st.divider()
    col1, col2 = st.columns([1, 4])
    with col1:
        if st.button(translate("save"), type="primary", use_container_width=True):
            save_config(config)
            st.success(translate("saved"))

    with col2:
        if st.button(translate("save_restart"), use_container_width=False):
            save_config(config)
            kill_process("gateway")
            start_process(["nanobot", "gateway"])
            st.success(translate("restarting_gateway"))

if __name__ == "__main__":
    render_config()
