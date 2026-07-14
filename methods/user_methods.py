# methods/user_methods.py
import requests
from config import API_BASE_URL

class UserMethods:
    @staticmethod
    def create_user(email, password, name=None):
        payload = {"email": email, "password": password}
        if name:
            payload["name"] = name
        response = requests.post(
            f"{API_BASE_URL}/api/auth/register",
            json=payload
        )
        return response

    @staticmethod
    def login_user(email, password):
        payload = {"email": email, "password": password}
        response = requests.post(
            f"{API_BASE_URL}/api/auth/login",
            json=payload
        )
        return response

    @staticmethod
    def update_user(token, email=None, name=None):
        """Обновляет данные пользователя (PATCH-запрос)."""
        url = f"{API_BASE_URL}/api/auth/user"
        headers = {"Authorization": token}
        payload = {}
        if email is not None:
            payload["email"] = email
        if name is not None:
            payload["name"] = name

        response = requests.patch(url, headers=headers, json=payload)
        return response

    @staticmethod
    def get_user_info(token):
        """
        Получает данные пользователя (GET-запрос).
        Обязательно передаёт токен в заголовке Authorization.
        """
        url = f"{API_BASE_URL}/api/auth/user"
        headers = {"Authorization": token}
        response = requests.get(url, headers=headers)
        return response
