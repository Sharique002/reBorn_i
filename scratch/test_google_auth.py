import asyncio
import os
import unittest
from unittest.mock import patch, MagicMock
from fastapi.testclient import TestClient
from dotenv import load_dotenv

# Set env vars before importing app
os.environ["DATABASE_URL"] = "sqlite+aiosqlite:///./reborn_dev.db"
os.environ["GOOGLE_CLIENT_ID"] = "test-client-id"

from app.main import app
from app.config.settings import get_settings

class TestGoogleAuth(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)

    @patch("app.api.auth.google_id_token.verify_oauth2_token")
    def test_google_login_new_user(self, mock_verify):
        # Mock Google token payload for a brand new user
        mock_verify.return_value = {
            "sub": "mock-google-id-12345",
            "email": "new_google_user@example.com",
            "name": "New Google User",
            "picture": "https://example.com/avatar.png"
        }

        response = self.client.post(
            "/api/v1/auth/google",
            json={"id_token": "mock-token-xyz"}
        )
        print("New user response:", response.status_code, response.json())
        self.assertEqual(response.status_code, 200)
        self.assertIn("access_token", response.json())

    @patch("app.api.auth.google_id_token.verify_oauth2_token")
    def test_google_login_existing_user_link(self, mock_verify):
        # First, register an email user locally
        register_response = self.client.post(
            "/api/v1/auth/register",
            json={
                "email": "existing_user@example.com",
                "password": "Password@123",
                "full_name": "Existing User"
            }
        )
        print("Register existing user response:", register_response.status_code)

        # Now login with Google using the same email
        mock_verify.return_value = {
            "sub": "mock-google-id-67890",
            "email": "existing_user@example.com",
            "name": "Existing User",
            "picture": "https://example.com/avatar.png"
        }

        response = self.client.post(
            "/api/v1/auth/google",
            json={"id_token": "mock-token-xyz"}
        )
        print("Existing user link response:", response.status_code, response.json())
        self.assertEqual(response.status_code, 200)

    @patch("app.api.auth.google_id_token.verify_oauth2_token")
    def test_google_login_dual_audience(self, mock_verify):
        mock_verify.return_value = {
            "sub": "mock-google-id-99999",
            "email": "dual_audience_user@example.com",
            "name": "Dual Audience User",
        }
        response = self.client.post(
            "/api/v1/auth/google",
            json={"id_token": "mock-token-xyz"}
        )
        self.assertEqual(response.status_code, 200)
        call_args = mock_verify.call_args
        audience_passed = call_args.kwargs.get("audience")
        self.assertIn("1099257070394-0tgfppgcs01o9fjthqg4qj56rf8odrcq.apps.googleusercontent.com", audience_passed)

if __name__ == "__main__":
    unittest.main()
