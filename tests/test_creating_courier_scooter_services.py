import pytest
import requests
import allure

import helpers
from url import COURIER_REGISTRATIONS_URL


@allure.feature("Курьеры")
@allure.suite("Создание курьера")
class TestCreatingCourier:

    @allure.title("Создание курьера возвращает код 201")
    @allure.severity(allure.severity_level.BLOCKER)
    def test_create_courier_returns_code_201(self, clean_up_courier):
        with allure.step("Подготовка payload со случайными данными"):
            payload = {
                "login": helpers.generate_random_string(10),
                "password": helpers.generate_random_string(10),
                "firstName": helpers.generate_random_string(10)
            }

        with allure.step("Отправка POST-запроса на создание курьера"):
            response = requests.post(COURIER_REGISTRATIONS_URL, data=payload)

        clean_up_courier.append((payload.get("login"), payload.get("password")))

        with allure.step("Проверка кода ответа"):
            assert response.status_code == 201, f"Курьер не создан. Ожидался код 201, получен: {response.status_code} {response.reason}"
        

    @allure.title("Повторное создание курьера с теми же данными возвращает код 409")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_creating_two_identical_couriers_returns_conflict_code_409(self, register_new_courier, clean_up_courier):
        with allure.step("Подготовить payload с данными существующего курьера"):
            payload = register_new_courier

        with allure.step("Отправка POST-запроса на создание курьера с теми же данными"):
            response = requests.post(COURIER_REGISTRATIONS_URL, data=payload)     

        clean_up_courier.append((register_new_courier.get("login"), register_new_courier.get("password")))

        with allure.step("Проверка кода ответа"):
            assert response.status_code == 409


    @allure.title("Создание курьера с пустым полем {missing_field} возвращает код 400")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.parametrize("missing_field", ["login", "password"], ids=['Без поля "login"', 'Без поля "password"'])
    def test_create_courier_with_empty_required_field_returns_error_code_400(self, missing_field, clean_up_courier):
        with allure.step("Подготовка payload и очистить поле " + missing_field):
            payload = {
                "login": helpers.generate_random_string(10),
                "password": helpers.generate_random_string(10),
                "firstName": helpers.generate_random_string(10)
            }
            payload[missing_field] = ""

        with allure.step("Отправка POST-запроса на создание курьера"):
            response = requests.post(COURIER_REGISTRATIONS_URL, data=payload)

        with allure.step("Проверка кода ответа и сообщения"):
            assert response.status_code == 400 and response.json()['message'] == 'Недостаточно данных для создания учетной записи'


    @allure.title("Успешное создание курьера возвращает ok: true")
    @allure.severity(allure.severity_level.BLOCKER)
    def test_successful_request_creating_courier_returns_ok_true(self, clean_up_courier):
        with allure.step("Подготовка payload со случайными данными"):
            payload = {
                "login": helpers.generate_random_string(10),
                "password": helpers.generate_random_string(10),
                "firstName": helpers.generate_random_string(10)
            }

        with allure.step("Отправка POST-запроса на создание курьера"):
            response = requests.post(COURIER_REGISTRATIONS_URL, data=payload)

        clean_up_courier.append((payload["login"], payload["password"]))

        with allure.step("Проверка кода ответа и тела ответа"):
            assert response.status_code == 201 and response.json() == {'ok': True}


    @allure.title("Создание курьера без поля {deleted_field} возвращает сообщение об ошибке")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.parametrize("deleted_field", ["login", "password"], ids=['Нет поля "login"', 'Нет поля "password"'])
    def test_request_creating_courier_with_missing_one_of_fields_returns_error_message(self, deleted_field):
        with allure.step("Подготовка payload со случайными данными и удаление поля " + deleted_field):
            payload = {
                "login": helpers.generate_random_string(10),
                "password": helpers.generate_random_string(10),
                "firstName": helpers.generate_random_string(10)
            }
            del payload[deleted_field]

        with allure.step("Отправка POST-запроса на создание курьера"):
            response = requests.post(COURIER_REGISTRATIONS_URL, data=payload)

        with allure.step("Проверка сообщения об ошибке"):
            assert response.json()['message'] == 'Недостаточно данных для создания учетной записи'

  
    @allure.title("Создание курьера с существующим логином возвращает сообщение об ошибке")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_create_courier_with_existing_login_returns_error_message(self, register_new_courier, clean_up_courier):
        with allure.step("Подготовка payload с логином уже зарегистрированного курьера"):
            new_courier = register_new_courier
            payload = {
                "login": new_courier.get("login"),
                "password": helpers.generate_random_string(10),
                "firstName": helpers.generate_random_string(10)
            }

        with allure.step("Отправка POST-запроса на создание курьера"):
            response = requests.post(COURIER_REGISTRATIONS_URL, data=payload)

        clean_up_courier.append((payload["login"], payload["password"]))

        with allure.step("Проверка сообщения об ошибке"):
            assert response.json()['message'] == 'Этот логин уже используется. Попробуйте другой.'


