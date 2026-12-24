# ЛР 4. More Kubernetes

Развёртывание собственного сервиса `notes-api` (из ЛР 2) в связке с PostgreSQL в Kubernetes. Каждый микросервис использует собственные `ConfigMap` и `Secret` и получает переменные окружения через `envFrom` без явного перечисления в блоке `env:`.

## Состав манифестов

| Файл | Ресурсы | Назначение |
| --- | --- | --- |
| `postgres-configmap.yml` | `ConfigMap` (`notes-postgres-config`) | Открытая настройка БД: `POSTGRES_DB`. |
| `postgres-secret.yml` | `Secret` (`notes-postgres-secret`) | Учётные данные БД: `POSTGRES_USER`, `POSTGRES_PASSWORD`. |
| `postgres-service.yml` | `Service` (`notes-postgres`) | Внутренний сервис `ClusterIP` на порт 5432. |
| `postgres-deployment.yml` | `Deployment` (`notes-postgres`) | БД `postgres:16-alpine`, `envFrom` на свои `ConfigMap`/`Secret`, `readinessProbe` через `pg_isready`, том `emptyDir` (`pg-data`). |
| `api-configmap.yml` | `ConfigMap` (`notes-api-config`) | Открытые настройки API: `APP_TITLE`, `POSTGRES_HOST`, `POSTGRES_PORT`. |
| `api-secret.yml` | `Secret` (`notes-api-secret`) | Строка подключения `DATABASE_URL`. |
| `api-service.yml` | `Service` (`notes-api`) | Внешний доступ к API через `NodePort` на порт 8000. |
| `api-deployment.yml` | `Deployment` (`notes-api`) | Кастомный образ `notes-api:lab2`, `initContainer` (`db-migrate`), `envFrom` на свои `ConfigMap`/`Secret`, `readinessProbe` и `livenessProbe` на `/health`, том `emptyDir` (`api-logs`). |

Во всех ресурсах помимо `selector`/`matchLabels` заданы общие лейблы: `app.kubernetes.io/part-of: notes-platform`, `app.kubernetes.io/component` (`database` / `backend`) и `env: dev`.

## Сборка образа и запуск в Minikube

1. Собрать образ локально и загрузить его в Minikube (`imagePullPolicy: IfNotPresent`):

```bash
docker build -t notes-api:lab2 ../lab2
minikube image load notes-api:lab2
```

2. Применить манифесты:

```bash
kubectl apply -f postgres-configmap.yml -f postgres-secret.yml
kubectl apply -f postgres-service.yml -f postgres-deployment.yml
kubectl apply -f api-configmap.yml -f api-secret.yml
kubectl apply -f api-service.yml -f api-deployment.yml
```

3. Проверить статус подов, логи миграций и работу API:

```bash
kubectl get pods,svc,configmap,secret -l app.kubernetes.io/part-of=notes-platform
kubectl logs deployment/notes-api -c db-migrate
kubectl port-forward svc/notes-api 8000:8000
```

## Скриншоты запуска

Ресурсы в Minikube, логи `initContainer` (`alembic upgrade head`) и проверка `/health`, `POST /notes`, `GET /notes`:

![Ресурсы ЛР 4, логи db-migrate и проверка API](screenshots/kubectl-and-api.png)

Swagger UI сервиса `notes-api`, запущенного в Minikube:

![Swagger UI notes-api](screenshots/notes-api-docs.png)
