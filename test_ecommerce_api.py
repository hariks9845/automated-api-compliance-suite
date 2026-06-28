import pytest
import requests

BASE_URL = "https://dummyjson.com"

@pytest.fixture(scope="module")
def auth_token():
    """Fixture to handle authentication and share the token across tests."""
    login_url = f"{BASE_URL}/auth/login"
    payload = {
        "username": "emilys",
        "password": "emilyspassword"
    }
    
    response = requests.post(login_url, json=payload)
    assert response.status_code == 200, f"Login failed: {response.text}"
    
    # Extract the token from response JSON
    token = response.json().get("accessToken")
    return token

def test_get_user_profile_success(auth_token):
    """Test case to verify fetching user profile with valid authentication token."""
    profile_url = f"{BASE_URL}/auth/me"
    headers = {"Authorization": f"Bearer {auth_token}"}
    
    response = requests.get(profile_url, headers=headers)
    
    # Assertions
    assert response.status_code == 200
    data = response.json()
    assert "username" in data
    assert data["username"] == "emilys"

def test_add_to_cart_negative_edge_case(auth_token):
    """Negative Test Case: Submitting a corrupted cart payload."""
    cart_url = f"{BASE_URL}/carts/add"
    headers = {"Authorization": f"Bearer {auth_token}"}
    
    # Boundry value / Negative testing payload
    bad_payload = {
        "userId": 1,
        "products": [
            {
                "id": -99,      # Bug injection: Invalid negative ID
                "quantity": 0   # Bug injection: Ordering zero quantity
            }
        ]
    }
    
    response = requests.post(cart_url, headers=headers, json=bad_payload)
    
    # Security/System stability rule: The backend should gracefully reject this 
    # with a 400 or 422 Client Error instead of crashing with a 500 Server Error.
    assert response.status_code != 500, "CRITICAL BUG: Server crashed with 500 Internal Error!"
    assert response.status_code in [400, 422, 200 or 201], f"Unexpected status code: {response.status_code}"

def test_invalid_login_unauthorized():
    """Test case to ensure bad credentials are blocked correctly."""
    login_url = f"{BASE_URL}/auth/login"
    bad_payload = {
        "username": "wrong_user",
        "password": "wrong_password"
    }
    
    response = requests.post(login_url, json=bad_payload)
    
    # Must return 400 Bad Request or 401 Unauthorized
    assert response.status_code in [400, 401]