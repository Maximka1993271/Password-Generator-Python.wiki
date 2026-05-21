# 🔐 Secure Pass Pro v4.0

**Secure Pass Pro** — профессиональный генератор и менеджер паролей с открытым исходным кодом. Поддерживает Windows, macOS и Linux.

**Автор:** Максим Мельников  
**Лицензия:** MIT (бесплатно)  
**GitHub:** https://github.com/Maximka1993271/Password-Generator-Python

---

## 📋 Оглавление

- [🚀 Быстрый старт](#-быстрый-старт)
- [👤 Генератор имён](#-генератор-имён)
- [🔐 Генерация паролей](#-генерация-паролей)
- [🔒 Безопасность](#-безопасность)
- [🗄️ База паролей](#-база-паролей)
- [🎨 Интерфейс и настройки](#-интерфейс-и-настройки)
- [📁 Работа с файлами](#-работа-с-файлами)
- [⌨️ Горячие клавиши](#-горячие-клавиши)
- [🏗️ Модульная архитектура](#-модульная-архитектура)
- [🔧 Установка и запуск](#-установка-и-запуск)
- [📦 Сборка из исходников](#-сборка-из-исходников)
- [❓ Часто задаваемые вопросы](#-часто-задаваемые-вопросы)
- [📝 Лицензия](#-лицензия)

---

## 🚀 Быстрый старт

1. Скачайте `SecurePassPro.exe` из раздела [Releases](https://github.com/Maximka1993271/Password-Generator-Python/releases)
2. Запустите файл — установка не требуется
3. При первом запуске мастер-пароль не требуется (можно установить позже)

---

## 👤 Генератор имён

**Новая функция!** Генератор имён для различных целей.

### Режимы генерации

| Режим | Описание | Пример |
|-------|----------|--------|
| **SAMP RP** | Имена для ролевых игр | `Александр_Иванов` |
| **Email адрес** | Генерация email с транслитерацией | `ivanov.petr123@gmail.com` |
| **Игровой ник** | Крутые ники с префиксами | `xX_Killer_Xx` |
| **Крутой ник** | Стильные имена | `UltraHunter` |
| **Красивый ник** | Эстетичные имена | `Luna` |
| **Короткий (3-5)** | Краткие имена | `Max`, `Alex` |
| **Длинный (8+)** | Полные имена | `Alexander` |
| **Случайный** | Любой тип из списка | случайный выбор |

### Настройки

| Настройка | Варианты |
|-----------|----------|
| **Пол** | Мужской / Женский / Случайный |
| **Язык** | Русский / English |
| **Разделитель** | ДА (_) / НЕТ |
| **Количество** | от 1 до 10 имён за раз |

### Особенности

- 🎲 **Неоновая рамка** — визуальный эффект вокруг окна
- 📋 **Копирование всего** — одним кликом скопировать все результаты
- 🗑️ **Очистка** — быстрая очистка поля результата
- 🎯 **Анимация** — плавная анимация неоновых рамок

---

## 🔐 Генерация паролей

### Параметры генерации (8 опций)

| Параметр | Описание |
|----------|----------|
| ✅ Заглавные буквы | A-Z |
| ✅ Строчные буквы | a-z |
| ✅ Цифры | 0-9 |
| ✅ Специальные символы | `!@#$%^&*()_+-=[]{}|;:,.<>?/~` |
| ✅ Исключение похожих | i, l, 1, I, O, 0 |
| ✅ Исключение неоднозначных | `{}[]()/\\'\"`~,;:.<>` |
| ✅ Минимум 1 из каждой | Гарантирует все выбранные типы |
| ✅ Защита от повторов | Без одинаковых символов подряд |

### Длина пароля

- **Диапазон:** 4-64 символа
- **Управление:** Ползунок с шагом 1

### Оценка стойкости

| Цвет | Уровень | Энтропия | Время взлома |
|------|---------|----------|--------------|
| 🔴 Красный | Слабый | < 40 бит | Секунды |
| 🟠 Оранжевый | Средний | 40-60 бит | Дни |
| 🟡 Жёлтый | Средний | 60-80 бит | Годы |
| 🟢 Зелёный | Надёжный | > 80 бит | Столетия |

---

## 🔒 Безопасность

| Защита | Технология | Уровень |
|--------|------------|---------|
| Мастер-пароль | Argon2id + PBKDF2 fallback | 🔒 High |
| Шифрование БД | AES-256-GCM + SQLCipher | 🔒 High |
| Аппаратное шифрование | Windows DPAPI | 🔒 High |
| Очистка памяти | ctypes.memset | 🔒 High |
| Secure Clipboard | Windows API (5-кратная перезапись) | 🔒 High |
| Rate Limiting | 3 ошибки → 5 сек, 5 ошибок → 30 сек | 🔒 High |
| Подпись обновлений | RSA-PSS | 🔒 High |
| Целостность файлов | HMAC-SHA256 | 🔒 High |
| Анти-отладка | IsDebuggerPresent, VM detection | 🔒 Medium |
| Фильтрация логов | Автоудаление паролей | 🔒 High |

---

## 🗄️ База паролей

### Возможности

| Функция | Описание |
|---------|----------|
| **Безлимитное хранилище** | Сохраняйте сколько угодно паролей |
| **Полное шифрование** | Шифруются и label, и password |
| **Поиск в реальном времени** | По метке |
| **Редактирование** | Изменение метки и пароля |
| **Копирование одним кликом** | Пароль копируется в буфер |
| **Удаление с подтверждением** | Защита от случайного удаления |
| **SQLCipher** | Полное шифрование всей БД (опционально) |

### Формат хранения
data/
├── passwords.db # SQLite база (зашифрована)
├── config.json # Настройки программы
├── master.key # Хеш мастер-пароля (Argon2id)
├── db.salt # Соль для шифрования (32 байта)
├── machine.id # UUID для fallback ключа
└── sqlcipher.salt # Соль для SQLCipher (32 байта)


---

## 🎨 Интерфейс и настройки

### Главное окно

**Левая панель (настройки пароля):**
- Ползунок длины (4-64 символа)
- 8 чекбоксов выбора символов
- Поле пароля с кнопкой показа/скрытия
- Индикатор стойкости (звёзды + описание)

**Правая панель (меню):**
- 12 кнопок с анимацией и цветовой индикацией

### Настройки программы

| Раздел | Настройки |
|--------|-----------|
| **Дизайн** | Язык (RU/EN/UA), Тема (Системная/Светлая/Тёмная), RGB подсветка (Вкл/Выкл), Скорость RGB (Медленная/Нормальная/Быстрая), Толщина RGB (Тонкая/Средняя/Толстая), Размер шрифта (10-20), Скругление углов (0-25) |
| **Безопасность** | Мастер-пароль (Установка/Удаление), Автоблокировка (Вкл/Выкл, 1-60 минут), Таймаут буфера (10-120 секунд) |
| **Общие** | Звук (Вкл/Выкл), Автосохранение (Вкл/Выкл) |

### Цветовая схема кнопок

| Кнопка | Цвет | HEX |
|--------|------|-----|
| Сгенерировать | 🟢 Изумрудный | `#00C853` |
| **Генератор имён** | 🔴 Малиновый | `#E91E63` |
| Копировать пароль | 🔵 Голубой | `#00B0F0` |
| Сохранить в файл | 🟣 Фиолетовый | `#9C27B0` |
| Открыть файл | 🟠 Оранжевый | `#FF9800` |
| QR-код | 🔴 Малиновый | `#E91E63` |
| История | 🟡 Золотой | `#FFC107` |
| База паролей | 🔷 Синий | `#2196F3` |
| Проверить утечки | 🔴 Красно-оранжевый | `#FF5722` |
| Обновить программу | 🟢 Бирюзовый | `#009688` |
| Настройки | ⚙️ Серый | `#607D8B` |
| О программе | 🔘 Тёмно-серый | `#455A64` |

### Цветовая индикация переключателей

| Элемент | Включено | Выключено |
|---------|----------|-----------|
| RGB подсветка | 🟢 Зелёный | 🔴 Красный |
| Звук | 🟢 Зелёный | 🔴 Красный |
| Автоблокировка | 🟢 Зелёный | 🔴 Красный |
| Автосохранение | 🟢 Зелёный | 🔴 Красный |
| Мастер-пароль | 🟢 Установить | 🔴 Удалить |

---

## 📁 Работа с файлами

### Форматы экспорта

| Формат | Расширение | Описание |
|--------|------------|----------|
| Текстовый файл | `.txt` | Обычный текстовый файл |
| Файл пароля | `.key` | Специальный формат |
| Лог-файл | `.log` | Формат логов |
| PDF документ | `.pdf` | С поддержкой кириллицы |

### Контроль целостности

- HMAC-SHA256 контрольные суммы
- Проверка при открытии файла
- Защита от подмены данных

---

## ⌨️ Горячие клавиши

| Клавиша | Действие |
|---------|----------|
| `F5` | Сгенерировать новый пароль |
| `Ctrl+C` | Копировать пароль в буфер |
| `Ctrl+S` | Сохранить пароль в файл |
| `Ctrl+O` | Открыть пароль из файла |
| `Esc` | Закрыть окно настроек |

---

## 🏗️ Модульная архитектура
Secure Pass Pro/
├── Secure_Pass_Pro.pyw # Главный файл запуска
├── core/ # Генерация паролей
│ └── generator.py # Генератор и оценка стойкости
├── gui/ # Пользовательский интерфейс
│ ├── main_window.py # Главное окно
│ ├── dialogs.py # Диалоговые окна
│ ├── widgets.py # Кастомные виджеты
│ └── mixins/ # 16 миксинов функциональности
├── security/ # Модули безопасности
│ ├── master.py # Мастер-пароль (Argon2id)
│ ├── encryption.py # Шифрование (AES-256-GCM, DPAPI)
│ ├── clipboard.py # Безопасный буфер обмена
│ ├── antidebug.py # Анти-отладка
│ └── panic.py # Аварийная очистка
├── storage/ # Хранение данных
│ ├── database.py # База паролей (SQLCipher)
│ └── config.py # Управление настройками
├── localization/ # Локализация
│ └── lang.py # Словари (RU, EN, UA)
└── utils/ # Вспомогательные модули
├── paths.py # Централизованные пути
├── logger.py # Логирование с фильтрацией
├── secure_memory.py # Безопасная память
├── secure_file_ops.py # Атомарные операции
├── updater.py # Автообновление
└── integrity_check.py # Проверка целостности

---

## 🔧 Установка и запуск

### Windows (рекомендуется)

1. Скачайте `SecurePassPro.exe` из раздела [Releases](https://github.com/Maximka1993271/Password-Generator-Python/releases)
2. Запустите файл — установка не требуется
3. При первом запуске мастер-пароль не требуется (можно установить позже)

### macOS и Linux (из исходного кода)

```bash
# Клонирование репозитория
git clone https://github.com/Maximka1993271/Password-Generator-Python.git
cd Password-Generator-Python

# Установка зависимостей
pip install customtkinter qrcode[pil] pillow fpdf argon2-cffi cryptography requests

# Опционально: установка SQLCipher для полного шифрования БД
pip install sqlcipher3

# Запуск программы
python Secure_Pass_Pro.pyw

📦 Сборка из исходников
Требования
Python 3.9 или выше

PyInstaller

Команда сборки
pyinstaller --noconfirm --onefile --windowed --clean --icon="icon.ico" --add-data "icon.ico;." --add-data "app_icon.ico;." --add-data "Computer Mouse Click.mp3;." --add-data "DejaVuSans.ttf;." --add-data "core;core" --add-data "gui;gui" --add-data "security;security" --add-data "storage;storage" --add-data "localization;localization" --add-data "utils;utils" --collect-all qrcode --collect-all customtkinter --collect-all PIL --collect-all argon2 --collect-all cryptography --hidden-import="PIL._tkinter_finder" --hidden-import="argon2" --hidden-import="argon2._ffi" --hidden-import="argon2._legacy" --hidden-import="fpdf" --hidden-import="sqlite3" --hidden-import="ctypes" --hidden-import="queue" --hidden-import="webbrowser" --hidden-import="hashlib" --hidden-import="hmac" --hidden-import="threading" --name "SecurePassPro" Secure_Pass_Pro.pyw

Результат сборки
dist/SecurePassPro.exe

---

❓ Часто задаваемые вопросы
🔧 Установка и запуск
Вопрос: Какие версии Python поддерживаются?
Ответ: Python 3.9 и выше.

Вопрос: Как запустить программу без установки Python?
Ответ: Скачайте SecurePassPro.exe из раздела Releases.

Вопрос: Где хранятся мои пароли и настройки?
Ответ: Все данные хранятся в папке data/ рядом с исполняемым файлом.

🔒 Безопасность
Вопрос: Насколько безопасен мастер-пароль?
Ответ: Мастер-пароль защищён Argon2id — современным стандартом хеширования.

Вопрос: Передаются ли мои пароли в интернет?
Ответ: Нет. Программа работает полностью локально.

Вопрос: Очищаются ли пароли из памяти?
Ответ: Да. Все пароли обнуляются через ctypes.memset после использования.

👤 Генератор имён
Вопрос: Как открыть генератор имён?
Ответ: Нажмите кнопку "Генератор имён" в главном меню (малиновая кнопка).

Вопрос: Можно ли сгенерировать несколько имён сразу?
Ответ: Да. В настройках выберите количество от 1 до 10.

💾 Автосохранение
Вопрос: Как включить автосохранение?
Ответ: Откройте Настройки → найдите секцию "Автосохранение" → нажмите "Включено".

Вопрос: Где посмотреть автосохранённые пароли?
Ответ: Нажмите кнопку "База паролей" в главном меню.

🎨 Интерфейс
Вопрос: Как изменить язык интерфейса?
Ответ: Откройте Настройки → выберите язык (Русский / English / Українська).

Вопрос: Как включить/выключить RGB анимацию?
Ответ: Откройте Настройки → найдите секцию "RGB-подсветка" → нажмите "Вкл" или "Выкл".

🐛 Ошибки и проблемы
Вопрос: Почему не работает звук?
Ответ: Убедитесь, что звук включён в настройках. На Linux может потребоваться установить mpg123 или ffplay.

Вопрос: Можно ли использовать код в своих проектах?
Ответ: Да. Проект распространяется под лицензией MIT.

---

<html>
<body>
<!--StartFragment--><h2 style="font: 700 22px / 32px quote-cjk-patch, Inter, system-ui, -apple-system, BlinkMacSystemFont, &quot;Segoe UI&quot;, Roboto, Oxygen, Ubuntu, Cantarell, &quot;Open Sans&quot;, &quot;Helvetica Neue&quot;, sans-serif; margin: 32px 0px 16px; color: rgb(249, 250, 251); letter-spacing: normal; orphans: 2; text-align: start; text-indent: 0px; text-transform: none; widows: 2; word-spacing: 0px; -webkit-text-stroke-width: 0px; white-space: normal; background-color: rgb(21, 21, 23); text-decoration-thickness: initial; text-decoration-style: initial; text-decoration-color: initial;"><span class="">📊 Статистика проекта</span></h2><div class="ds-scroll-area ds-scroll-area--show-on-focus-within _1210dd7 c03cafe9" style="z-index: 0; --ds-scroll-area-gutters-disappear-delay: 1s; position: relative; overflow-x: auto; scrollbar-width: none; color: rgb(249, 250, 251); font-family: quote-cjk-patch, Inter, system-ui, -apple-system, BlinkMacSystemFont, &quot;Segoe UI&quot;, Roboto, Oxygen, Ubuntu, Cantarell, &quot;Open Sans&quot;, &quot;Helvetica Neue&quot;, sans-serif; font-size: 16px; font-style: normal; font-variant-ligatures: normal; font-variant-caps: normal; font-weight: 400; letter-spacing: normal; orphans: 2; text-align: start; text-indent: 0px; text-transform: none; widows: 2; word-spacing: 0px; -webkit-text-stroke-width: 0px; white-space: normal; background-color: rgb(21, 21, 23); text-decoration-thickness: initial; text-decoration-style: initial; text-decoration-color: initial;"><div class="ds-scroll-area__gutters" style="--scrollbar-bg: #3c3c3d; --scrollbar-hover: #545557; pointer-events: none; z-index: 1000; display: block; transition: opacity 0.1s ease-out 1s; opacity: 1 !important; --container-height: 368px; position: sticky; top: 0px; left: 0px; right: 0px; width: 752px; height: 0px;"><div class="ds-scroll-area__horizontal-gutter" style="position: absolute; padding: 2px 0px; left: 0px; right: 0px; display: block; top: 354px; height: 10px;"></div><div class="ds-scroll-area__vertical-gutter" style="position: absolute; padding: 0px 2px; right: 0px; top: 8px; bottom: -360px; width: 10px;"></div></div>
Показатель | Значение
-- | --
Python файлов | 49
Строк кода | 13 000+
Классов | 54
Функций | 562
Модулей | 6
Языков | 3 (RU, EN, UA)
Исправлений | 50+

</div><!--EndFragment-->
</body>
</html>

---

📝 Лицензия

MIT License

Copyright (c) 2026 Максим Мельников

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.

<div align="center">
Secure Pass Pro v4.0 — Ваша безопасность в надёжных руках 🔐

---

https://img.shields.io/github/stars/Maximka1993271/Password-Generator-Python

</div> ```