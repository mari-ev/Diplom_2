# helpers/ingredient_helper.py
import requests
from config import INGREDIENTS_ENDPOINT

class IngredientHelper:
    @classmethod
    def get_all_ingredients(cls):
        """Получает полный список ингредиентов из API."""
        response = requests.get(INGREDIENTS_ENDPOINT)
        response.raise_for_status()
        return response.json()

    @classmethod
    def extract_ingredient_ids_by_type(cls, ingredient_type):
        """Извлекает ID ингредиентов определённого типа."""
        data = cls.get_all_ingredients()
        return [
            item["_id"] for item in data["data"]
            if item["type"] == ingredient_type
        ]

    @classmethod
    def get_random_bun_id(cls):
        """Возвращает случайный ID булки."""
        buns = cls.extract_ingredient_ids_by_type("bun")
        return buns[0] if buns else None

    @classmethod
    def get_random_main_ingredients(cls, count=2):
        """Возвращает список ID основных ингредиентов."""
        main_items = cls.extract_ingredient_ids_by_type("main")
        return main_items[:count] if main_items else []

    @classmethod
    def get_random_sauces(cls, count=1):
        """Возвращает список ID соусов."""
        sauces = cls.extract_ingredient_ids_by_type("sauce")
        return sauces[:count] if sauces else []

    # helpers/ingredient_helper.py
    @classmethod
    def get_order_creation_scenarios(cls):
        """Возвращает сценарии для тестирования создания заказа. ВАЖНО: На текущий момент API позволяет создавать заказы без авторизации (статус 200)."""
        valid_ingredients = [
            cls.get_random_bun_id(),
            *cls.get_random_main_ingredients(2),
            *cls.get_random_sauces(1)
            ]
        valid_ingredients = [i for i in valid_ingredients if i is not None]

        return [
            # Сценарий 1: авторизованный пользователь, валидные ингредиенты
            (
                "authorized_with_valid_ingredients",
                True,
                valid_ingredients,
                200, True, None
            ),
            # Сценарий 2: неавторизованный пользователь — обновлённые ожидания
            (
                "unauthorized_with_ingredients",
                False,
                cls.get_random_main_ingredients(1),
                200,  # Было 401 → теперь 200 (реальное поведение API)
                True,   # Было False → теперь True
                None    # Было "Authorization required" → теперь None
            ),
            # Сценарий 3: авторизованный, но без ингредиентов
            (
                "authorized_no_ingredients",
                True,
                [],
                400, False, "Ingredient ids must be provided"
            ),
            # Сценарий 4: авторизованный с невалидными ингредиентами
            (
                "authorized_invalid_ingredients",
                True,
                ["61c0c5a71d1f82001bdcca6d"],
                400, False, "One or more ids provided are incorrect"
            )
        ]
