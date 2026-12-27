import pytest
import requests

import helpers
from url import COURIER_REGISTRATIONS_URL, COURIER_LOGIN_URL, CANCEL_ORDER_URL


# фикстура очистки - удаление тестовых курьеров
@pytest.fixture
def clean_up_courier():
    # тест сам создаёт курьеров и складывает пары (логин, пароль) в этот список
    couriers = []
    yield couriers
    for login, password in couriers:
        login_response = requests.post(
            COURIER_LOGIN_URL,
            data={"login": login, "password": password},
        )
        if login_response.status_code == 200:
            courier_id = login_response.json()["id"]
            requests.delete(f"{COURIER_REGISTRATIONS_URL}/{courier_id}")


# фикстура регистрации нового курьера
@pytest.fixture
def register_new_courier():

    # словарь с учеткой курьера для возврата из метода
    # со структурой:
    #   "login": "",
    #   "password": "",
    #   "first_name": ""
    credentials = {}

    # генерация логина, пароля и имени курьера
    login = helpers.generate_random_string(10)
    password = helpers.generate_random_string(10)
    first_name = helpers.generate_random_string(10)

    # собираем тело запроса
    payload = {
        "login": login,
        "password": password,
        "firstName": first_name
    }

    # отправляем запрос на регистрацию курьера и сохраняем ответ в переменную response
    response = requests.post(COURIER_REGISTRATIONS_URL, data=payload)

    # если регистрация прошла успешно (код ответа 201), добавляем в список логин и пароль курьера
    if response.status_code == 201:
        credentials["login"] = login
        credentials["password"] = password
        credentials["first_name"] = first_name
    else:
        raise ValueError( f'Регистрация нового пользователя не прошла! \
                         Код возврата {response.status_code}, ожидаемый код 201')

    return credentials

# фикстура очистки - удаление заказа
@pytest.fixture
def clean_up_order():
    orders = []
    yield orders
    for order_track in orders:
        response = requests.put(
            CANCEL_ORDER_URL,
            params={"track":  order_track}
        )
        # print(f'\n{response.status_code}')
        # print(response.json())
