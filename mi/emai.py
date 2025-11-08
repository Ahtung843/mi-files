
import socket
import re
import argparse
import subprocess

def get_ip_from_domain(domain):
    """
    Получает IP-адрес домена.

    Args:
        domain (str): Доменное имя.

    Returns:
        str: IP-адрес, или None, если произошла ошибка.
    """
    try:
        ip_address = socket.gethostbyname(domain)
        return ip_address
    except socket.gaierror:
        print(f"Ошибка: Не удалось получить IP-адрес для домена {domain}")
        return None


def reverse_dns_lookup(ip_address):
    """
    Выполняет обратный DNS-поиск для IP-адреса.

    Args:
        ip_address (str): IP-адрес.

    Returns:
        list: Список доменных имен, связанных с IP-адресом, или пустой список в случае ошибки.
    """
    try:
        hostname, _, _ = socket.gethostbyaddr(ip_address)  # Возвращает (hostname, aliases, addresses)
        return [hostname]  # Возвращаем только hostname
    except socket.herror:
        # Если обратный поиск не удался (не найдены записи PTR)
        return []
    except Exception as e: # Catch any other possible errors
        print(f"Ошибка при обратном DNS-поиске для {ip_address}: {e}")
        return []


def subdomain_brute_force(domain, wordlist_path="subdomains-top1mil-5000.txt", threads=10):
    """
    Выполняет брутфорс поддоменов с использованием `dnsrecon` (или, если он недоступен, другого метода).
    Для работы требуется установить dnsrecon (pip install dnsrecon) или другой инструмент для перебора поддоменов.

    Args:
        domain (str): Доменное имя.
        wordlist_path (str): Путь к файлу со списком слов для перебора поддоменов.
        threads (int): Количество потоков для использования при сканировании.

    Returns:
        set: Множество найденных поддоменов, или None, если произошла ошибка.
    """
    try:
        # Пробуем использовать dnsrecon
        command = ["dnsrecon", "-d", domain, "-t", "brute", "-w", wordlist_path, "-t", "brute", "-j", "json", "-p", str(threads)] # -j json, -p потоки
        result = subprocess.run(command, capture_output=True, text=True, check=True) # Используем check=True для обработки ошибок

        output = result.stdout
        # Парсинг JSON, чтобы получить поддомены
        try:
             import json
             json_output = json.loads(output)
             subdomains = set()
             for record in json_output.get('records', []):
                if 'name' in record:
                     subdomains.add(record['name'])
             return subdomains
        except (json.JSONDecodeError, KeyError) as e:
            print(f"Ошибка при парсинге JSON от dnsrecon: {e}")
            print(f"Вывод dnsrecon: {output}")
            return None # Если не удается распарсить JSON, возвращаем None
    except FileNotFoundError:
        print("Ошибка: dnsrecon не найден. Установите dnsrecon (pip install dnsrecon).")
        return None
    except subprocess.CalledProcessError as e:
        print(f"Ошибка при выполнении dnsrecon: {e}")
        print(f"Вывод dnsrecon (stderr): {e.stderr}")
        return None


def get_related_domains_with_shodan(ip_address, shodan_api_key=None):
    """
    Ищет домены, связанные с IP-адресом, используя Shodan API.  Необходим ключ API Shodan.

    Args:
        ip_address (str): IP-адрес.
        shodan_api_key (str, optional): Ключ API Shodan.  Если не предоставлен, функция не выполнится.

    Returns:
        set: Множество найденных доменов, или None в случае ошибки.
    """
    if not shodan_api_key:
        print("Предупреждение: Для использования Shodan API требуется ключ API.  Укажите ключ API при запуске.")
        return None

    try:
        import shodan
        api = shodan.Shodan(shodan_api_key)
        results = api.host(ip_address)
        domains = set()
        for item in results.get('data', []):  # Поиск в структуре данных Shodan
            if 'ssl' in item and 'cert' in item['ssl'] and 'subject' in item['ssl']['cert'] and 'CN' in item['ssl']['cert']['subject']: # Проверка наличия нужных ключей
                domain = item['ssl']['cert']['subject']['CN']
                domains.add(domain)

        return domains
    except ImportError:
        print("Ошибка: Не удалось импортировать shodan. Установите shodan (pip install shodan).")
        return None
    except shodan.exception.APIError as e:
        print(f"Ошибка Shodan API: {e}")
        return None
    except Exception as e:
        print(f"Ошибка при запросе Shodan: {e}")
        return None



def get_all_domains(target):
    """
    Получает все домены, связанные с целевым доменом или IP-адресом.

    Args:
        target (str): Доменное имя или IP-адрес.

    Returns:
        set: Множество найденных доменов.
    """
    all_domains = set()
    ip_address = None

    # Получаем IP, если указан домен
    if re.match(r"^\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}$", target): #Проверка, является ли target IP
        ip_address = target
    else:
        ip_address = get_ip_from_domain(target)

    if not ip_address:
        return all_domains # Возвращаем пустой set, если не получили IP

    # 1. Обратный DNS-поиск
    domains_from_reverse_dns = reverse_dns_lookup(ip_address)
    all_domains.update(domains_from_reverse_dns)

    # 2. Поиск поддоменов (брутфорс)
    if re.match(r"^[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$", target): #Проверка, является ли target домен
        subdomains = subdomain_brute_force(target)
        if subdomains:
            all_domains.update(subdomains)

    return all_domains



def main():
    """
    Основная функция для обработки аргументов и вывода результатов.
    """
    parser = argparse.ArgumentParser(description="Поиск доменов, связанных с доменом или IP-адресом.")
    parser.add_argument("target", help="Доменное имя или IP-адрес для сканирования.")
    parser.add_argument("--shodan_api_key", help="Ключ API Shodan (опционально).") # Добавлено

    args = parser.parse_args()

    print(f"Поиск доменов, связанных с {args.target}...")
    all_domains = get_all_domains(args.target)

    if all_domains:
        print("Найденные домены:")
        for domain in all_domains:
            print(f"  {domain}")
    else:
        print("Домены не найдены.")

    # Поиск доменов с помощью Shodan (если предоставлен ключ API)
    if args.shodan_api_key and re.match(r"^\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}$", args.target):  # Shodan только для IP
        shodan_domains = get_related_domains_with_shodan(args.target, args.shodan_api_key)
        if shodan_domains:
            print("\nДомены, найденные с помощью Shodan:")
            for domain in shodan_domains:
                print(f"  {domain}")

if __name__ == "__main__":
    main()
