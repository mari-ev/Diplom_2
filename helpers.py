import requests
from faker import Faker

fake = Faker()

def generate_valid_user_data():
    """Генерирует данные для создания пользователя."""
    return {
        "email": fake.email(),
        "password": fake.password(
            length=8,
            special_chars=True,
            digits=True,
            upper_case=True,
            lower_case=True
        ),
        "name": fake.name()
    }

def generate_update_data(**overrides):
    """
    Генерирует данные для обновления пользователя.
    :param overrides: возможность переопределить любые поля
    """
    data = {
        "email": fake.email(),
        "name": fake.name()
    }
    data.update(overrides)
    return data

def get_update_single_field_scenarios():
    """Возвращает сценарии для теста обновления одного поля."""
    return [
        ("email", fake.email()),
        ("name", fake.name())
    ]



def get_available_ingredient_ids():
    """Получает ID ингредиентов из API без обработки ошибок."""
    INGREDIENTS_ENDPOINT = "https://stellarburgers.education-services.ru/api/ingredients"
    response = requests.get(INGREDIENTS_ENDPOINT)
    data = response.json().get("data", [])
    return [item["_id"] for item in data if "_id" in item]

def generate_invalid_ingredient_hash():
    """Генерирует невалидный хеш ингредиента."""
    return "invalid_hash_" + fake.uuid4()[:8]

def get_order_creation_scenarios():
    """
    Возвращает сценарии для тестирования создания заказа согласно документации API.
    """
    valid_ids = get_available_ingredient_ids()
    invalid_hash = generate_invalid_ingredient_hash()

    return [
        # Сценарий 1: с авторизацией и ингредиентами (успех)
        ("authorized_with_ingredients", True, valid_ids[:2], 200, True, None),
        # Сценарий 2: без авторизации
        ("unauthorized_with_ingredients", False, valid_ids[:2], 401, False, "Authorization required"),
        # Сценарий 3: с авторизацией, но без ингредиентов
        ("authorized_no_ingredients", True, [], 400, False, "Ingredient ids must be provided"),
        # Сценарий 4: с неверным хешем ингредиентов
        ("authorized_invalid_ingredients", True, [invalid_hash], 500, False, None)
    ]
