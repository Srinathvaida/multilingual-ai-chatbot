
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from datetime import datetime
from typing import Optional

from config import APP_CONFIG, CORS_CONFIG, logger
from models import init_database, ChatRequest, ChatResponse, get_db_connection, create_user_if_not_exists, save_chat_history, SQLiteChatMessageHistory
from utils import detect_language, get_memory_for_user, create_conversation_chain, clean_response, get_error_message, get_llm

# Lifespan context manager
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    init_database()
    yield
    # Shutdown
    pass

# Initialize FastAPI app
app = FastAPI(lifespan=lifespan, **APP_CONFIG)

# Add CORS middleware
app.add_middleware(CORSMiddleware, **CORS_CONFIG)

@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "message": "AI Chat Backend with LangChain is running! 🚀",
        "status": "healthy",
        "version": APP_CONFIG["version"],
        "features": ["LangChain", "Memory", "Prompt Templates", "Multilingual"]
    }

@app.get("/health")
async def health_check():
    """Detailed health check"""
    try:
        health_status = {
            "status": "healthy",
            "database": "not_checked",
            "gemini_ai": "configured",
            "langchain": "active",
            "llm_test": "not_tested",
            "timestamp": datetime.now().isoformat()
        }
        
        # Test database connection
        try:
            conn = get_db_connection()
            conn.close()
            health_status["database"] = "connected"
        except Exception as db_error:
            health_status["database"] = f"error: {str(db_error)}"
            health_status["status"] = "degraded"
        
        return health_status
    
    except Exception as e:
        logger.error(f"Health check error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Health check failed: {str(e)}")

@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """Main chat endpoint with LangChain integration"""
    try:
        user_id = request.user_id.strip()
        message = request.message.strip()
        
        if not user_id or not message:
            raise HTTPException(status_code=400, detail="user_id and message are required")
        
        # Detect language
        detected_language = detect_language(message)
        logger.info(f"User {user_id} sent message in {detected_language}: {message[:50]}...")
        
        # Create user if doesn't exist
        create_user_if_not_exists(user_id, detected_language)
        
        # Get conversation memory for this user and language
        memory = get_memory_for_user(user_id, detected_language)
        
        # Create conversation chain
        chain = create_conversation_chain(detected_language, memory)
        
        # Generate AI response using LangChain
        try:
            ai_response = await chain.ainvoke({"input": message})
        except Exception as chain_error:
            logger.error(f"Chain invocation error: {str(chain_error)}")
            # Fallback to direct LLM call if chain fails
            llm = get_llm()
            from utils import get_prompt_template
            prompt = get_prompt_template(detected_language)
            formatted_prompt = prompt.format_messages(
                chat_history=memory.load_memory_variables({})["chat_history"],
                input=message
            )
            ai_response = llm.invoke(formatted_prompt).content
        
        # Clean response (ensure word limit)
        ai_response = clean_response(ai_response)
        
        # Save to memory
        memory.save_context(
            {"input": message},
            {"output": ai_response}
        )
        
        # Save to database
        save_chat_history(user_id, message, ai_response, detected_language)
        
        logger.info(f"Generated response for {user_id} in {detected_language}: {ai_response}")
        
        return ChatResponse(
            response=ai_response,
            language=detected_language,
            timestamp=datetime.now()
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in chat endpoint: {str(e)}")
        detected_lang = detect_language(request.message) if request.message else 'english'
        error_msg = get_error_message(detected_lang)
        
        return ChatResponse(
            response=error_msg,
            language=detected_lang,
            timestamp=datetime.now()
        )

@app.get("/chat/history/{user_id}")
async def get_chat_history(user_id: str, limit: int = 20):
    """Get chat history for a user"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("""
        SELECT message, response, language, timestamp 
        FROM chat_history 
        WHERE user_id = ? 
        ORDER BY timestamp DESC 
        LIMIT ?
        """, (user_id, limit))
        
        rows = cursor.fetchall()
        conn.close()
        
        history = []
        for row in rows:
            history.append({
                "message": row["message"],
                "response": row["response"],
                "language": row["language"],
                "timestamp": row["timestamp"]
            })
        
        return {"user_id": user_id, "history": history}
    
    except Exception as e:
        logger.error(f"Error fetching chat history: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to fetch chat history")

@app.delete("/memory/clear/{user_id}")
async def clear_memory(user_id: str, language: Optional[str] = None):
    """Clear conversation memory for a user"""
    try:
        if language:
            languages = [language]
        else:
            languages = ['english', 'hindi', 'hinglish']
        
        cleared_sessions = []
        for lang in languages:
            session_id = f"{user_id}_{lang}"
            message_history = SQLiteChatMessageHistory(session_id=session_id)
            message_history.clear()
            cleared_sessions.append(session_id)
        
        return {
            "message": f"Memory cleared for user {user_id}",
            "cleared_sessions": cleared_sessions,
            "timestamp": datetime.now().isoformat()
        }
    
    except Exception as e:
        logger.error(f"Error clearing memory: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to clear memory")

@app.get("/stats")
async def get_stats():
    """Get application statistics"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Get total users
        cursor.execute("SELECT COUNT(DISTINCT user_id) as total_users FROM users")
        total_users = cursor.fetchone()["total_users"]
        
        # Get total conversations
        cursor.execute("SELECT COUNT(*) as total_messages FROM chat_history")
        total_messages = cursor.fetchone()["total_messages"]
        
        # Get language distribution
        cursor.execute("""
        SELECT language, COUNT(*) as count 
        FROM chat_history 
        GROUP BY language
        """)
        language_dist = {row["language"]: row["count"] for row in cursor.fetchall()}
        
        conn.close()
        
        return {
            "total_users": total_users,
            "total_messages": total_messages,
            "language_distribution": language_dist,
            "timestamp": datetime.now().isoformat()
        }
    
    except Exception as e:
        logger.error(f"Error getting stats: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to get stats")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
