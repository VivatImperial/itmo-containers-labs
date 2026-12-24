# ЛР 2. Docker Compose

Проект развивает сервис `notes-api` из первой лабораторной: вместо JSON-файла заметки сохраняются в PostgreSQL, а схема базы применяется миграциями Alembic через отдельный одноразовый init-контейнер.

## Устройство docker-compose.yml

Все переменные окружения вынесены в `.env` и подключаются через `env_file`. Сервисы объединены в общую сеть `notes_net` (драйвер `bridge`).

| Сервис | Контейнер | Назначение | Основные параметры |
| --- | --- | --- | --- |
| `db` | `notes_postgres` | База данных `postgres:16-alpine` | Том `pg_data` для `/var/lib/postgresql/data`, `healthcheck` через `pg_isready`. |
| `db-init` | `notes_db_init` | Одноразовая инициализация схемы БД | Образ `notes-api:lab2` из `./Dockerfile`, `command: ["alembic", "upgrade", "head"]`, ждёт `db` по `condition: service_healthy`, `restart: "no"`. |
| `api` | `notes_api` | HTTP API на FastAPI | Сборка из `./Dockerfile` с именем `notes-api:lab2`, `entrypoint` на `uvicorn`, проброс порта `${API_PORT}:8000`, том `api_logs`, `depends_on` от `db` (healthy) и `db-init` (completed_successfully), `healthcheck` на `/health`. |

Запуск из директории `lab2`:

```bash
docker compose up -d --build
```

Остановка с удалением контейнеров (данные в `pg_data` сохраняются):

```bash
docker compose down
```

## Ответы на вопросы

### Можно ли ограничивать ресурсы (память, CPU) для сервисов в docker-compose.yml?

Да, можно. В современной спецификации Docker Compose (Compose V2) ограничения задаются в блоке `deploy.resources`:

```yaml
services:
  api:
    deploy:
      resources:
        limits:
          cpus: "0.50"
          memory: 256M
        reservations:
          cpus: "0.25"
          memory: 128M
```

В отличие от устаревшего формата `docker-compose.yml` версии `3.x` (где `deploy` учитывался только в Docker Swarm), актуальный `docker compose` применяет `deploy.resources.limits` и при локальном запуске. В старом формате версии `2.x` для этого использовались поля `mem_limit` и `cpus` прямо в корне описания сервиса.

### Как запустить только определённый сервис из docker-compose.yml, не запуская остальные?

Чтобы запустить один сервис, достаточно передать его имя в `docker compose up`:

```bash
docker compose up -d api
```

Если у сервиса задан `depends_on`, Compose всё равно поднимет указанные зависимости. Чтобы запустить строго один сервис без его зависимостей, добавляют флаг `--no-deps`:

```bash
docker compose up -d --no-deps api
```
