import pytest
import requests
import allure

from url import ORDER_CREATION_URL, ORDER_LIST_URL, GET_OREDER_BY_NUMBER


@allure.feature("Заказы")
@allure.suite("Создание заказа")
class TestOrderCreation:
    
    @allure.title("Создание заказа с цветами {color} возвращает код 201")
    @allure.severity(allure.severity_level.BLOCKER)
    @pytest.mark.parametrize("color", [["BLACK"], ["GREY"], ["BLACK", "GREY"], []], 
                             ids=["Цвет черный", "Цвет серый", "Цвета черный и серый", "Нет цвета"])
    def test_creating_order_with_or_without_specifying_colors_will_return_successful_code_201(self, color, clean_up_order):
        with allure.step(f"Подготовка payload с полем color {color}"):
            payload = {
                "firstName": "Naruto",
                "lastName": "Uchiha",
                "address": "Konoha, 142 apt.",
                "metroStation": "4",
                "phone": "+7 800 355 35 35",
                "rentTime": 5,
                "deliveryDate": "2027-06-06",
                "comment": "Saske, come back to Konoha",
                "color": color
            }

        with allure.step("Отправка POST-запроса на создание заказа"):
            response_creat_order = requests.post(ORDER_CREATION_URL, json=payload)

        with allure.step("Отправка GET-запроса на получение заказа и цвета в нем"):
            response_get_order = requests.get(GET_OREDER_BY_NUMBER, params={"t": response_creat_order.json()["track"]})
            returned_color = response_get_order.json()["order"]["color"]

        clean_up_order.append(response_creat_order.json()["track"])

        with allure.step("Проверка код ответа и цвет заказа"):
            assert response_creat_order.status_code == 201 and returned_color == color


    @allure.title("Создание заказа возвращает тело с track")
    @allure.severity(allure.severity_level.BLOCKER)
    def test_create_order_returns_body_with_track(self, clean_up_order):
        with allure.step("Подготовка payload"):
            payload = {
                "firstName": "Naruto",
                "lastName": "Uchiha",
                "address": "Konoha, 142 apt.",
                "metroStation": "4",
                "phone": "+7 800 355 35 35",
                "rentTime": 5,
                "deliveryDate": "2027-06-06",
                "comment": "Saske, come back to Konoha",
                "color": []
            }

        with allure.step("Отправка POST-запроса на создание заказа"):
            response = requests.post(ORDER_CREATION_URL, json=payload)

        clean_up_order.append(response.json()["track"])

        with allure.step("Проверка кода ответа и наличия в теле ответа track"):
            assert response.status_code== 201 and 'track' in response.json()


@allure.feature("Заказы")
@allure.suite("Список заказов")
class TestOrdersList:

    @allure.title("Список заказов возвращается в теле ответа")
    @allure.severity(allure.severity_level.NORMAL)
    def test_get_orders_list_returns_body_with_orders(self):
        with allure.step("Отправка GET-запроса на получение списка заказов"):
            response = requests.get(ORDER_LIST_URL)
            body = response.json()

        with allure.step("Проверка кода ответа и структуры тела ответа"):
            assert response.status_code == 200, f"Ожидался 200, получен {response.status_code}"
            assert "orders" in body, f"В теле ответа нет ключа 'orders': {list(body.keys())}"
            assert isinstance(body["orders"], list), \
                f"'orders' не список, а {type(body['orders']).__name__}"

