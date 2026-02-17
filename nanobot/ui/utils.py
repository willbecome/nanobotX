"""Utility functions for NanoBot UI."""

import json
import os
import subprocess
import psutil
import streamlit as st
from pathlib import Path
from typing import Dict, List, Tuple, Optional, Any

# Thử import từ nanobot nếu có
try:
    from nanobot.config.loader import get_config_path as _get_config_path
    from nanobot.config.loader import load_config as _load_config
    from nanobot.config.loader import save_config as _save_config
    from nanobot.config.schema import Config
    HAS_NANOBOT_CONFIG = True
except ImportError:
    HAS_NANOBOT_CONFIG = False

def get_config_path() -> Path:
    """Lấy đường dẫn file cấu hình."""
    if HAS_NANOBOT_CONFIG:
        return _get_config_path()
    return Path.home() / ".nanobot" / "config.json"

def deep_merge(base: dict, update: dict) -> dict:
    """Deep merge hai dictionary."""
    for key, value in update.items():
        if isinstance(value, dict) and key in base and isinstance(base[key], dict):
            deep_merge(base[key], value)
        else:
            base[key] = value
    return base

def load_config() -> dict:
    """Tải cấu hình từ file JSON."""
    path = get_config_path()

    if HAS_NANOBOT_CONFIG:
        try:
            config_obj = _load_config(path)
            from nanobot.config.loader import convert_to_camel
            return convert_to_camel(config_obj.model_dump())
        except Exception as e:
            print(f"Lỗi khi load_config via nanobot: {e}")

    if not path.exists():
        return {}
    try:
        with open(path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        print(f"Lỗi khi tải config file: {e}")
        return {}

def save_config(config: dict):
    """Lưu cấu hình vào file JSON, có backup và deep-merge."""
    path = get_config_path()
    path.parent.mkdir(parents=True, exist_ok=True)

    current_config = load_config()
    new_config = deep_merge(current_config, config)

    if path.exists():
        import shutil
        shutil.copy2(path, str(path) + ".bak")

    try:
        if HAS_NANOBOT_CONFIG:
            from nanobot.config.loader import convert_keys
            config_obj = Config.model_validate(convert_keys(new_config))
            _save_config(config_obj, path)
        else:
            with open(path, 'w', encoding='utf-8') as f:
                json.dump(new_config, f, indent=2)
    except Exception as e:
        print(f"Lỗi khi lưu config: {e}")
        raise

def run_cli(cmd_list: List[str]) -> Tuple[str, str, int]:
    """Chạy lệnh CLI và trả về kết quả."""
    try:
        result = subprocess.run(
            cmd_list,
            capture_output=True,
            text=True,
            check=False
        )
        return result.stdout, result.stderr, result.returncode
    except Exception as e:
        return "", str(e), -1

def get_running_processes() -> Dict[str, Optional[int]]:
    """Lấy danh sách các process đang chạy."""
    status = {"agent": None, "gateway": None, "cron": None}
    for proc in psutil.process_iter(['pid', 'name', 'cmdline']):
        try:
            cmdline = proc.info['cmdline']
            if not cmdline: continue
            cmd_str = " ".join(cmdline).lower()
            if "nanobot" in cmd_str:
                if "agent" in cmd_str: status["agent"] = proc.info['pid']
                elif "gateway" in cmd_str: status["gateway"] = proc.info['pid']
                elif "cron" in cmd_str: status["cron"] = proc.info['pid']
        except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
            pass
    return status

def kill_process(name: str):
    """Dừng process."""
    procs = get_running_processes()
    pid = procs.get(name)
    if pid:
        try:
            parent = psutil.Process(pid)
            for child in parent.children(recursive=True):
                child.kill()
            parent.kill()
        except psutil.NoSuchProcess:
            pass

def start_process(cmd: List[str]):
    """Khởi chạy process mới."""
    subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)

def get_system_metrics():
    """Lấy thông tin tài nguyên hệ thống."""
    return {
        "cpu": psutil.cpu_percent(),
        "ram": psutil.virtual_memory().percent,
        "disk": psutil.disk_usage('/').percent
    }

# --- Shared UI Logic & i18n ---

def load_locales():
    locales = {}
    locale_dir = Path(__file__).parent / "locales"
    if not locale_dir.exists(): return {}
    for lang_file in locale_dir.glob("*.json"):
        try:
            with open(lang_file, 'r', encoding='utf-8') as f:
                locales[lang_file.stem] = json.load(f)
        except: pass
    return locales

def translate(key: str, default: str = None) -> str:
    """Dịch dựa trên key từ file locale."""
    lang = st.session_state.get("lang", "Tiếng Việt")
    lang_code = "vi" if lang == "Tiếng Việt" else "en"

    locales = load_locales()
    translated = locales.get(lang_code, {}).get(key)
    if translated:
        return translated
    return default if default else key

def render_sidebar():
    """Render sidebar chung."""
    if 'lang' not in st.session_state:
        st.session_state.lang = "Tiếng Việt"

    with st.sidebar:
        st.title("🐈 NanoBot")
        st.caption("AI Assistant Framework")
        st.divider()

        st.session_state.lang = st.selectbox(
            translate("language"),
            ["Tiếng Việt", "English"],
            index=0 if st.session_state.lang == "Tiếng Việt" else 1,
            key="lang_switcher_unique"
        )

        st.divider()
        st.page_link("app.py", label=translate("home", "Trang chủ"), icon="🏠")
        st.page_link("pages/01_🚀_Cài_Đặt_Wizard.py", label=translate("setup_wizard", "Cài đặt Wizard"), icon="🚀")
        st.page_link("pages/02_⚙️_Cấu_Hình.py", label=translate("configuration", "Cấu hình"), icon="⚙️")
        st.page_link("pages/03_📊_Dashboard.py", label=translate("dashboard", "Dashboard"), icon="📊")
        st.page_link("pages/04_🔧_Nâng_Cao.py", label=translate("advanced", "Nâng cao"), icon="🔧")

        st.divider()
        st.info("NanoBot UI v0.1.0")
