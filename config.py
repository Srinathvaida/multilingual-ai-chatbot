
import os
import logging
from dotenv import load_dotenv
import google.generativeai as genai

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Database configuration
DATABASE_PATH = "chat_history.db"
MEMORY_DB_PATH = "conversation_memory.db"

# API Configuration
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
if not GEMINI_API_KEY:
    logger.error("GEMINI_API_KEY environment variable not set")
    raise ValueError("GEMINI_API_KEY environment variable is required")

# LLM Configuration
LLM_CONFIG = {
    "model": "gemini-2.0-flash",
    "temperature": 0.7,
    "max_output_tokens": 100,
    "convert_system_message_to_human": True,
    "safety_settings": {
        genai.types.HarmCategory.HARM_CATEGORY_HARASSMENT: genai.types.HarmBlockThreshold.BLOCK_NONE,
        genai.types.HarmCategory.HARM_CATEGORY_HATE_SPEECH: genai.types.HarmBlockThreshold.BLOCK_NONE,
        genai.types.HarmCategory.HARM_CATEGORY_SEXUALLY_EXPLICIT: genai.types.HarmBlockThreshold.BLOCK_NONE,
        genai.types.HarmCategory.HARM_CATEGORY_DANGEROUS_CONTENT: genai.types.HarmBlockThreshold.BLOCK_NONE,
    }
}

# Enhanced Hinglish detection
HINGLISH_WORDS = {
    'yaar', 'bhai', 'didi', 'beta', 'kya', 'hai', 'haal', 'kaise', 'kaisa', 'kaisi',
    'acha', 'accha', 'theek', 'thik', 'mat', 'nahi', 'nahin', 'haan', 'han',
    'kahan', 'kab', 'kyun', 'kyu', 'kaun', 'kitna', 'kitni', 'kuch', 'arre',
    'oye', 'bas', 'abhi', 'phir', 'waise', 'vaise', 'dekh', 'dekho', 'suno',
    'suniye', 'batao', 'batiye', 'bata', 'karo', 'kar', 'ja', 'aa', 'chaliye', 'chalo',
    'aao', 'bhej', 'bhejo', 'leke', 'lekar', 'deke', 'dekar', 'wala', 'wali', 'vale',
    'waale', 'meri', 'mera', 'mere', 'teri', 'tera', 'tere', 'uski', 'uska', 'uske',
    'humara', 'hamara', 'tumhara', 'apna', 'apne', 'apni', 'sabka', 'sabki', 'sabke',
    'aur', 'mein', 'main', 'tum', 'tu', 'vo', 'woh', 'ye', 'yeh', 'iska', 'paani',
    'pani', 'khana', 'khaana', 'ghar', 'kaam', 'time', 'samay', 'din', 'raat', 'subah',
    'shaam', 'doston', 'dost', 'pyaar', 'mohabbat', 'dil', 'mann', 'khushi', 'mil',
    'milna', 'jana', 'aana', 'jaana', 'karna', 'hona', 'rehna', 'lena', 'dena', 'bolna',
    'kehna', 'sunna', 'dekhna', 'samjhna', 'pata', 'malum', 'lagta', 'lagti', 'lagte'
}

HINGLISH_PATTERNS = [
    r'\b(kya|hai|haal|yaar|bhai|didi)\b',
    r'\b(acha|accha|theek|thik)\b',
    r'\b(nahi|nahin|haan|han)\b',
    r'\b(arre|oye|bas|abhi)\b',
    r'\b(dekh|dekho|suno|batao)\b',
    r'\b(chalo|chaliye|aao)\b',
    r'\b(wala|wali|vale|waale)\b',
    r'\b(meri|mera|mere|teri|tera|tere)\b',
    r'\b(kya.*hai|hai.*kya|ka.*day|ka.*time)\b',
    r'\b(tumhara|hamara|apna)\b'
]

# Application metadata
APP_CONFIG = {
    "title": "AI Chat Backend with LangChain",
    "description": "FastAPI backend with LangChain integration for advanced conversation management",
    "version": "2.0.0"
}

# CORS settings
CORS_CONFIG = {
    "allow_origins": ["*"],
    "allow_credentials": True,
    "allow_methods": ["*"],
    "allow_headers": ["*"]
}
