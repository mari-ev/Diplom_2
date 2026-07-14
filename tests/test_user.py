# tests/test_user.py
# Примечание для reviewer: по документации API для ошибок регистрации
# ожидается статус 400/409, но реальное поведение API — возврат статуса 403.
# Тесты написаны под фактическое поведение бэкенда.

import pytest
import allure
from helpers import generate_valid_user_data, generate_update_data
from data.data import ERROR_MESSAGES, LOGIN_INVALID_SCENARIOS
from methods.user_methods import UserMethods


@allure.feature("Пользователи")
class TestUserCreation:

    @allure.story("Создание пользователя")
    @allure.title("Успешное создание уникального пользователя — корректный ответ API")
    def test_create_unique_user_success(self):
        """
        Сценарий: создать уникального пользователя.
        Ожидаемое поведение: статус 200, success=True, в ответе есть данные пользователя.
        """
        user_data = generate_valid_user_data()

        response = UserMethods.create_user(
            email=user_data["email"],
            password=user_data["password"],
            name=user_data["name"],
        )
        data = response.json()
        created_user = data.get("user", {})

        assert (
            response.status_code == 200
            and data.get("success") is True
            and created_user.get("email") == user_data["email"]
            and created_user.get("name") == user_data["name"]
        ), (
            f"Не удалось успешно создать пользователя: "
            f"статус={response.status_code}, ответ={data}"
        )

    @allure.title("Попытка создать пользователя с уже существующим email — должна быть ошибка")
    def test_create_user_duplicate_email(self, created_user):
        """
        Попытка зарегистрировать пользователя с тем же email.
        
        ВАЖНО: по документации ожидается 400/409, API реально отдаёт 403 —
        тест написан под реальное поведение.
        """
        response = UserMethods.create_user(
            email=created_user["email"],
            password=created_user["password"],
            name=created_user["name"],
        )
        data = response.json()

        assert (
            response.status_code == 403
            and data.get("success") is False
            and data.get("message") == ERROR_MESSAGES["email_exists"]
        ), f"Не обнаружена ожидаемая ошибка при повторной регистрации: статус={response.status_code}, ответ={data}"

    @pytest.mark.parametrize(
        ("missing_field", "payload_override"),
        [
            ("email", {"email": None}),
            ("password", {"password": None}),
            ("name", {"name": None}),
        ],
    )
    @allure.story("Создание пользователя")
    @allure.title("Создание пользователя без обязательного поля — должна быть ошибка валидации")
    def test_create_user_missing_required_field(self, missing_field, payload_override):
        """
        Создание пользователя с пустым обязательным полем.
        Ориентируемся на реальное поведение API (статус 403).
        """
        base_data = generate_valid_user_data()
        payload = {
            "email": base_data["email"],
            "password": base_data["password"],
            "name": base_data["name"],
        }
        payload.update(payload_override)

        # Не удаляем None: метод UserMethods.create_user теперь умеет работать с None
        response = UserMethods.create_user(**payload)
        data = response.json()

        assert (
            response.status_code == 403
            and data.get("success") is False
            and data.get("message") == ERROR_MESSAGES["missing_fields"]
        ), (
            f"Нет ошибки валидации при отсутствии поля '{missing_field}': "
            f"статус={response.status_code}, ответ={data}"
        )


@allure.feature("Пользователи")
class TestUserLogin:

    @allure.story("Авторизация")
    @allure.title("Логин под существующим пользователем — успешный ответ")
    def test_login_existing_user(self, created_user):
        login_response = UserMethods.login_user(
            email=created_user["email"],
            password=created_user["password"],
        )
        response_json = login_response.json()

        assert (
            login_response.status_code == 200
            and response_json.get("success") is True
            and "accessToken" in response_json
            and "refreshToken" in response_json
        ), f"Логин не удался: {response_json}"

    @pytest.mark.parametrize(
        ("test_case", "email", "password", "expected_status", "expected_success", "expected_message"),
        LOGIN_INVALID_SCENARIOS,
    )
    @allure.story("Авторизация")
    @allure.title("Логин с неверными данными — корректная обработка ошибок")
    def test_login_invalid_credentials(self, test_case, email, password, expected_status, expected_success, expected_message):
        login_response = UserMethods.login_user(email=email, password=password)
        response_json = login_response.json()

        assert (
            login_response.status_code == expected_status
            and response_json.get("success") == expected_success
            and response_json.get("message") == expected_message
        ), (
            f"Сценарий '{test_case}' не прошёл: "
            f"ожидался статус {expected_status}/success={expected_success}/message='{expected_message}', "
            f"получен статус {login_response.status_code}/success={response_json.get('success')}/message='{response_json.get('message')}'"
        )


@allure.feature("Пользователи")
class TestUserData:

    @allure.story("Получение и обновление данных")
    @allure.title("Получение данных пользователя с токеном — успешный ответ")
    def test_get_user_info_authorized(self, created_user):
        response = UserMethods.get_user_info(created_user["access_token"])
        data = response.json()
        user = data.get("user", {})

        assert (
            response.status_code == 200
            and data.get("success") is True
            and user.get("email") == created_user["email"]
            and user.get("name") == created_user["name"]
        ), (
            f"Получение данных пользователя не удалось: "
            f"статус={response.status_code}, ответ={data}"
        )

    @allure.story("Получение и обновление данных")
    @allure.title("Обновление нескольких полей пользователя — успешный ответ")
    def test_update_multiple_fields_with_authorization(self, created_user):
        new_data = generate_update_data()

        update_response = UserMethods.update_user(
            token=created_user["access_token"],
            email=new_data["email"],
            name=new_data["name"],
        )
        response_json = update_response.json()
        updated_user = response_json["user"]

        assert (
            update_response.status_code == 200
            and response_json.get("success") is True
            and updated_user["email"] == new_data["email"]
            and updated_user["name"] == new_data["name"]
        ), f"Обновление данных не удалось: {response_json}"

    @pytest.mark.parametrize("field_to_update", ["email", "name"])
    @allure.story("Получение и обновление данных")
    @allure.title("Обновление отдельного поля пользователя — успешный ответ")
    def test_update_single_field_with_authorization(self, created_user, field_to_update):
        new_data = generate_update_data()
        payload = {field_to_update: new_data[field_to_update]}

        update_response = UserMethods.update_user(
            token=created_user["access_token"],
            **payload,
        )
        response_json = update_response.json()
        updated_user = response_json["user"]

        assert (
            update_response.status_code == 200
            and response_json.get("success") is True
            and updated_user[field_to_update] == new_data[field_to_update]
        ), (
            f"Обновление поля '{field_to_update}' не удалось: "
            f"ожидалось '{new_data[field_to_update]}', получено '{updated_user.get(field_to_update)}'"
        )

    @pytest.mark.parametrize("field_to_update", ["email", "name"])
    @allure.story("Получение и обновление данных")
    @allure.title("Обновление данных без авторизации — ошибка 401")
    def test_update_user_without_authorization(self, field_to_update):
        new_data = generate_update_data()

        update_response = UserMethods.update_user(
            token=None,
            **{field_to_update: new_data[field_to_update]},
        )
        response_json = update_response.json()

        assert (
            update_response.status_code == 401
            and response_json.get("success") is False
            and response_json.get("message") == ERROR_MESSAGES["unauthorized"]
        ), (
            f"Ошибка авторизации не обработана корректно при обновлении поля '{field_to_update}': "
            f"статус {update_response.status_code}, ответ {response_json}"
        )
