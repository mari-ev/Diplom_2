import requests
from config import ORDERS_ENDPOINT

class OrderMethods:
    @staticmethod
    def _make_headers(token):
        if not token:
            return {}
        token = token.strip()
        if not token.startswith("Bearer "):
            token = f"Bearer {token}"
        return {"Authorization": token}

    @staticmethod
    def create_order(token=None, ingredients=None):
        payload = {"ingredients": ingredients or []}
        return requests.post(
            ORDERS_ENDPOINT,
            json=payload,
            headers=OrderMethods._make_headers(token),
            timeout=10
        )

    @staticmethod
    def get_orders(token=None):
        return requests.get(
            ORDERS_ENDPOINT,
            headers=OrderMethods._make_headers(token),
            timeout=10
        )
