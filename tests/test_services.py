import pytest
from unittest.mock import MagicMock, patch
from fastapi import HTTPException
from services.auth_service import AuthService
from models.user import User
from datetime import datetime, timedelta
import jwt

# Constants for testing
SECRET_KEY = "testsecret"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

# Mock user data
mock_user = User(id=1, username="testuser", hashed_password="hashedpassword")

# Helper function to create a JWT token
def create_jwt_token(data: dict, expires_delta: timedelta = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

@pytest.fixture
def auth_service():
    return AuthService()

def test_generate_jwt_token(auth_service):
    token = auth_service.generate_jwt_token(mock_user)
    assert token is not None
    decoded_token = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    assert decoded_token["sub"] == str(mock_user.id)

def test_authenticate_user_success(auth_service):
    with patch('services.auth_service.verify_password', return_value=True):
        user = auth_service.authenticate_user("testuser", "password")
        assert user is not None
        assert user.username == "testuser"

def test_authenticate_user_failure(auth_service):
    with patch('services.auth_service.verify_password', return_value=False):
        user = auth_service.authenticate_user("testuser", "wrongpassword")
        assert user is None

def test_get_user_from_token_success(auth_service):
    token = create_jwt_token({"sub": str(mock_user.id)})
    with patch('services.auth_service.get_user', return_value=mock_user):
        user = auth_service.get_user_from_token(token)
        assert user is not None
        assert user.id == mock_user.id

def test_get_user_from_token_expired(auth_service):
    expired_token = create_jwt_token({"sub": str(mock_user.id)}, expires_delta=timedelta(seconds=-1))
    with pytest.raises(HTTPException) as excinfo:
        auth_service.get_user_from_token(expired_token)
    assert excinfo.value.status_code == 401

def test_get_user_from_token_invalid(auth_service):
    with pytest.raises(HTTPException) as excinfo:
        auth_service.get_user_from_token("invalidtoken")
    assert excinfo.value.status_code == 401

def test_oauth2_login(auth_service):
    with patch('services.auth_service.oauth2_login', return_value=mock_user):
        user = auth_service.oauth2_login("oauth2token")
        assert user is not None
        assert user.username == "testuser"