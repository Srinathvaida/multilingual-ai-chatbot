# AI Chatbot with LangChain and Gemini

A sophisticated AI chatbot backend built with FastAPI, LangChain, and Google's Gemini AI. This application provides multilingual conversation capabilities with enhanced support for English, Hindi, and Hinglish.

## Features

- 🌐 **Multilingual Support**
  - English, Hindi, and Hinglish language detection
  - Language-specific responses
  - Enhanced Hinglish detection system

- 🧠 **Advanced Conversation Management**
  - Persistent conversation memory
  - Context-aware responses
  - Customizable conversation window

- 🤖 **LangChain Integration**
  - Dynamic prompt templates
  - Conversation chains
  - Memory management

- 📊 **Database Integration**
  - SQLite-based persistence
  - Chat history tracking
  - User preferences storage

- 🔒 **Security & Configuration**
  - Environment-based configuration
  - API key management
  - CORS support

## Technical Architecture

### System Architecture Diagram

```mermaid
graph TD
    Client[Client Application] -->|HTTP Requests| API[FastAPI Backend]
    
    subgraph Backend["Backend Services"]
        API -->|Processes Requests| LangChain[LangChain Integration]
        API -->|Stores Data| DB[(SQLite Database)]
        
        LangChain -->|Language Model| Gemini[Google Gemini AI]
        LangChain -->|Memory Management| Memory[Conversation Memory]
        
        subgraph LanguageProcessing["Language Processing"]
            LP[Language Detector] -->|Detects| Lang1[English]
            LP -->|Detects| Lang2[Hindi]
            LP -->|Detects| Lang3[Hinglish]
        end
        
        API -->|Language Detection| LanguageProcessing
        
        Memory -->|Persists| DB
        API -->|Logs & History| DB
    end
    
    subgraph Databases["Database Layer"]
        DB -->|Stores| DB1[Chat History]
        DB -->|Stores| DB2[User Preferences]
        DB -->|Stores| DB3[Conversation Memory]
    end
    
    subgraph Security["Security Layer"]
        Auth[API Authentication]
        CORS[CORS Protection]
        ENV[Environment Config]
    end
    
    Client -->|Secured by| Security
```

### Core Components

1. **FastAPI Backend**
   - RESTful API endpoints
   - CORS middleware
   - Async request handling
   - Health monitoring

2. **LangChain Framework**
   - Conversation chains
   - Memory management
   - Prompt templates
   - Output parsing

3. **Database Layer**
   - SQLite databases
   - Chat history storage
   - User management
   - Memory persistence

4. **Language Processing**
   - Custom language detection
   - Hinglish pattern matching
   - Multi-language support

### File Structure

```
chatbot/
├── main.py           # FastAPI application and endpoints
├── config.py         # Configuration and environment settings
├── models.py         # Data models and database operations
├── utils.py          # Utility functions and services
├── requirements.txt  # Project dependencies
└── .env             # Environment variables
```

## API Endpoints

### Core Endpoints

1. **GET /** 
   - Health check endpoint
   - Returns service status and version

2. **POST /chat**
   - Main chat endpoint
   - Handles user messages
   - Returns AI responses

3. **GET /chat/history/{user_id}**
   - Retrieves user chat history
   - Supports pagination

4. **DELETE /memory/clear/{user_id}**
   - Clears user conversation memory
   - Optional language-specific clearing

5. **GET /stats**
   - System statistics
   - Usage metrics

## Implementation Details

### Language Detection

```python
def detect_language(text: str) -> str:
    # Enhanced language detection with Hinglish support
    # Returns: 'english', 'hindi', or 'hinglish'
```

- Custom Hinglish detection
- Pattern matching
- Character set analysis

### Conversation Management

```python
class SQLiteChatMessageHistory(BaseChatMessageHistory):
    # Custom chat history with SQLite persistence
    # Manages message storage and retrieval
```

- Message persistence
- Window-based history
- Session management

### LangChain Integration

- Custom prompt templates
- Dynamic chain creation
- Memory management
- Response formatting

## Database Schema

### Users Table
```sql
CREATE TABLE users (
    user_id TEXT PRIMARY KEY,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    preferred_language TEXT DEFAULT 'en'
)
```

### Chat History Table
```sql
CREATE TABLE chat_history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id TEXT NOT NULL,
    message TEXT NOT NULL,
    response TEXT NOT NULL,
    language TEXT NOT NULL,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users (user_id)
)
```

## Security Considerations

1. **API Security**
   - API key management
   - Environment variable usage
   - Input validation

2. **Data Protection**
   - SQLite database security
   - User data privacy
   - Session management

3. **Error Handling**
   - Graceful error recovery
   - User-friendly error messages
   - Logging and monitoring

## Performance Features

1. **Optimization**
   - Async operations
   - Connection pooling
   - Memory management

2. **Scalability**
   - Modular design
   - Configurable settings
   - Extensible architecture

## Future Enhancements

1. **Planned Features**
   - Additional language support
   - Enhanced context understanding
   - Advanced error recovery
   - User authentication
   - Rate limiting

2. **Potential Improvements**
   - Real-time chat capabilities
   - Analytics dashboard
   - Custom training data
   - Voice interface support

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Acknowledgments

- Google Gemini AI for the language model
- LangChain for the conversation framework
- FastAPI for the web framework