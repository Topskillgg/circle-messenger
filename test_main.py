from fastapi.testclient import TestClient
from main import app
import pytest

client = TestClient(app)

@pytest.fixture
def get_access_token():
    response = client.post("/login", data={'username': 'testuser_1', 'password': '123'})
    data = response.json()
    token = data['access_token']
    headers = {"Authorization": f"Bearer {token}"}
    return headers

def test_register():
    response = client.post("/register", json={"username": "testuser_1", "password": "123"})
    data = response.json()
    print("STATUS:", response.status_code)   # выводим статус
    print("BODY:", data)   
    assert response.status_code == 200 and 'user' in data

def test_login():
    response = client.post("/login", data={'username': 'testuser_1', 'password': '123'})
    data = response.json()
    token = data['access_token']
    print("STATUS:", response.status_code)   # выводим статус
    print("BODY:", data)   
    assert response.status_code == 200 and 'access_token' in data and token != ''
    
    
def test_create_room(get_access_token):
    response = client.post('/rooms',headers=get_access_token, json={"title": 'Mai'})
    data = response.json()
    print("STATUS:", response.status_code)   # выводим статус
    print("BODY:", data)   
    assert response.status_code == 200 and 'Room_id' in data and 'invite_code' in data
    
def test_send_message(get_access_token):
    response = client.post("/rooms/1/messages", headers=get_access_token,json={'text': "Hello"} )
    data= response.json()
    print("STATUS:", response.status_code)   # выводим статус
    print("BODY:", data)  
    assert response.status_code == 200 and 'Message_id' in data
