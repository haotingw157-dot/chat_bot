
# ==============================
# Application Configuration
# ==============================

import os
import streamlit as st


# DeepSeek API Configuration

DEEPSEEK_BASE_URL = "https://api.deepseek.com"

DEEPSEEK_MODEL = "deepseek-chat"

DEFAULT_TEMPERATURE = 0.0


# Get API Key

def get_deepseek_api_key():

    # First, try to get API Key from Streamlit Secrets
    try:
        api_key = st.secrets.get("DEEPSEEK_API_KEY")
    except Exception:
        api_key = None

    # If not found, try environment variables
    if not api_key:
        api_key = os.getenv("DEEPSEEK_API_KEY")

    # Check whether API Key exists
    if not api_key:
        raise ValueError(
            "DeepSeek API Key is missing. "
            "Please configure DEEPSEEK_API_KEY."
        )

    return api_key
