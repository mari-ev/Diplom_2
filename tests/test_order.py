# tests/test_order.py
import pytest
import allure
from methods.order_methods import OrderMethods
from ingredient_helper import IngredientHelper

@allure.feature("Заказы")
@allure.story("Создание заказа")
class TestOrderCreation:

    @allure.title("Создание заказа: проверка успешных сценариев")
    @pytest.mark.parametrize(
        ("test_case", "use_auth", "ingredients", "expected_status", "expected_success"),
        IngredientHelper.get_order_creation_scenarios_success()
    )
    def test_create_order_success(
        self, test_case, use_auth, ingredients, expected_status, expected_success, created_user
    ):
        @allure.step("Подготовка токена авторизации")
        def prepare_token():
            return created_user["access_token"] if use_auth else None

        @allure.step("Вызов API: создание заказа")
        def call_create_order(token, items):
            return OrderMethods.create_order(token=token, ingredients=items)

        token = prepare_token()
        response = call_create_order(token, ingredients)
        response_json = response.json()

        assert (
            response.status_code == expected_status
            and response_json.get("success") == expected_success
        ), (
            f"Сценарий '{test_case}' не прошёл: "
            f"ожидался статус {expected_status}/success={expected_success}, "
            f"получен статус {response.status_code}/success={response_json.get('success')}"
        )




    @allure.title("Создание заказа: проверка сценариев с ошибкой")
    @pytest.mark.parametrize(
        ("test_case", "use_auth", "ingredients", "expected_status", "expected_success", "expected_message"),
        IngredientHelper.get_order_creation_scenarios_errors()
    )
    def test_create_order_with_error_message(
        self, test_case, use_auth, ingredients, expected_status, expected_success, expected_message, created_user
    ):
        @allure.step("Подготовка токена авторизации")
        def prepare_token():
            return created_user["access_token"] if use_auth else None

        @allure.step("Вызов API: создание заказа")
        def call_create_order(token, items):
            return OrderMethods.create_order(token=token, ingredients=items)

        token = prepare_token()
        response = call_create_order(token, ingredients)
        response_json = response.json()

        assert (
            response.status_code == expected_status
            and response_json.get("success") == expected_success
            and response_json.get("message") == expected_message
        ), (
            f"Сценарий '{test_case}' не прошёл: "
            f"ожидался статус {expected_status}/success={expected_success}/message='{expected_message}', "
            f"получен статус {response.status_code}/success={response_json.get('success')}/message='{response_json.get('message')}'"
        )    


@allure.feature("Заказы")
@allure.story("Лента заказов")
class TestGetOrders:

    @allure.title("Авторизованный пользователь успешно получает ленту заказов")
    def test_get_orders_authorized(self, created_user):
        response = OrderMethods.get_orders(created_user["access_token"])
        data = response.json()

        assert (
            response.status_code == 200
            and data.get("success") is True
            and "orders" in data
            and isinstance(data["orders"], list)
            and "total" in data
            and "totalToday" in data
        ), (
            f"Получение ленты заказов авторизованным пользователем не прошло: "
            f"статус={response.status_code}, ответ={data}"
        )

    @allure.title("Неавторизованный пользователь получает 401 и сообщение об ошибке")
    def test_get_orders_unauthorized(self):
        response = OrderMethods.get_orders()
        data = response.json()

        assert (
            response.status_code == 401
            and data.get("success") is False
            and data.get("message") == "You should be authorised"
        ), (
            f"Неавторизованный доступ к ленте заказов не заблокирован корректно: "
            f"статус={response.status_code}, ответ={data}"
        )
