import pytest
import json
from app import create_app

@pytest.fixture
def client():
    """Create test client"""
    app = create_app('testing')
    with app.test_client() as client:
        yield client

def test_health_check(client):
    """Test health check endpoint"""
    response = client.get('/api/refactoring/health')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert data['status'] == 'healthy'
    assert data['service'] == 'EduCode Refactoring Model'

def test_index(client):
    """Test index endpoint"""
    response = client.get('/')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert 'EduCode' in data['message']

def test_analyze_code_missing_data(client):
    """Test analysis with missing code"""
    response = client.post('/api/refactoring/analyze',
                          json={},
                          content_type='application/json')
    assert response.status_code == 400
    data = json.loads(response.data)
    assert 'error' in data

def test_analyze_code_empty_code(client):
    """Test analysis with empty code"""
    response = client.post('/api/refactoring/analyze',
                          json={'code': '   '},
                          content_type='application/json')
    assert response.status_code == 400

def test_hint_missing_fields(client):
    """Test hint with missing required fields"""
    response = client.post('/api/refactoring/hint',
                          json={'code': 'test'},
                          content_type='application/json')
    assert response.status_code == 400
    data = json.loads(response.data)
    assert 'Missing required field' in data['error']

def test_hint_invalid_step(client):
    """Test hint with invalid step number"""
    response = client.post('/api/refactoring/hint',
                          json={
                              'code': 'test',
                              'issueType': 'LongMethod',
                              'currentStep': 0,
                              'totalSteps': 5
                          },
                          content_type='application/json')
    assert response.status_code == 400

def test_validate_missing_fields(client):
    """Test validation with missing fields"""
    response = client.post('/api/refactoring/validate',
                          json={'originalCode': 'test'},
                          content_type='application/json')
    assert response.status_code == 400

# Note: Tests that actually call Gemini API are commented out
# because they require a valid API key and make real API calls
# Uncomment these when testing with valid credentials

# def test_analyze_code_success(client):
#     """Test successful code analysis"""
#     test_code = """
#     public class Animal {
#         private String name;
#         
#         public String getName() {
#             return name;
#         }
#     }
#     """
#     
#     response = client.post('/api/refactoring/analyze',
#                           json={'code': test_code, 'language': 'java'},
#                           content_type='application/json')
#     
#     assert response.status_code == 200
#     data = json.loads(response.data)
#     assert data['success'] == True
#     assert 'data' in data

if __name__ == '__main__':
    pytest.main([__file__, '-v'])
