import requests
import random
import string
import time

# Список слов (можно использовать тот же, что и выше)
COMMON_WORDS = [
    "apple", "banana", "cherry", "date", "elderberry", "fig", "grape", "honeydew",
    "kiwi", "lemon", "mango", "nectarine", "orange", "papaya", "quince", "raspberry",
    "strawberry", "tangerine", "ugli", "vanilla", "watermelon", "xigua", "yam", "zucchini",
    "blue", "green", "red", "yellow", "black", "white", "pink", "purple",
    "big", "small", "fast", "slow", "happy", "sad", "good", "bad",
    "home", "work", "play", "learn", "build", "create", "design", "develop",
    "code", "data", "web", "site", "app", "game", "tool", "service",
    "tech", "digital", "online", "cloud", "smart", "new", "pro", "super",
    "vision", "insight", "solution", "system", "platform", "agency", "studio",
    "group", "lab", "network", "store", "shop", "market", "deal", "offer",
    "free", "easy", "quick", "best", "top", "great", "awesome", "cool",
    "fun", "joy", "dream", "future", "world", "global", "universe", "planet",
    "city", "town", "village", "street", "road", "path", "way",
    "art", "music", "film", "book", "story", "news", "blog", "journal",
    "connect", "share", "link", "sync", "fusion", "nexus", "hub", "core",
    "spark", "ignite", "bloom", "grow", "evolve", "advance", "innovate"
]

PREFIXES = ["get", "my", "the", "a", "your", "go", "do", "try", "use", "find", "build", "create"]
SUFFIXES = ["now", "it", "app", "co", "corp", "ltd", "hub", "zone", "pro", "plus", "tech", "lab", "studio", "group"]

def generate_structured_domain_name(words_list, prefixes, suffixes, add_digits=True, digit_count=2):
    """
    Генерирует доменное имя со структурой: (префикс) + слово + (суффикс) + (цифры).
    """
    domain_name = ""
    structure_type = random.choice([1, 2, 3, 4]) # 1: слово, 2: префикс+слово, 3: слово+суффикс, 4: префикс+слово+суффикс

    if structure_type == 1:
        domain_name = random.choice(words_list)
    elif structure_type == 2:
        domain_name = random.choice(prefixes) + random.choice(words_list)
    elif structure_type == 3:
        domain_name = random.choice(words_list) + random.choice(suffixes)
    else: # structure_type == 4
        domain_name = random.choice(prefixes) + random.choice(words_list) + random.choice(suffixes)

    # Иногда добавляем цифры для уникальности
    if add_digits and random.random() < 0.4: # 40% шанс добавить цифры
        digits = ''.join(random.choice(string.digits) for _ in range(random.randint(1, digit_count)))
        domain_name += digits

        # Обрезаем, если слишком длинно (опционально, можно настроить)
    if len(domain_name) > 20:
        domain_name = domain_name[:20]

    return domain_name

def find_and_save_sites_v3(num_to_check, output_file="found_sites.txt", domains=('.com', '.net', '.org'),
                           word_list=COMMON_WORDS, prefixes_list=PREFIXES, suffixes_list=SUFFIXES):
    """
    Ищет доступные сайты путем генерации структурированных имен.
    """
    found_count = 0
    checked_names = set()
    print(
        f"Начинаем поиск доступных сайтов (структурированные имена). Будем искать до {num_to_check} уникальных доступных имен...")
    print(f"Сохраняем найденные сайты в файл: {output_file}")
    print(f"Будут проверяться домены: {', '.join(domains)}")
    print("-" * 30)

    with open(output_file, "a", encoding="utf-8") as f:
        while found_count < num_to_check:
            random_domain_name = generate_structured_domain_name(word_list, prefixes_list, suffixes_list)

            if random_domain_name not in checked_names:
                checked_names.add(random_domain_name)

                for domain in domains:
                    site_url = f"http://{random_domain_name}{domain}"

                    try:
                        response = requests.get(site_url, timeout=5, allow_redirects=True)
                        if response.status_code == 200:
                            print(f"Найден доступный сайт: {site_url}")
                            f.write(site_url + "\n")
                            found_count += 1
                            time.sleep(0.1)
                    except requests.exceptions.RequestException as e:
                        pass

                if len(checked_names) % 100 == 0 and len(checked_names) > 0:
                    print(
                        f"Проверено уникальных имен: {len(checked_names)}. Найдено доступных: {found_count}/{num_to_check}.")

                time.sleep(0.05)

    print("-" * 30)
    print(f"Поиск завершен. Найдено {found_count} доступных сайтов. Список сохранен в '{output_file}'.")

if __name__ == "__main__":
    # --- Параметры запуска (Вариант 2) ---
    TARGET_FOUND_SITES = 100
    OUTPUT_FILENAME = "accessible_websites_structured.txt"
    DOMAINS_TO_CHECK = ('.com', '.net', '.org', '.info', '.biz')

    find_and_save_sites_v3(TARGET_FOUND_SITES, OUTPUT_FILENAME, DOMAINS_TO_CHECK)