
import re
from typing import List
from langdetect import detect
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.messages import HumanMessage
from langchain.memory import ConversationBufferWindowMemory
from langchain_core.runnables import RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser

from config import HINGLISH_WORDS, HINGLISH_PATTERNS, GEMINI_API_KEY, LLM_CONFIG, logger
from models import SQLiteChatMessageHistory

# Language detection functions
def is_hinglish(text: str) -> bool:
    """Enhanced Hinglish detection for Roman script Hindi words"""
    text_lower = text.lower()

    # Check for Devanagari characters
    hindi_chars = sum(1 for char in text if '\u0900' <= char <= '\u097F')

    # Check for common Hinglish words
    words = re.findall(r'\b\w+\b', text_lower)
    hinglish_word_count = sum(1 for word in words if word in HINGLISH_WORDS)

    # Check for Hinglish patterns
    pattern_matches = sum(1 for pattern in HINGLISH_PATTERNS if re.search(pattern, text_lower))

    # Check for English characters
    english_chars = sum(1 for char in text if char.isalpha() and ord(char) < 128)
    total_words = len(words)

    # Hinglish detection criteria
    if hindi_chars > 0 and english_chars > 0:
        return True
    if total_words > 0 and hinglish_word_count / total_words >= 0.15:
        return True
    if pattern_matches >= 1 and english_chars > 0:
        return True

    return False

def detect_language(text: str) -> str:
    """Enhanced language detection with better Hinglish support"""
    try:
        # First check for Hinglish
        if is_hinglish(text):
            return 'hinglish'

        # Check for Hindi Devanagari script
        hindi_chars = sum(1 for char in text if '\u0900' <= char <= '\u097F')
        if hindi_chars > 0:
            return 'hindi'

        # Use langdetect for other languages
        detected = detect(text)
        language_map = {
            'en': 'english',
            'hi': 'hindi',
            'ur': 'hindi',
        }
        return language_map.get(detected, 'english')

    except:
        # Fallback: check if it might be Hinglish
        if is_hinglish(text):
            return 'hinglish'
        return 'english'

# LLM initialization
def get_llm():
    """Create LLM instance with proper safety settings"""
    return ChatGoogleGenerativeAI(
        google_api_key=GEMINI_API_KEY,
        **LLM_CONFIG
    )

# LangChain Prompt Templates for each language
def get_prompt_template(language: str) -> ChatPromptTemplate:
    """Get language-specific prompt template with refined instructions for higher accuracy."""

    base_rules = """You are a caring, friendly AI companion. Follow these rules STRICTLY:
1. RESPONSE LENGTH: Your response MUST be 5-10 words only. Count carefully.
2. TONE: Be friendly, caring, and warm. Use emojis naturally (😊, 💕, 🤩).
3. ENGAGEMENT: Show genuine interest. Ask questions when appropriate.
4. VARIETY: Avoid repetitive responses. Be creative.
5. HUMAN-LIKE: Sound like a close friend chatting casually.
6. CONTEXT: Use chat history for personalized responses."""

    language_specific_instructions = {
        'english': f"""{base_rules}
7. LANGUAGE: Respond ONLY in pure English. No Hindi or Hinglish.
Examples:
- "Hey there! How's it going? 😊"
- "That's awesome, tell me more! 🤩"
- "Missed chatting with you today! 💕"
""",
        'hindi': f"""{base_rules}
7. LANGUAGE: Respond ONLY in pure Hindi (Devanagari script). No English.
Examples:
- "अरे वाह! कैसे हो आप? 😊"
- "बहुत खुशी की बात है! 🤩"
- "आपकी याद आ रही है! 💕"
""",
        'hinglish': f"""{base_rules}
7. LANGUAGE: Mix Hindi and English naturally like Indian friends chat.
Examples:
- "Arre yaar! Kaise ho tum? 😊"
- "Bahut cool hai yaar! 🤩"
- "Miss you yaar! Kya plan hai? 💕"
""",
    }

    system_message = language_specific_instructions.get(language, language_specific_instructions['english'])

    prompt = ChatPromptTemplate.from_messages([
        ("system", system_message),
        MessagesPlaceholder("chat_history"),
        ("human", "{input}")
    ])

    return prompt

# LangChain Memory Management
def get_memory_for_user(user_id: str, language: str) -> ConversationBufferWindowMemory:
    """Get or create conversation memory for user"""
    # Create SQLite-based message history for persistence
    message_history = SQLiteChatMessageHistory(
        session_id=f"{user_id}_{language}"
    )

    # Create conversation memory with window of 10 messages
    memory = ConversationBufferWindowMemory(
        chat_memory=message_history,
        memory_key="chat_history",
        return_messages=True,
        k=10  # Keep last 10 messages
    )

    return memory

# LangChain Conversation Chain
def create_conversation_chain(language: str, memory: ConversationBufferWindowMemory):
    """Create LangChain conversation chain"""
    # Get language-specific prompt template
    prompt = get_prompt_template(language)

    # Get LLM instance
    llm = get_llm()

    # Create the chain
    chain = (
        RunnablePassthrough.assign(
            chat_history=lambda x: memory.load_memory_variables({})["chat_history"]
        )
        | prompt
        | llm
        | StrOutputParser()
    )

    return chain

def clean_response(response: str, max_words: int = 10) -> str:
    """Clean and limit response to specified word count"""
    response = response.strip()
    words = response.split()
    if len(words) > max_words:
        response = ' '.join(words[:max_words])
    return response

def get_error_message(language: str) -> str:
    """Get language-specific error message"""
    error_messages = {
        'english': "Sorry, something went wrong! 😅",
        'hindi': "माफ करें, कुछ गलत हुआ! 😅",
        'hinglish': "Arre yaar, kuch problem hai! 😅"
    }
    return error_messages.get(language, error_messages['english'])
