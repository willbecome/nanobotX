"""Channel form component for NanoBot UI."""

import streamlit as st
from nanobot.ui.utils import translate

CHANNELS_INFO = {
    "telegram": {"help": "Lấy từ @BotFather", "link": "https://t.me/botfather"},
    "discord": {"help": "Tạo app tại Discord Developer Portal", "link": "https://discord.com/developers/applications"},
    "whatsapp": {"help": "Yêu cầu chạy whatsapp-bridge", "link": "https://github.com/HKUDS/nanobot#-chat-apps"},
    "feishu": {"help": "Tạo app tại Feishu Open Platform", "link": "https://open.feishu.cn/app"},
    "slack": {"help": "Tạo app tại Slack API", "link": "https://api.slack.com/apps"},
    "dingtalk": {"help": "Tạo robot tại DingTalk Open Platform", "link": "https://open.dingtalk.com/"}
}

def render_channel_form(channel_type: str, current_config: dict):
    """Hiển thị form cấu hình cho từng loại channel."""

    st.subheader(f"Configure {channel_type.capitalize()}")

    col1, col2 = st.columns([2, 1])

    with col2:
        st.info(CHANNELS_INFO.get(channel_type, {}).get("help", "No instructions available."))
        link = CHANNELS_INFO.get(channel_type, {}).get("link")
        if link:
            st.link_button(translate("open_link", "Mở liên kết / Open link"), link)

    with col1:
        new_config = current_config.copy()
        new_config["enabled"] = st.toggle(translate("enabled", "Kích hoạt"), value=current_config.get("enabled", False), key=f"en_{channel_type}")

        if channel_type == "telegram":
            new_config["token"] = st.text_input("Bot Token", value=current_config.get("token", ""), type="password")
            allow_from = current_config.get("allowFrom", "*")
            if isinstance(allow_from, list): allow_from = ", ".join(allow_from)
            allow_input = st.text_input("Allow From (comma separated IDs)", value=allow_from)
            new_config["allowFrom"] = [x.strip() for x in allow_input.split(",")] if "," in allow_input else allow_input

        elif channel_type == "discord":
            new_config["token"] = st.text_input("Bot Token", value=current_config.get("token", ""), type="password")
            new_config["allowFrom"] = st.text_input("Allow From", value=current_config.get("allowFrom", "*"))

        elif channel_type == "whatsapp":
            new_config["bridgeUrl"] = st.text_input("Bridge URL (ws://...)", value=current_config.get("bridgeUrl", "ws://localhost:18791"))
            new_config["allowFrom"] = st.text_input("Allow From", value=current_config.get("allowFrom", "*"))

        elif channel_type == "feishu":
            new_config["appId"] = st.text_input("App ID", value=current_config.get("appId", ""))
            new_config["appSecret"] = st.text_input("App Secret", value=current_config.get("appSecret", ""), type="password")
            new_config["verificationToken"] = st.text_input("Verification Token", value=current_config.get("verificationToken", ""), type="password")
            new_config["encryptKey"] = st.text_input("Encrypt Key", value=current_config.get("encryptKey", ""), type="password")

        elif channel_type == "slack":
            new_config["botToken"] = st.text_input("Bot Token (xoxb-...)", value=current_config.get("botToken", ""), type="password")
            new_config["appToken"] = st.text_input("App Token (xapp-...)", value=current_config.get("appToken", ""), type="password")

        elif channel_type == "email":
            new_config["smtpHost"] = st.text_input("SMTP Host", value=current_config.get("smtpHost", ""))
            new_config["smtpPort"] = st.number_input("SMTP Port", value=int(current_config.get("smtpPort", 465)))
            new_config["user"] = st.text_input("Email User", value=current_config.get("user", ""))
            new_config["password"] = st.text_input("Email Password", value=current_config.get("password", ""), type="password")

        elif channel_type == "qq":
            new_config["appid"] = st.text_input("App ID", value=current_config.get("appid", ""))
            new_config["token"] = st.text_input("Token", value=current_config.get("token", ""), type="password")
            new_config["secret"] = st.text_input("Secret", value=current_config.get("secret", ""), type="password")

        return new_config
