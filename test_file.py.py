import requests
import time
import json
from datetime import datetime

# Base URL for the API (adjust if deployed elsewhere)
BASE_URL = "http://localhost:8000"

# Sample user ID for testing
USER_ID = "test_user_123"

# Helper function to send chat message and get response
def send_chat_message(message, expected_language):
    payload = {
        "user_id": USER_ID,
        "message": message
    }
    response = requests.post(f"{BASE_URL}/chat", json=payload)
    if response.status_code != 200:
        print(f"Error sending message '{message}': {response.status_code} - {response.text}")
        return None
    data = response.json()
    return data

# Helper function to check response validity
def evaluate_response(response_data, expected_language):
    if not response_data:
        return "❌ Failed to get response"
    
    response = response_data.get("response", "")
    language = response_data.get("language", "")
    word_count = len(response.split())  # Simple word count (ignoring emojis for now)
    
    # Check language matching
    lang_match = "✅" if language == expected_language else "❌"
    
    # Check word count (5-10 words)
    wc_match = "✅" if 5 <= word_count <= 10 else "❌"
    
    # Basic tone check (look for emojis as indicator of friendly/romantic tone)
    has_emoji = any(char in response for char in "😊💕🤩😘😅")  # Extend as needed
    tone_match = "✅" if has_emoji else "❌ (No emoji detected)"
    
    return f"AI ({language}): {response} {lang_match}\n     Word count: {word_count} {wc_match}\n     Tone: {tone_match}"

# Helper function to clear memory
def clear_memory():
    response = requests.get(f"{BASE_URL}/memory/clear/{USER_ID}")
    if response.status_code == 200:
        print("🧹 Memory cleared successfully")
    else:
        print(f"Error clearing memory: {response.status_code} - {response.text}")

# Helper function to get memory status
def get_memory_status():
    response = requests.get(f"{BASE_URL}/memory/status/{USER_ID}")
    if response.status_code == 200:
        data = response.json()
        print("📊 Memory Status:")
        for lang, info in data["memory_status"].items():
            print(f"  {lang}: {info['message_count']} messages")
    else:
        print(f"Error getting memory status: {response.status_code} - {response.text}")

# Helper function to get chat history
def get_chat_history(limit=20):
    response = requests.get(f"{BASE_URL}/chat/history/{USER_ID}?limit={limit}")
    if response.status_code == 200:
        data = response.json()
        print("📜 Chat History:")
        for entry in data["history"]:
            print(f"  User: {entry['message']} [{entry['language']}]")
            print(f"  AI: {entry['response']}")
            print(f"  Timestamp: {entry['timestamp']}")
            print("---")
    else:
        print(f"Error getting chat history: {response.status_code} - {response.text}")

# Test health check
def test_health():
    response = requests.get(f"{BASE_URL}/health")
    if response.status_code == 200:
        data = response.json()
        status = data.get("status", "unknown")
        print(f"🌡️ Health Check: {status}")
        print(json.dumps(data, indent=2))
    else:
        print(f"Error in health check: {response.status_code} - {response.text}")

# Main testing function
def run_tests():
    print(f"🚀 Starting API Tests at {datetime.now()}")
    print("=" * 50)
    
    # Test 0: Health Check
    print("📝 Testing Health Endpoint")
    test_health()
    print("-" * 50)
    
    # Clear memory before tests
    clear_memory()
    get_memory_status()
    
    # Test 1: English Language Matching
    print("📝 Testing English Language Matching:")
    print("-" * 50)
    english_messages = [
        "Hello! How are you?",
        "What's your favorite color?",
        "Tell me something interesting!",
        "How was your day?"
    ]
    for msg in english_messages:
        resp = send_chat_message(msg, "english")
        print(f"  User: {msg}")
        print(evaluate_response(resp, "english"))
    
    # Test 2: Hindi Language Matching
    print("\n📝 Testing Hindi Language Matching:")
    print("-" * 50)
    hindi_messages = [
        "नमस्ते! आप कैसे हैं?",
        "आज का दिन कैसा रहा?",
        "क्या आप खुश हैं?",
        "कुछ मज़ेदार बात बताइए।"
    ]
    for msg in hindi_messages:
        resp = send_chat_message(msg, "hindi")
        print(f"  User: {msg}")
        print(evaluate_response(resp, "hindi"))
    
    # Test 3: Hinglish Language Matching
    print("\n📝 Testing Hinglish Language Matching:")
    print("-" * 50)
    hinglish_messages = [
        "Hello yaar! Kya haal hai?",
        "Aaj ka day kaisa tha?",
        "Kuch interesting baat batao na!",
        "Are you feeling good today yaar?",
        "Tumhara mood kya hai?"
    ]
    for msg in hinglish_messages:
        resp = send_chat_message(msg, "hinglish")
        print(f"  User: {msg}")
        print(evaluate_response(resp, "hinglish"))
    
    # Test 4: Conversation Memory
    print("\n🧠 Testing Conversation Memory...")
    print("Testing memory retention across messages:")
    print("-" * 50)
    memory_messages = [
        "Hello! My name is Alex.",
        "I love playing guitar.",
        "What's my name?",
        "What do I love doing?",
        "Do you remember what I told you?"
    ]
    for i, msg in enumerate(memory_messages, 1):
        resp = send_chat_message(msg, "english")
        print(f"{i}. User: {msg}")
        print(evaluate_response(resp, "english"))
        time.sleep(1)  # Small delay to simulate conversation
    
    # Check memory status after tests
    get_memory_status()
    
    # Test 5: Multilingual Context
    print("\n🌐 Testing Multilingual Context...")
    print("-" * 50)
    multi_messages = [
        ("My favorite color is blue.", "english"),
        ("मेरा नाम राम है।", "hindi"),
        ("Yaar, main bahut khush hun!", "hinglish"),
        ("What's my favorite color?", "english"),
        ("मेरा नाम क्या है?", "hindi"),
        ("Bhai, main kaisa feel kar raha hun?", "hinglish")
    ]
    for i, (msg, lang) in enumerate(multi_messages, 1):
        resp = send_chat_message(msg, lang)
        print(f"{i}. [{lang}] User: {msg}")
        print(evaluate_response(resp, lang))
    
    # Get chat history
    print("\n📜 Fetching Final Chat History...")
    get_chat_history()
    
    # Clear memory at the end
    clear_memory()
    
    print("=" * 50)
    print("✅ Tests Completed!")

if __name__ == "__main__":
    run_tests()