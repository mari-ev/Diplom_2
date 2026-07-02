import pytest
import requests
from config import API_BASE_URL
from methods.user_methods import UserMethods
from helpers import generate_valid_user_data


@pytest.fixture
def created_user():
    user_credentials = generate_valid_user_data()
    response = UserMethods.create_user(
        email=user_credentials["email"],
        password=user_credentials["password"],
        name=user_credentials["name"],
    )
    data = response.json()

    user_data = {
        "email": data.get("user", {}).get("email"),
        "password": user_credentials["password"],
        "name": data.get("user", {}).get("name"),
        "access_token": data.get("accessToken"),
        "refresh_token": data.get("refreshToken"),
        "api_response": data,
        "status_code": response.status_code,
    }

    yield user_data

    if user_data["access_token"]:
        headers = {"Authorization": user_data["access_token"]}
        requests.delete(f"{API_BASE_URL}/api/auth/user", headers=headers)
