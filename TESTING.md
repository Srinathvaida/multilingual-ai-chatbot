# Testing Guide for AI Chatbot

This document provides instructions for running and writing tests for the AI Chatbot application.

## Test Structure

The testing suite is organized into the following categories:
- Unit Tests
- Integration Tests
- API Tests

## Setting Up Test Environment

1. **Install Test Dependencies**
   ```bash
   pip install pytest
   pip install pytest-asyncio
   pip install httpx
   pip install pytest-cov
   ```

2. **Configure Test Environment**
   ```bash
   # Create a test.env file
   GEMINI_API_KEY=your_test_api_key
   ```

## Running Tests

### Run All Tests
```bash
pytest
```

### Run Tests with Coverage
```bash
pytest --cov=.
```

### Run Specific Test Categories
```bash
# Run unit tests only
pytest test_utils.py

# Run API tests only
pytest test_api.py

# Run integration tests only
pytest test_integration.py
```

## Test Files Structure

```
tests/
├── __init__.py
├── test_utils.py      # Tests for utility functions
├── test_models.py     # Tests for database models
├── test_api.py        # Tests for API endpoints
└── test_integration.py # Integration tests
```

## Example Test Cases

### Testing Language Detection (test_utils.py)
```python
import pytest
from utils import detect_language, is_hinglish

def test_detect_language():
    # Test English detection
    assert detect_language("Hello, how are you?") == "english"
    
    # Test Hindi detection
    assert detect_language("नमस्ते, कैसे हो?") == "hindi"
    
    # Test Hinglish detection
    assert detect_language("Kya kar rahe ho bhai?") == "hinglish"

def test_is_hinglish():
    assert is_hinglish("Kya scene hai?") == True
    assert is_hinglish("Hello World") == False
```

### Testing API Endpoints (test_api.py)
```python
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

def test_chat_endpoint():
    response = client.post(
        "/chat",
        json={
            "user_id": "test_user",
            "message": "Hello"
        }
    )
    assert response.status_code == 200
    assert "response" in response.json()
    assert "language" in response.json()
```

## Mock Data

### Sample User Data
```python
TEST_USERS = [
    {"user_id": "test_user_1", "preferred_language": "english"},
    {"user_id": "test_user_2", "preferred_language": "hindi"},
    {"user_id": "test_user_3", "preferred_language": "hinglish"}
]
```

### Sample Chat Messages
```python
TEST_MESSAGES = [
    {
        "user_id": "test_user_1",
        "message": "Hello",
        "expected_language": "english"
    },
    {
        "user_id": "test_user_2",
        "message": "नमस्ते",
        "expected_language": "hindi"
    },
    {
        "user_id": "test_user_3",
        "message": "Kya hal hai?",
        "expected_language": "hinglish"
    }
]
```

## Test Configuration

### pytest.ini
```ini
[pytest]
asyncio_mode = auto
testpaths = tests
python_files = test_*.py
python_classes = Test*
python_functions = test_*
```

### Test Database Configuration
```python
# test_config.py
TEST_DATABASE_PATH = "test_chat_history.db"
TEST_MEMORY_DB_PATH = "test_conversation_memory.db"
```

## Writing New Tests

1. **Unit Test Template**
```python
def test_new_feature():
    # Arrange
    input_data = "test_input"
    expected_output = "expected_result"
    
    # Act
    actual_output = feature_function(input_data)
    
    # Assert
    assert actual_output == expected_output
```

2. **API Test Template**
```python
def test_new_endpoint():
    # Arrange
    test_payload = {"key": "value"}
    
    # Act
    response = client.post("/endpoint", json=test_payload)
    
    # Assert
    assert response.status_code == 200
    assert response.json()["key"] == "expected_value"
```

## Test Coverage Requirements

- Minimum coverage requirement: 80%
- Critical components coverage: 90%
- API endpoints coverage: 100%

## Continuous Integration

### GitHub Actions Workflow
```yaml
name: Tests
on: [push, pull_request]
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - name: Set up Python
        uses: actions/setup-python@v2
        with:
          python-version: '3.8'
      - name: Install dependencies
        run: |
          pip install -r requirements.txt
          pip install pytest pytest-cov
      - name: Run tests
        run: pytest --cov=.
```

## Troubleshooting Tests

1. **Database Issues**
   - Ensure test databases are using separate files from production
   - Clean up test databases after tests
   - Use temporary directories for test files

2. **API Test Issues**
   - Check if the test client is properly configured
   - Verify mock data is correctly formatted
   - Ensure test environment variables are set

3. **Coverage Issues**
   - Use coverage reports to identify untested code
   - Add tests for edge cases
   - Include error handling tests

## Best Practices

1. **Test Organization**
   - Keep tests organized by component
   - Use clear, descriptive test names
   - Maintain test data separately

2. **Test Quality**
   - Test both success and failure cases
   - Include edge cases
   - Mock external dependencies

3. **Performance**
   - Keep tests focused and minimal
   - Use fixtures for common setup
   - Clean up resources after tests