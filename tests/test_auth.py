"""Tests for OAuth2 authentication system."""
import pytest
from httpx import AsyncClient, ASGITransport
from app.main import app


@pytest.mark.asyncio
async def test_root_endpoint():
    """Test root endpoint returns 200."""
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert data["message"] == "OAuth2 Login System"
        assert data["docs"] == "/docs"


@pytest.mark.asyncio
async def test_register_new_user():
    """Test registering a new user."""
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        # Use a unique email to avoid conflicts
        response = await client.post(
            "/auth/register",
            json={
                "email": "newuser@example.com",
                "password": "newpassword123",
                "full_name": "New User"
            }
        )
        assert response.status_code == 201
        data = response.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"


@pytest.mark.asyncio
async def test_login_correct_credentials():
    """Test login with correct credentials returns token."""
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.post(
            "/auth/token",
            data={
                "username": "test@example.com",
                "password": "testpassword"
            }
        )
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"


@pytest.mark.asyncio
async def test_login_wrong_password():
    """Test login with wrong password returns 401."""
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.post(
            "/auth/token",
            data={
                "username": "test@example.com",
                "password": "wrongpassword"
            }
        )
        assert response.status_code == 401
        data = response.json()
        assert data["detail"] == "Incorrect username or password"


@pytest.mark.asyncio
async def test_get_me_with_valid_token():
    """Test /auth/me with valid token returns user info."""
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        # First, login to get token
        login_response = await client.post(
            "/auth/token",
            data={
                "username": "test@example.com",
                "password": "testpassword"
            }
        )
        assert login_response.status_code == 200
        token = login_response.json()["access_token"]
        
        # Now test /auth/me
        response = await client.get(
            "/auth/me",
            headers={"Authorization": f"Bearer {token}"}
        )
        assert response.status_code == 200
        data = response.json()
        assert data["email"] == "test@example.com"
        assert data["full_name"] == "Test User"
        assert data["is_active"] is True


@pytest.mark.asyncio
async def test_get_me_without_token():
    """Test /auth/me without token returns 401."""
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.get("/auth/me")
        assert response.status_code == 401
        data = response.json()
        assert data["detail"] == "Not authenticated"


@pytest.mark.asyncio
async def test_register_duplicate_email():
    """Test registering with duplicate email returns 400."""
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.post(
            "/auth/register",
            json={
                "email": "test@example.com",
                "password": "somepassword",
                "full_name": "Another User"
            }
        )
        assert response.status_code == 400
        data = response.json()
        assert data["detail"] == "Email already registered"


@pytest.mark.asyncio
async def test_login_nonexistent_user():
    """Test login with non-existent user returns 401."""
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.post(
            "/auth/token",
            data={
                "username": "nonexistent@example.com",
                "password": "somepassword"
            }
        )
        assert response.status_code == 401
        data = response.json()
        assert data["detail"] == "Incorrect username or password"
