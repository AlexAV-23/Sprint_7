import pytest
import requests
import allure

import helpers
from url import COURIER_REGISTRATIONS_URL, COURIER_LOGIN_URL


@allure.feature("Курьеры")
@allure.suite("Авторизация курьера")
class TestLoggingCourier:

    @allure.title("Авторизация курьера возвращает код 200")
    @allure.severity(allure.severity_level.BLOCKER)
    def test_login_courier_returns_success_code_200(self, register_new_courier, clean_up_courier):
        with allure.step("Подготовка payload из данных созданного курьера"):
            new_courier = register_new_courier
            payload = {
                "login": new_courier.get("login"),
                "password": new_courier.get("password")
            }

        with allure.step("Отправка POST-запроса на авторизацию"):
            response = requests.post(COURIER_LOGIN_URL, data=payload)
        
        clean_up_courier.append((payload["login"], payload["password"]))

        with allure.step("Проверка кода ответа"):
            assert response.status_code == 200


    @allure.title("Авторизация с пустым полем {missing_field} возвращает код 400")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.parametrize("missing_field", ["login", "password"], ids=['Без поля "login"', 'Без поля "password"'])
    def test_authorize_without_all_needed_required_fields_returns_error_code_400(self, missing_field, register_new_courier, clean_up_courier):
        with allure.step("Подготовка payload и очистка поля " + missing_field):
            new_courier = register_new_courier
            payload = {
                "login": new_courier.get("login"),
                "password": new_courier.get("password")
            }
            payload[missing_field] = ""

        with allure.step("Отправка POST-запроса на авторизацию"):
            response = requests.post(COURIER_LOGIN_URL, data=payload)

        clean_up_courier.append((new_courier["login"], new_courier["password"]))

        with allure.step("Проверка кода ответа"):
            assert response.status_code == 400


    @allure.title("Авторизация с некорректным {incorrect_field} возвращает сообщение об ошибке")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.parametrize("incorrect_field", ["login", "password"], ids=['Некорректный логин', 'Некорректный пароль'])
    def test_login_with_incorrect_credentials_returns_error_message(self, incorrect_field, register_new_courier, clean_up_courier):
        with allure.step("Подготовка payload и подмена поля " + incorrect_field):
            new_courier = register_new_courier
            payload = {
                "login": new_courier.get("login"),
                "password": new_courier.get("password")
            }
            payload[incorrect_field] = helpers.generate_random_string(10)
    
        with allure.step("Отправка POST-запроса на авторизацию"):
            response = requests.post(COURIER_LOGIN_URL, data=payload)

        clean_up_courier.append((new_courier["login"], new_courier["password"]))

        with allure.step("Проверка тела ответа: кода и сообщения ошибки"):
            assert response.json() == {'code': 404, 'message': 'Учетная запись не найдена'}


    @allure.title("Авторизация без поля {deleted_field} возвращает сообщение об ошибке")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.parametrize("deleted_field", ["login", "password"], ids=['Нет поля "login"', 'Нет поля "password"'])
    def test_login_courier_with_missing_one_of_fields_returns_error_message(self, deleted_field, register_new_courier, clean_up_courier):
        with allure.step("Подготовка payload и удаление поля " + deleted_field):
            new_courier = register_new_courier
            payload = {
                "login": new_courier.get("login"),
                "password": new_courier.get("password")
            }
            del payload[deleted_field]
        
        with allure.step("Отправка POST-запроса на авторизацию"):
            response = requests.post(COURIER_LOGIN_URL, data=payload)

        clean_up_courier.append((new_courier["login"], new_courier["password"]))

        with allure.step("Проверка сообщения об ошибке"):
            assert response.json()['message'] == 'Недостаточно данных для входа'


    @allure.title("Авторизация несуществующего курьера возвращает сообщение об ошибке")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_login_with_nonexistent_courier_returns_error_message(self, clean_up_courier):
        with allure.step("Подготовка payload со случайными данными"):
            payload = {
                "login": helpers.generate_random_string(10),
                "password": helpers.generate_random_string(10)
            }

        with allure.step("Отправка POST-запроса на авторизацию"):
            response = requests.post(COURIER_LOGIN_URL, data=payload)

        clean_up_courier.append((payload["login"], payload["password"]))

        with allure.step("Проверка тела ответа: кода и сообщения ошибки"):
            assert response.json() == {"code": 404, "message": "Учетная запись не найдена"}


    @allure.title("Успешная авторизация возвращает id курьера")
    @allure.severity(allure.severity_level.BLOCKER)
    def test_successful_request_login_returns_id(self, register_new_courier, clean_up_courier):
        with allure.step("Подготовка payload из данных созданного курьера"):
            new_courier = register_new_courier
            payload = {
                "login": new_courier.get("login"),
                "password": new_courier.get("password")
            }

        with allure.step("Отправка POST-запроса на авторизацию"):
            response = requests.post(COURIER_LOGIN_URL, data=payload)

        clean_up_courier.append((new_courier["login"], new_courier["password"]))

        with allure.step("Проверка наличия id в теле ответа"):
            assert 'id' in response.json()

