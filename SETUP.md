# AI Chatbot Setup Guide

This guide will walk you through the setup and running process of the AI Chatbot application.

## Prerequisites

- Python 3.8 or higher
- pip (Python package manager)
- A Google Cloud account with access to Gemini API
- Git (optional, for version control)

## Environment Setup

1. **Clone the Repository** (if using git)
   ```bash
   git clone <repository-url>
   cd chatbot
   ```

2. **Create a Virtual Environment**
   ```bash
   # Windows
   python -m venv venv
   .\venv\Scripts\activate

   # Linux/MacOS
   python -m venv venv
   source venv/bin/activate
   ```

3. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

## Configuration

1. **Environment Variables**
   - Create a `.env` file in the project root
   - Add your Gemini API key:
     ```
     GEMINI_API_KEY=your_api_key_here
     ```
   - Replace `your_api_key_here` with your actual Gemini API key

2. **Database Configuration**
   - The application uses SQLite databases
   - Default database files will be created automatically:
     - `chat_history.db`: Main chat history database
     - `conversation_memory.db`: Conversation memory storage

## Running the Application

1. **Start the FastAPI Server**
   ```bash
   uvicorn main:app --host 0.0.0.0 --port 8000 --reload
   ```
   - The server will start at `http://localhost:8000`
   - The `--reload` flag enables auto-reload during development

2. **Verify Installation**
   - Open your browser and navigate to `http://localhost:8000`
   - You should see a welcome message with the API status
   - Visit `http://localhost:8000/docs` for the interactive API documentation

## API Documentation and Testing

### Using Postman

You can test the API endpoints using Postman. Here are the example payloads and responses for each endpoint:

1. **Health Check**
   ```http
   GET http://localhost:8000/
   ```
   Response:
   ```json
   {
       "message": "AI Chat Backend with LangChain is running! 🚀",
       "status": "healthy",
       "version": "2.0.0",
       "features": ["LangChain", "Memory", "Prompt Templates", "Multilingual"]
   }
   ```

2. **System Health**
   ```http
   GET http://localhost:8000/health
   ```
   Response:
   ```json
   {
       "status": "healthy",
       "database": "connected",
       "gemini_ai": "configured",
       "langchain": "active",
       "llm_test": "passed",
       "timestamp": "2025-09-19T10:00:00.000Z"
   }
   ```

3. **Chat Endpoint**
   ```http
   POST http://localhost:8000/chat
   Content-Type: application/json

   {
       "user_id": "user123",
       "message": "Hello, how are you?"
   }
   ```
   Response:
   ```json
   {
       "response": "Hi there! I'm good, how about you? 😊",
       "language": "english",
       "timestamp": "2025-09-19T10:00:00.000Z"
   }
   ```

4. **Chat History**
   ```http
   GET http://localhost:8000/chat/history/user123?limit=20
   ```
   Response:
   ```json
   {
       "user_id": "user123",
       "history": [
           {
               "message": "Hello, how are you?",
               "response": "Hi there! I'm good, how about you? 😊",
               "language": "english",
               "timestamp": "2025-09-19T10:00:00.000Z"
           }
       ]
   }
   ```

5. **Clear Memory**
   ```http
   DELETE http://localhost:8000/memory/clear/user123
   ```
   Response:
   ```json
   {
       "message": "Memory cleared for user user123",
       "cleared_sessions": ["english", "hindi", "hinglish"],
       "timestamp": "2025-09-19T10:00:00.000Z"
   }
   ```

6. **Application Statistics**
   ```http
   GET http://localhost:8000/stats
   ```
   Response:
   ```json
   {
       "total_users": 100,
       "total_messages": 1500,
       "language_distribution": {
           "english": 60,
           "hindi": 25,
           "hinglish": 15
       },
       "timestamp": "2025-09-19T10:00:00.000Z"
   }
   ```

### Using Swagger UI

You can also test the API endpoints using the built-in Swagger UI:
1. Open `http://localhost:8000/docs` in your browser
2. Interactive documentation for all endpoints is available
3. Try out endpoints directly from the browser

## Common Issues and Troubleshooting

1. **API Key Issues**
   - Ensure your Gemini API key is valid
   - Check if the `.env` file is in the correct location
   - Verify the environment variable is being loaded correctly

2. **Database Errors**
   - Ensure write permissions in the project directory
   - Check if SQLite is installed and working
   - Verify database paths in `config.py`

3. **Dependencies Issues**
   - Try upgrading pip: `pip install --upgrade pip`
   - Remove and recreate the virtual environment
   - Install dependencies one by one if bulk install fails

## Development Mode

For development:
- Use the `--reload` flag with uvicorn
- Enable debug logging in `config.py`
- Use the test endpoints in the Swagger UI
- Monitor the console for error messages

## Production Deployment

For production:
1. Disable debug mode
2. Use a production ASGI server
3. Set up proper logging
4. Configure CORS settings
5. Use environment variables for sensitive data

## Support

For issues and support:
1. Check the logs for error messages
2. Verify your configuration
3. Ensure all dependencies are correctly installed
4. Check the API documentation for correct usage