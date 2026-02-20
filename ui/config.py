"""
Configuration for Streamlit UI.
"""

import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# API Configuration
API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8000")

# Streamlit Configuration
STREAMLIT_CONFIG = {
    "server.port": int(os.getenv("STREAMLIT_SERVER_PORT", "8501")),
    "server.address": os.getenv("STREAMLIT_SERVER_ADDRESS", "0.0.0.0"),
    "theme.base": os.getenv("STREAMLIT_THEME_BASE", "light"),
    "browser.gatherUsageStats": False,
}










