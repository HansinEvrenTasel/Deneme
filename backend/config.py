"""
Uygulama yapılandırması.
Ortam değişkenlerini .env dosyasından okur ve uygulama genelinde kullanılacak ayarları sağlar.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

env_path = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(env_path)

GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
GROQ_MODEL = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")
APP_NAME = "AfetHazır AI"
