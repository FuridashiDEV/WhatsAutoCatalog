import os
import io
import time
import requests
import pyperclip
import random
import schedule
from xml.etree import ElementTree as ET
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.keys import Keys
from selenium.common.exceptions import TimeoutException
from io import BytesIO
from PIL import Image

pyperclip.set_clipboard("xclip")  # или "xsel", если "xclip" не работает
# Конфигурации
CHROME_DRIVER_PATH = "/usr/local/bin/chromedriver"
YML_URL = "https://24opt-sklad.ru/bitrix/catalog_export/export_ziV.xml"
GROUP_NAME = "Тест 1с"
QR_CODE_PATH = "/opt/whatsapp-bot/qr_code.png"
MESSAGE_SIGNATURE = "Подпись к сообщениям"

# Настройки Chrome
options = Options()
options.add_argument("--headless")
options.add_argument("--disable-gpu")
options.add_argument("--no-sandbox")
options.add_argument("--disable-dev-shm-usage")
options.add_argument("--window-size=1920,1080")
service = Service(CHROME_DRIVER_PATH)


def save_error_screenshot(driver):
    """Сохранение скриншота ошибки для диагностики."""
    screenshot_path = "/opt/whatsapp-bot/error_screenshot.png"
    driver.save_screenshot(screenshot_path)
    print(f"Скриншот сохранён для диагностики: {screenshot_path}")


def authorize_whatsapp(driver):
    """Авторизация в WhatsApp Web через QR-код."""
    driver.get("https://web.whatsapp.com/")
    print("Сканируйте QR-код, чтобы авторизоваться в WhatsApp Web.")
    try:
        WebDriverWait(driver, 60).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, "canvas"))
        )
        driver.save_screenshot(QR_CODE_PATH)
        print(f"QR-код сохранен: {QR_CODE_PATH}")
    except Exception as e:
        print(f"Ошибка ожидания QR-кода: {e}")


import xml.etree.ElementTree as ET
import requests

def fetch_products_from_yml(yml_url):
    """Загружает продукты из YML-файла по указанному URL."""
    try:
        response = requests.get(yml_url)
        response.raise_for_status()

        # Парсинг YML-файла
        tree = ET.ElementTree(ET.fromstring(response.content))
        root = tree.getroot()

        products = []
        for offer in root.findall(".//offer"):
            product = {
                "name": offer.findtext("name"),
                "price": offer.findtext("price"),
                "sizes": [size.text for size in offer.findall(".//size")] if offer.find("sizes") else [],
                "url": offer.findtext("url").replace(".eu", ".ru") if offer.findtext("url") else None,
                "image_url": offer.findtext("picture").replace(".eu", ".ru") if offer.findtext("picture") else None,
            }
            products.append(product)

        print(f"Загружено {len(products)} продуктов из YML.")
        return products
    except Exception as e:
        print(f"Ошибка загрузки YML-файла: {e}")
        return []

def save_qr_code_screenshot(driver):
    """
    Сохраняет скриншот QR-кода для авторизации.
    """
    try:
        print("Ожидание появления QR-кода...")
        WebDriverWait(driver, 30).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, "canvas"))
        )
        screenshot_path = "/opt/whatsapp-bot/qr_code.png"
        driver.save_screenshot(screenshot_path)
        print(f"QR-код сохранен: {screenshot_path}")
    except Exception as e:
        print(f"Ошибка сохранения QR-кода: {e}")

def copy_image_from_website(driver, image_url):
    """
    Открывает веб-страницу с изображением и копирует его в буфер обмена.
    """
    try:
        print("Открываем страницу с изображением...")
        driver.get(image_url)

        # Находим изображение на странице
        image_element = WebDriverWait(driver, 30).until(
            EC.presence_of_element_located((By.TAG_NAME, "img"))
        )

        # Копируем изображение с помощью контекстного меню
        actions = ActionChains(driver)
        actions.context_click(image_element).perform()
        time.sleep(1)
        actions.send_keys(Keys.ARROW_DOWN).send_keys(Keys.ENTER).perform()
        print("Изображение скопировано в буфер обмена.")
        return True
    except Exception as e:
        print(f"Ошибка копирования изображения: {e}")
        return False


def send_message(driver, group_name, product):
    try:
        print("Ищем группу...")
        search_box = WebDriverWait(driver, 30).until(
            EC.presence_of_element_located((By.XPATH, '//div[@contenteditable="true" and @data-tab="3"]'))
        )
        search_box.click()
        search_box.clear()
        search_box.send_keys(group_name)
        time.sleep(2)
        search_box.send_keys(Keys.ENTER)

        # Формируем текст сообщения
        print("Формируем текст сообщения...")
        message_box = WebDriverWait(driver, 30).until(
            EC.presence_of_element_located((By.XPATH, '//div[@contenteditable="true" and @data-tab="10"]'))
        )
        message_parts = [
            f"*{product['name']}*",
            f"Цена: {product['price']} руб.",
            f"Доступные размеры: {', '.join(product['sizes']) if product['sizes'] else 'Размеры отсутствуют'}",
            f"[Ссылка на товар]({product['url']})",
            f"С нами можно связаться по номеру +7(996)183-56-21 и на нашем сайте"
        ]
        message_box.click()
        for part in message_parts:
            message_box.send_keys(part)
            message_box.send_keys(Keys.SHIFT, Keys.ENTER)
            message_box.send_keys(Keys.SHIFT, Keys.ENTER)
        print("Текст сообщения добавлен.")

        # Проверяем наличие изображения
        if product.get("image_url"):
            print("Скачиваем изображение...")
            image_url = product["image_url"]
            image_save_path = f"/tmp/{os.path.basename(image_url)}"
            response = requests.get(image_url, stream=True)
            if response.status_code == 200:
                with open(image_save_path, 'wb') as file:
                    file.write(response.content)
                print(f"Изображение успешно сохранено: {image_save_path}")
            else:
                print("Не удалось скачать изображение.")
                image_save_path = None
        else:
            print("Изображение не найдено в данных товара. Сообщение будет отправлено без изображения.")
            image_save_path = None

        # Прикрепляем изображение, если оно есть
        if image_save_path:
            print("Прикрепляем изображение...")
            attach_button = WebDriverWait(driver, 30).until(
                EC.presence_of_element_located((By.XPATH, '//span[@data-icon="plus"]'))
            )
            attach_button.click()

            photo_video_button = WebDriverWait(driver, 30).until(
                EC.presence_of_element_located((By.XPATH, '//div[contains(@class, "x1i64zmx x1emribx")]'))
            )
            photo_video_button.click()

            image_input = WebDriverWait(driver, 30).until(
                EC.presence_of_element_located((By.XPATH, '//input[@accept="image/*,video/mp4,video/3gpp,video/quicktime"]'))
            )
            image_input.send_keys(image_save_path)
            time.sleep(2)

            # Отправляем сообщение с изображением
            print("Отправляем сообщение с изображением...")
            send_button = WebDriverWait(driver, 30).until(
                EC.presence_of_element_located((By.XPATH, '//span[@data-icon="send"]'))
            )
            send_button.click()
            print("Сообщение с изображением успешно отправлено.")
        else:
            # Отправляем только текстовое сообщение
            print("Отправляем текстовое сообщение...")
            message_box.send_keys(Keys.ENTER)
            print("Текстовое сообщение успешно отправлено.")
    except Exception as e:
        print(f"Ошибка отправки сообщения: {e}")
        save_error_screenshot(driver)


def individual_distribution(driver, group_name, products):
    """
    Индивидуальная рассылка карточек товаров с форматированием текста.
    """
    print("Начинаем индивидуальную рассылку карточек товаров...")

    for product in products:
        try:
            print(f"Обрабатываем товар: {product['name']}")

            # Формируем текстовые части сообщения
            message_parts = [
                f"*{product['name']}*",
                f"Цена: {product['price']} руб.",
                f"Доступные размеры: {', '.join(product['sizes']) if product['sizes'] else 'Размеры отсутствуют'}",
                f"[Ссылка на товар]({product['url']})",
                f"С нами можно связаться по номеру +7(996)183-56-21 и на нашем сайте!"
            ]

            # Переход в нужный чат
            print("Ищем группу...")
            search_box = WebDriverWait(driver, 30).until(
                EC.presence_of_element_located((By.XPATH, '//div[@contenteditable="true" and @data-tab="3"]'))
            )
            search_box.click()
            search_box.clear()
            search_box.send_keys(group_name)
            time.sleep(2)
            search_box.send_keys(Keys.ENTER)

            # Ввод сообщения
            print("Вставляем текстовое сообщение...")
            message_box = WebDriverWait(driver, 30).until(
                EC.presence_of_element_located((By.XPATH, '//div[@contenteditable="true" and @data-tab="10"]'))
            )
            message_box.click()
            for part in message_parts:
                message_box.send_keys(part)
                message_box.send_keys(Keys.SHIFT, Keys.ENTER)
                message_box.send_keys(Keys.SHIFT, Keys.ENTER)
            print("Текст сообщения добавлен.")

            # Прикрепляем изображение, если есть
            if product.get("image_url"):
                print("Прикрепляем изображение...")
                image_url = product["image_url"]
                image_save_path = f"/tmp/{os.path.basename(image_url)}"
                response = requests.get(image_url, stream=True)
                if response.status_code == 200:
                    with open(image_save_path, 'wb') as file:
                        file.write(response.content)
                    print(f"Изображение успешно сохранено: {image_save_path}")

                    # Прикрепляем изображение
                    attach_button = WebDriverWait(driver, 30).until(
                        EC.presence_of_element_located((By.XPATH, '//span[@data-icon="plus"]'))
                    )
                    attach_button.click()

                    photo_video_button = WebDriverWait(driver, 30).until(
                        EC.presence_of_element_located((By.XPATH, '//div[contains(@class, "x1i64zmx x1emribx")]'))
                    )
                    photo_video_button.click()

                    image_input = WebDriverWait(driver, 30).until(
                        EC.presence_of_element_located((By.XPATH, '//input[@accept="image/*,video/mp4,video/3gpp,video/quicktime"]'))
                    )
                    image_input.send_keys(image_save_path)
                    time.sleep(2)
                else:
                    print("Не удалось скачать изображение.")
            
            # Отправляем сообщение
            print("Отправляем сообщение...")
            message_box.send_keys(Keys.ENTER)
            print("Сообщение успешно отправлено.")

            # Задержка между сообщениями
            time.sleep(5)
        except Exception as e:
            print(f"Ошибка при обработке товара {product['name']}: {e}")
            save_error_screenshot(driver)


def group_distribution(driver, group_name, products):
    """
    Групповая рассылка 5 товаров за раз.
    """
    print("Начинаем групповую рассылку...")

    # Группируем продукты по 5
    for i in range(0, len(products), 5):
        product_group = products[i:i + 5]

        try:
            # Формируем текст для 5 товаров
            messages = []
            for product in product_group:
                message_parts = [
                    f"*{product['name']}*",
                    f"Цена: {product['price']} руб.",
                    f"[Ссылка на товар]({product['url']})"
                ]
                messages.append("\n".join(message_parts))

            # Финальное сообщение
            message = "\n\n".join(messages) + f"\n\nС нами можно связаться по номеру +7(996)183-56-21 и на нашем сайте!"

            # Переход в нужный чат
            print("Ищем группу...")
            search_box = WebDriverWait(driver, 30).until(
                EC.presence_of_element_located((By.XPATH, '//div[@contenteditable="true" and @data-tab="3"]'))
            )
            search_box.click()
            search_box.clear()
            search_box.send_keys(group_name)
            time.sleep(2)
            search_box.send_keys(Keys.ENTER)

            # Ввод текстового сообщения
            print("Вставляем текстовое сообщение...")
            message_box = WebDriverWait(driver, 30).until(
                EC.presence_of_element_located((By.XPATH, '//div[@contenteditable="true" and @data-tab="10"]'))
            )
            message_box.click()
            for part in message.split("\n"):
                message_box.send_keys(part)
                message_box.send_keys(Keys.SHIFT, Keys.ENTER)
                message_box.send_keys(Keys.SHIFT, Keys.ENTER)
            print("Текст сообщения добавлен.")

            # Прикрепляем изображения для каждого продукта
            for product in product_group:
                if product.get("image_url"):
                    print(f"Прикрепляем изображение для {product['name']}...")
                    image_url = product["image_url"]
                    image_save_path = f"/tmp/{os.path.basename(image_url)}"
                    response = requests.get(image_url, stream=True)
                    if response.status_code == 200:
                        with open(image_save_path, 'wb') as file:
                            file.write(response.content)
                        print(f"Изображение успешно сохранено: {image_save_path}")

                        attach_button = WebDriverWait(driver, 30).until(
                            EC.presence_of_element_located((By.XPATH, '//span[@data-icon="plus"]'))
                        )
                        attach_button.click()

                        photo_video_button = WebDriverWait(driver, 30).until(
                            EC.presence_of_element_located((By.XPATH, '//div[contains(@class, "x1i64zmx x1emribx")]'))
                        )
                        photo_video_button.click()

                        image_input = WebDriverWait(driver, 30).until(
                            EC.presence_of_element_located((By.XPATH, '//input[@accept="image/*,video/mp4,video/3gpp,video/quicktime"]'))
                        )
                        image_input.send_keys(image_save_path)
                        time.sleep(2)
                    else:
                        print(f"Не удалось скачать изображение для {product['name']}.")
            
            # Отправляем сообщение
            print("Отправляем сообщение...")
            message_box.send_keys(Keys.ENTER)
            print("Сообщение успешно отправлено.")

            # Задержка между отправками
            time.sleep(5)
        except Exception as e:
            print(f"Ошибка при обработке группы товаров: {e}")
            save_error_screenshot(driver)


import random

def main():
    """Основная логика бота."""
    print("Запуск WhatsApp Web Bot...")
    driver = webdriver.Chrome(service=service, options=options)

    # Авторизация
    authorize_whatsapp(driver)

    # Ожидание авторизации
    print("Ожидание авторизации в WhatsApp...")
    try:
        WebDriverWait(driver, 60).until(
            EC.presence_of_element_located((By.XPATH, '//div[@id="pane-side"]'))
        )
        print("Авторизация успешна! Ожидаем синхронизацию...")
        time.sleep(10)  # Уменьшил время ожидания для тестов
    except Exception as e:
        print(f"Ошибка ожидания авторизации: {e}")
        driver.quit()
        return

    # Загрузка товаров из YML
    products = fetch_products_from_yml(YML_URL)

    # Проверяем, есть ли товары
    if not products:
        print("Не удалось загрузить товары из YML.")
        driver.quit()
        return

    # Выбираем случайный товар
    random_product = random.choice(products)

    # Отправляем сообщение с этим товаром
    send_message(driver, GROUP_NAME, random_product)

    # Основной цикл
    schedule.every(4).hours.do(individual_distribution, driver, products)
    schedule.every().day.at("08:00").do(group_distribution, driver, products)

    print("Бот работает. Ожидаем расписанные задачи...")
    while True:
        schedule.run_pending()
        time.sleep(1)

if __name__ == "__main__":
    main()

