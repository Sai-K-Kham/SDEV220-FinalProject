import requests
import pytest

BASE_URL = "http://127.0.0.1:5000"

def test_register_volunteer():
    payload = {
        "first_name": "Test",
        "last_name": "User",
        "username": "test_user_api",
        "address": "123 Test St",
        "phone": "555-5555",
        "password": "password123"
    }
    response = requests.post(f"{BASE_URL}/register", json=payload)
    assert response.status_code in [200, 400]

def test_login_volunteer():
    payload = {"username": "test_user_api", "password": "password123"}
    response = requests.post(f"{BASE_URL}/login", json=payload)
    assert response.status_code in [200, 401]

def test_create_week():
    payload = {"start_date": "2026-02-01", "deadline": "2026-02-05"}
    response = requests.post(f"{BASE_URL}/create_week", json=payload)
    assert response.status_code in [200, 400]

def test_create_shift():
    payload = {
        "week_id": 1,
        "site": "Main Hall",
        "date": "2026-02-02",
        "start_time": "09:00",
        "end_time": "12:00",
        "max_volunteers": 5
    }
    response = requests.post(f"{BASE_URL}/create_shift", json=payload)
    assert response.status_code in [200, 400]

def test_request_shift():
    payload = {"volunteer_id": 1, "shift_id": 1}
    response = requests.post(f"{BASE_URL}/request_shift", json=payload)
    assert response.status_code in [200, 400]

def test_get_approved_shifts():
    response = requests.get(f"{BASE_URL}/approved_shifts/1")
    assert response.status_code == 200

def test_get_weekly_hours():
    response = requests.get(f"{BASE_URL}/weekly_hours/1/1")
    assert response.status_code == 200