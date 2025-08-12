import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin
import datetime
import functools
import os


# === Декоратор logger (параметризованный) ===
def logger(path):
    def __logger(old_function):
        @functools.wraps(old_function)
        def new_function(*args, **kwargs):
            # Время вызова
            timestamp = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            func_name = old_function.__name__
            args_repr = [repr(arg) for arg in args]
            kwargs_repr = [f"{k}={repr(v)}" for k, v in kwargs.items()]
            all_args = ", ".join(args_repr + kwargs_repr)

            # Вызов функции
            result = old_function(*args, **kwargs)

            # Формируем запись
            log_entry = f"{timestamp} - {func_name}({all_args}) -> {repr(result)}\n"

            # Запись в файл
            with open(path, 'a', encoding='utf-8') as f:
                f.write(log_entry)

            return result

        return new_function

    return __logger


# === Настройки ===
KEYWORDS = ['дизайн', 'фото', 'web', 'python']
URL = 'https://habr.com/ru/articles/'
LOG_FILE = 'app.log'

# Удаляем старый лог, если нужно
if os.path.exists(LOG_FILE):
    os.remove(LOG_FILE)


# === Функции с логированием ===
@logger(LOG_FILE)
def get_articles(url):
    """Получает список всех статей со страницы."""
    response = requests.get(url)
    response.raise_for_status()
    soup = BeautifulSoup(response.text, 'html.parser')
    return soup.find_all('article')


@logger(LOG_FILE)
def check_keywords_in_article(link, keywords):
    """
    Переходит по ссылке на статью, парсит текст и проверяет наличие ключевых слов.
    Возвращает (найдено: bool, заголовок: str, время: str, ссылка: str)
    """
    article_response = requests.get(link)
    article_response.raise_for_status()
    article_soup = BeautifulSoup(article_response.text, 'html.parser')

    # Заголовок
    try:
        title = article_soup.find('h1').get_text(strip=True)
    except AttributeError:
        title = "Без названия"

    # Время публикации
    try:
        time = article_soup.find('time')['datetime']
    except (TypeError, KeyError):
        time = "Неизвестно"

    # Текст статьи
    body = article_soup.find('div', class_='article-formatted-body')
    if body:
        full_text = body.get_text(strip=True).lower()
    else:
        full_text = ""

    # Проверка ключевых слов
    found = any(keyword.lower() in full_text for keyword in keywords)

    return found, title, time, link


# === Основной код ===
def main():
    try:
        articles = get_articles(URL)
        print(f"Найдено {len(articles)} статей\n")

        for article in articles:
            title_elem = article.find('h2').find('a')
            title = title_elem.text.strip()
            relative_link = title_elem['href']
            link = urljoin('https://habr.com', relative_link)

            # Проверяем статью на ключевые слова
            found, full_title, time, link = check_keywords_in_article(link, KEYWORDS)

            if found:
                print(f"{time} – {full_title} – {link}")

    except Exception as e:
        print(f"Ошибка при выполнении: {e}")


if __name__ == '__main__':
    main()