import requests
from bs4 import BeautifulSoup
import re
import argparse
from urllib.parse import urlparse, urljoin

def extract_info_from_url(url, max_depth=2, visited_urls=None, current_depth=0):
    """
    Извлекает информацию (номера телефонов, адреса электронной почты) с веб-сайта и его страниц.

    Args:
        url (str): URL для начала сканирования.
        max_depth (int): Максимальная глубина сканирования (количество переходов по ссылкам).
        visited_urls (set): Множество посещенных URL для предотвращения зацикливания.
        current_depth (int): Текущая глубина сканирования.

    Returns:
        dict: Словарь с найденной информацией (номера, почты) или None в случае ошибки.
    """

    if visited_urls is None:
        visited_urls = set()

    if url in visited_urls or current_depth > max_depth:
        return None

    visited_urls.add(url)
    results = {"phone_numbers": set(), "emails": set()}

    try:
        response = requests.get(url, timeout=10) # Добавляем timeout для избежания зависания
        response.raise_for_status()  # Проверяем HTTP статус код (200-299)

        soup = BeautifulSoup(response.content, "html.parser")

        # Поиск номеров телефонов (расширенное регулярное выражение)
        phone_matches = re.findall(
            r"""
            (?:
                \+?               # Может начинаться с +
                (?:[1-9]\d{0,2})? # Код страны (опционально)
                [-.\s]?          # Разделитель (-, ., пробел, или ничто)
            )?
            (?:
                \(?             # Может начинаться с (
                (\d{3,4})       # Код города или оператора связи
                \)?             # Может заканчиваться )
                [-.\s]?          # Разделитель
            )
            (\d{3})             # Первая часть номера
            [-.\s]?              # Разделитель
            (\d{2,4})            # Вторая часть номера
            [-.\s]?              # Разделитель
            (\d{2,4})            # Третья часть номера
            """,
            response.text,
            re.VERBOSE,
        )
        for match in phone_matches:
            # Форматирование номера
            phone_number = "".join(filter(str.isdigit, "".join(match))) # Удаляем нецифровые символы
            if len(phone_number) >= 7:  # Проверка на минимальную длину номера
                results["phone_numbers"].add(phone_number)

        # Поиск адресов электронной почты
        email_matches = re.findall(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}", response.text)
        results["emails"].update(email_matches)

        # Рекурсивный поиск по ссылкам на странице, если глубина не превышена
        if current_depth < max_depth:
            for link in soup.find_all("a", href=True):
                href = link["href"]
                absolute_url = urljoin(url, href)
                parsed_url = urlparse(absolute_url)
                if parsed_url.netloc == urlparse(url).netloc:  # Проверяем, что ссылка на том же домене
                    recursive_results = extract_info_from_url(
                        absolute_url, max_depth, visited_urls, current_depth + 1
                    )
                    if recursive_results:
                        results["phone_numbers"].update(recursive_results["phone_numbers"])
                        results["emails"].update(recursive_results["emails"])

        return results

    except requests.exceptions.RequestException as e:
        print(f"Ошибка при запросе к {url}: {e}")
        return None
    except Exception as e: # Ловим все остальные исключения
        print(f"Ошибка при обработке {url}: {e}")
        return None


def main():
    """
    Основная функция для обработки аргументов и вывода результатов.
    """
    parser = argparse.ArgumentParser(description="Поиск информации (номера, почты) на веб-сайте.")
    parser.add_argument("url", help="URL для сканирования.")
    parser.add_argument("-d", "--depth", type=int, default=2, help="Глубина сканирования (количество переходов по ссылкам). По умолчанию: 2.")
    args = parser.parse_args()

    print(f"Сканирование {args.url}...")
    results = extract_info_from_url(args.url, args.depth)

    if results:
        if results["phone_numbers"]:
            print("Найденные номера телефонов:")
            for number in results["phone_numbers"]:
                print(f"  {number}")
        else:
            print("Номера телефонов не найдены.")

        if results["emails"]:
            print("Найденные адреса электронной почты:")
            for email in results["emails"]:
                print(f"  {email}")
        else:
            print("Адреса электронной почты не найдены.")
    else:
        print("Не удалось получить информацию с указанного URL.")


if __name__ == "__main__":
    main()
