import pytest
from httpx import AsyncClient
from main import app  # Assurez-vous que votre application FastAPI est importée correctement
from fastapi import status

@pytest.mark.asyncio
async def test_jwt_authentication():
    async with AsyncClient(app=app, base_url="http://test") as ac:
        response = await ac.post("/auth/login", json={"username": "testuser", "password": "testpass"})
        assert response.status_code == status.HTTP_200_OK
        assert "access_token" in response.json()
        assert response.json()["token_type"] == "bearer"

@pytest.mark.asyncio
async def test_oauth2_authentication():
    async with AsyncClient(app=app, base_url="http://test") as ac:
        response = await ac.post("/auth/oauth2", json={"provider": "google", "token": "valid_oauth_token"})
        assert response.status_code == status.HTTP_200_OK
        assert "access_token" in response.json()
        assert response.json()["token_type"] == "bearer"

@pytest.mark.asyncio
async def test_multiple_sessions():
    async with AsyncClient(app=app, base_url="http://test") as ac:
        tokens = []
        for _ in range(5):
            response = await ac.post("/auth/login", json={"username": "testuser", "password": "testpass"})
            assert response.status_code == status.HTTP_200_OK
            tokens.append(response.json()["access_token"])
        
        # Attempting a 6th session should fail or replace the oldest session
        response = await ac.post("/auth/login", json={"username": "testuser", "password": "testpass"})
        assert response.status_code == status.HTTP_200_OK
        new_token = response.json()["access_token"]
        assert new_token not in tokens or len(set(tokens)) == 5

@pytest.mark.asyncio
async def test_login_response_time():
    async with AsyncClient(app=app, base_url="http://test") as ac:
        response = await ac.post("/auth/login", json={"username": "testuser", "password": "testpass"})
        assert response.elapsed.total_seconds() <= 2

@pytest.mark.asyncio
async def test_invalid_login():
    async with AsyncClient(app=app, base_url="http://test") as ac:
        response = await ac.post("/auth/login", json={"username": "wronguser", "password": "wrongpass"})
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
        assert "detail" in response.json()

@pytest.mark.asyncio
async def test_token_validation():
    async with AsyncClient(app=app, base_url="http://test") as ac:
        response = await ac.post("/auth/login", json={"username": "testuser", "password": "testpass"})
        token = response.json()["access_token"]
        
        # Validate token
        response = await ac.get("/protected-route", headers={"Authorization": f"Bearer {token}"})
        assert response.status_code == status.HTTP_200_OK

        # Invalidate token
        response = await ac.post("/auth/logout", headers={"Authorization": f"Bearer {token}"})
        assert response.status_code == status.HTTP_200_OK

        # Try accessing protected route with invalidated token
        response = await ac.get("/protected-route", headers={"Authorization": f"Bearer {token}"})
        assert response.status_code == status.HTTP_401_UNAUTHORIZED