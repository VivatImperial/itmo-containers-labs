# itmo-containers-labs

Лабораторные работы по курсу «Контейнеризация и оркестрация» (ИТМО).

## Базовый сервис: `notes-api`

Небольшой HTTP-сервис для создания и чтения текстовых заметок на базе FastAPI и Uvicorn.

Основные эндпоинты:
- `GET /health` — проверка доступности сервиса (в версии с БД проверяет соединение с PostgreSQL);
- `GET /notes` — список сохранённых заметок;
- `POST /notes` — создание заметки (`title`, `body`).

В первой лабораторной заметки сохраняются в локальный JSON-файл (`/app/data/notes.json`), во второй и четвёртой — в PostgreSQL через SQLAlchemy 2.0 (`asyncpg`) с миграциями Alembic.

## Содержание

- [ЛР 1. Dockerfile](lab1/README.md) — плохой и хороший Dockerfile для сервиса `notes-api`, разбор практик и работа с volume.
- [ЛР 2. Docker Compose](lab2/README.md) — связка `notes-api`, PostgreSQL и одноразового init-контейнера с миграциями Alembic.
- [ЛР 3. Kubernetes](lab3/README.md) — манифесты Nextcloud + PostgreSQL с выносом секретов, `ConfigMap` и пробами.
- [ЛР 4. More Kubernetes](lab4/README.md) — развёртывание собственного сервиса `notes-api` и PostgreSQL с `initContainer`, томами и лейблами.
