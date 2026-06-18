import os
from pathlib import Path
from typing import Dict

BASE_DIR = Path(__file__).parent.parent
MODELS_DIR = BASE_DIR / "models"
MODELS_DIR.mkdir(exist_ok=True)

GEMMA_MODEL = "gemma-3b-it-q4_k_m.gguf"
TINYLLAMA_MODEL = "TinyLlama-1.1B-Chat-v1.0.Q4_K_M.gguf"

GEMMA_REPO = "bartowski/gemma-3b-it-GGUF"
TINYLLAMA_REPO = "TheBloke/TinyLlama-1.1B-Chat-v1.0-GGUF"

N_CTX = 2048
N_THREADS = 4
N_GPU_LAYERS = 0

POST_STYLES: Dict[str, str] = {
    "Professional": "formal, business-focused, industry insights",
    "Casual": "conversational, friendly, personal experiences", 
    "Inspiring": "motivational, growth-focused, success stories",
    "Educational": "informative, tips, how-to content"
}

LINKEDIN_REDIRECT_URI = "http://localhost:5173/callback"
LINKEDIN_SCOPE = "r_liteprofile r_emailaddress w_member_social"

DB_PATH = BASE_DIR / "data" / "linkmind.db"

CORS_ORIGINS = ["http://localhost:5173", "http://localhost:3000"]

DEFAULT_SYSTEM_PROMPT = """You are a LinkedIn content expert. Generate engaging, professional posts that:
- Are 150-300 words
- Include relevant hashtags (3-5)
- Have a hook/attention grabber
- End with a call-to-action or question
- Match the selected tone/style

Generate only the post content, no explanations."""


class Config:
    APP_NAME = "LinkMind AI API"
    VERSION = "1.0.0"
    BASE_DIR = BASE_DIR
    MODELS_DIR = MODELS_DIR
    GEMMA_MODEL = GEMMA_MODEL
    TINYLLAMA_MODEL = TINYLLAMA_MODEL
    GEMMA_REPO = GEMMA_REPO
    TINYLLAMA_REPO = TINYLLAMA_REPO
    N_CTX = N_CTX
    N_THREADS = N_THREADS
    N_GPU_LAYERS = N_GPU_LAYERS
    POST_STYLES = POST_STYLES
    LINKEDIN_REDIRECT_URI = LINKEDIN_REDIRECT_URI
    LINKEDIN_SCOPE = LINKEDIN_SCOPE
    DB_PATH = DB_PATH
    CORS_ORIGINS = CORS_ORIGINS
    DEFAULT_SYSTEM_PROMPT = DEFAULT_SYSTEM_PROMPT