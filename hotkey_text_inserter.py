import pyperclip
import keyboard
import time
import sys
import json
import os

# Имя файла, где хранятся тексты и горячие клавиши
DATA_FILE = 'saved_texts.json'

def load_texts():
    """Загружает тексты и горячие клавиши из JSON файла."""
    if not os.path.exists(DATA_FILE):
        print(f"[{DATA_FILE}] не найден. Создаю файл по умолчанию.")
        default_data = {
            "texts": [
                {
                    "hotkey": "ctrl+alt+1",
                    "text": "Это текст по умолчанию для Ctrl+Alt+1. Отредактируйте 'saved_texts.json'!"
                },
                {
                    "hotkey": "ctrl+alt+2",
                    "text": "Это текст по умолчанию для Ctrl+Alt+2. Вы можете добавить больше записей."
                }
            ],
            "quit_hotkey": "ctrl+alt+q"
        }
        with open(DATA_FILE, 'w', encoding='utf-8') as f:
            json.dump(default_data, f, ensure_ascii=False, indent=2)
        print(f"[{DATA_FILE}] создан с текстами по умолчанию. Пожалуйста, отредактируйте его.")
        return default_data

    try:
        with open(DATA_FILE, 'r', encoding='utf-8') as f:
            data = json.load(f)
        print(f"[{DATA_FILE}] успешно загружен.")
        return data
    except json.JSONDecodeError as e:
        print(f"[Ошибка] Ошибка при чтении JSON файла '{DATA_FILE}': {e}")
        print("Пожалуйста, проверьте синтаксис JSON в файле.")
        sys.exit(1)
    except Exception as e:
        print(f"[Ошибка] Непредвиденная ошибка при загрузке '{DATA_FILE}': {e}")
        sys.exit(1)

def paste_specific_text_callback(text_to_paste, hotkey_triggered):
    """
    Функция, вызываемая при нажатии горячей клавиши.
    Копирует указанный текст в буфер обмена и имитирует вставку.
    """
    if not text_to_paste:
        print(f"[Буфер][{hotkey_triggered.upper()}] Нет текста для вставки (пустая строка).")
        return

    try:
        pyperclip.copy(text_to_paste)
        # Обрезаем для вывода, чтобы не загромождать консоль
        display_text = text_to_paste[:70] + "..." if len(text_to_paste) > 70 else text_to_paste
        print(f"[Буфер][{hotkey_triggered.upper()}] Вставляю текст (длина: {len(text_to_paste)} символов): '{display_text}'")

        # Имитируем нажатие Ctrl+V (Windows/Linux) или Cmd+V (macOS)
        if sys.platform == "darwin":  # macOS
            keyboard.send('command+v')
        else:  # Windows/Linux
            keyboard.send('ctrl+v')
        # Небольшая задержка, чтобы приложение успело обработать вставку
        time.sleep(0.05)
        # print("[Буфер] Текст вставлен.")
    except pyperclip.PyperclipException as e:
        print(f"[Ошибка] Не удалось получить доступ к буферу обмена: {e}")
        print("Возможно, у вас не установлен или не работает инструмент буфера обмена (например, xclip/xsel на Linux).")
    except Exception as e:
        print(f"[Ошибка] Произошла непредвиденная ошибка при вставке: {e}")

def quit_script_callback():
    """Функция для выхода из скрипта."""
    print("[Буфер] Завершение работы менеджера буфера обмена.")
    keyboard.unhook_all() # Отключаем все горячие клавиши
    sys.exit() # Завершаем скрипт

# --- Основная часть скрипта ---
if __name__ == "__main__":
    print("------------------------------------------")
    print(" Менеджер быстрых текстовых вставок ")
    print("------------------------------------------")

    config_data = load_texts()
    registered_hotkeys = []

    if "texts" in config_data and config_data["texts"]:
        print("Зарегистрированные горячие клавиши для вставки текстов:")
        for item in config_data["texts"]:
            hotkey = item.get("hotkey")
            text = item.get("text")
            if hotkey and text is not None:
                # Лямбда-функция с захватом переменных для корректной работы в цикле
                keyboard.add_hotkey(hotkey, lambda t=text, h=hotkey: paste_specific_text_callback(t, h))
                display_text_preview = text[:50] + "..." if len(text) > 50 else text
                print(f"  [{hotkey.upper()}]: '{display_text_preview}'")
                registered_hotkeys.append(hotkey)
            else:
                print(f"[Предупреждение] Пропущена запись без hotkey или text в {DATA_FILE}: {item}")
    else:
        print("[Предупреждение] Нет текстовых записей в 'texts' в 'saved_texts.json'.")


    quit_hotkey = config_data.get("quit_hotkey", "ctrl+alt+q") # Горячая клавиша выхода
    keyboard.add_hotkey(quit_hotkey, quit_script_callback)
    print(f"\nДля выхода из скрипта нажмите: [{quit_hotkey.upper()}]")
    print("------------------------------------------")
    print("Скрипт запущен и ожидает горячих клавиш...")

    # Держим скрипт активным, пока не будет нажата горячая клавиша выхода
    # или пока пользователь не закроет окно консоли.
    keyboard.wait(quit_hotkey) # Ожидаем нажатия горячей клавиши выхода
