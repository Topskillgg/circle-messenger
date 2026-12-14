# Мессенджер «Круг»

Учебный проект: клиент-серверный мессенджер с авторизацией, комнатами и историей сообщений.

## Технологии

- Backend: Python, FastAPI, SQLAlchemy, SQLite, JWT (python-jose), Passlib (pbkdf2_sha256)
- Клиент: Flet (Python)
- Docker: для запуска сервера в контейнере

## Функционал

- Регистрация и вход по JWT
- Создание комнат с уникальным кодом приглашения
- Просмотр списка комнат
- Отправка и чтение сообщений (HTTP)
- WebSocket-эндпоинт для реального времени (на сервере)
- Клиент на Flet: вход, выбор комнаты, чат

## Запуск сервера (локально)

1. Клонировать репозиторий
2. Создать виртуальное окружение:
   python -m venv venv
   source venv/bin/activate  # Windows: venv\Scripts\activate
3. Установить зависимости:
   pip install -r requirements.txt
4. Запустить:
   uvicorn main:app --reload

Сервер будет доступен по адресу http://127.0.0.1:8000/docs.

## Запуск через Docker

docker build -t circle-app .
docker run -p 8000:8000 circle-app

## Запуск клиента

python client.py

## Автор

Topskillgg