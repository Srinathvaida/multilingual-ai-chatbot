
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
import sqlite3
from langchain_core.messages import HumanMessage, AIMessage, BaseMessage
from langchain_core.chat_history import BaseChatMessageHistory

from config import DATABASE_PATH, MEMORY_DB_PATH, logger

# Pydantic models for API
class ChatRequest(BaseModel):
    user_id: str = Field(..., min_length=1, max_length=100, description="Unique user identifier")
    message: str = Field(..., min_length=1, max_length=1000, description="User message")

class ChatResponse(BaseModel):
    response: str
    language: str
    timestamp: datetime

# Database initialization
def init_database():
    """Initialize SQLite database with required tables"""
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()

    # Users table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        user_id TEXT PRIMARY KEY,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        preferred_language TEXT DEFAULT 'en'
    )
    """)

    # Chat history table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS chat_history (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id TEXT NOT NULL,
        message TEXT NOT NULL,
        response TEXT NOT NULL,
        language TEXT NOT NULL,
        timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users (user_id)
    )
    """)

    conn.commit()
    conn.close()
    logger.info("Database initialized successfully")

# Database helper functions
def get_db_connection():
    """Get database connection"""
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def create_user_if_not_exists(user_id: str, language: str):
    """Create user if doesn't exist"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT user_id FROM users WHERE user_id = ?", (user_id,))
    if not cursor.fetchone():
        cursor.execute(
            "INSERT INTO users (user_id, preferred_language) VALUES (?, ?)",
            (user_id, language)
        )
    conn.commit()
    conn.close()

def save_chat_history(user_id: str, message: str, response: str, language: str):
    """Save chat interaction to database"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
    INSERT INTO chat_history (user_id, message, response, language)
    VALUES (?, ?, ?, ?)
    """, (user_id, message, response, language))
    conn.commit()
    conn.close()

# Custom chat message history class with SQLite persistence
class SQLiteChatMessageHistory(BaseChatMessageHistory):
    """Custom chat message history with SQLite persistence."""

    def __init__(self, session_id: str, connection_string: str = None):
        self.session_id = session_id
        self.db_path = connection_string or MEMORY_DB_PATH
        self._ensure_table_exists()
        self._messages: List[BaseMessage] = self._load_messages()

    def _get_connection(self):
        """Get a new database connection"""
        return sqlite3.connect(self.db_path)

    def _ensure_table_exists(self):
        """Ensure the table exists"""
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS chat_messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id TEXT NOT NULL,
            role TEXT NOT NULL,
            content TEXT NOT NULL,
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """)
        conn.commit()
        conn.close()

    def _load_messages(self) -> List[BaseMessage]:
        """Load messages from database"""
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute("""
        SELECT role, content FROM chat_messages 
        WHERE session_id = ? 
        ORDER BY timestamp ASC
        """, (self.session_id,))

        messages = []
        for row in cursor.fetchall():
            if row[0] == "human":
                messages.append(HumanMessage(content=row[1]))
            elif row[0] == "ai":
                messages.append(AIMessage(content=row[1]))

        conn.close()
        return messages

    @property
    def messages(self) -> List[BaseMessage]:
        """Return messages ensuring window size is respected"""
        # Only return last 10 messages (5 pairs of human/ai messages)
        if len(self._messages) > 10:
            # Ensure we start with a human message
            start_idx = len(self._messages) - 10
            # If the start message isn't human, adjust
            if start_idx > 0 and isinstance(self._messages[start_idx], AIMessage):
                start_idx += 1
            return self._messages[start_idx:]
        return self._messages

    def add_message(self, message: BaseMessage) -> None:
        """Add message to history"""
        conn = self._get_connection()
        cursor = conn.cursor()
        role = "human" if isinstance(message, HumanMessage) else "ai"
        cursor.execute("""
        INSERT INTO chat_messages (session_id, role, content) 
        VALUES (?, ?, ?)
        """, (self.session_id, role, message.content))
        conn.commit()
        conn.close()
        self._messages.append(message)

    def add_user_message(self, message: str) -> None:
        self.add_message(HumanMessage(content=message))

    def add_ai_message(self, message: str) -> None:
        self.add_message(AIMessage(content=message))

    def clear(self) -> None:
        """Clear all messages for this session"""
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute("""
        DELETE FROM chat_messages WHERE session_id = ?
        """, (self.session_id,))
        conn.commit()
        conn.close()
        self._messages = []
