# data.py

# Ожидаемые сообщения об ошибках
ERROR_MESSAGES = {
    "unauthorized": "You should be authorised",
    "email_exists": "User already exists",
    "missing_fields": "Email, password and name are required fields",
    "incorrect_credentials": "email or password are incorrect"
}

# Статические данные для негативных тестов
INVALID_UPDATE_PARAMS = {
    "without_token": {
        "token": None,
        "email": "new@email.com",
        "name": "New Name"
    },
    "invalid_email": {
        "token": "valid_token",
        "email": "invalid-email",
        "name": "Valid Name"
    }
}

# Фиксированные сценарии для параметризации логина с неверными данными
LOGIN_INVALID_SCENARIOS = [
    ("invalid_email", "wrong@email.com", "correct_password", 401, False, ERROR_MESSAGES["incorrect_credentials"]),
    ("invalid_password", "correct@email.com", "wrong_password", 401, False, ERROR_MESSAGES["incorrect_credentials"]),
    ("missing_email", "", "correct_password", 401, False, ERROR_MESSAGES["incorrect_credentials"]),
    ("missing_password", "correct@email.com", "", 401, False, ERROR_MESSAGES["incorrect_credentials"])
]
