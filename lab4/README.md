# ЛР 4. More Kubernetes

Развёртывание собственного сервиса `notes-api` (из ЛР 2) в связке с PostgreSQL в Kubernetes.

## Состав манифестов

| Файл | Ресурсы | Назначение |
| --- | --- | --- |
| `configmap.yml` | `ConfigMap` (`notes-config`) | Открытые настройки: `APP_TITLE`, `POSTGRES_DB`, `POSTGRES_HOST`, `POSTGRES_PORT`. |
| `secret.yml` | `Secret` (`notes-secret`) | Учётные данные БД (`POSTGRES_USER`, `POSTGRES_PASSWORD`, `DATABASE_URL`). |
| `postgres-service.yml` | `Service` (`notes-postgres`) | Внутренний сервис `ClusterIP` на порт 5432. |
| `postgres-deployment.yml` | `Deployment` (`notes-postgres`) | БД `postgres:16-alpine`, `readinessProbe` через `pg_isready`, том `emptyDir` (`pg-data`). |
| `api-service.yml` | `Service` (`notes-api`) | Внешний доступ к API через `NodePort` на порт 8000. |
| `api-deployment.yml` | `Deployment` (`notes-api`) | Кастомный образ `notes-api:lab2`, `initContainer` (`db-migrate`), `readinessProbe` и `livenessProbe` на `/health`, том `emptyDir` (`api-logs`). |

Во всех ресурсах помимо `selector`/`matchLabels` заданы общие лейблы: `app.kubernetes.io/part-of: notes-platform`, `app.kubernetes.io/component` (`database` / `backend`) и `env: dev`.

## Сборка образа и запуск в Minikube

1. Собрать образ в окружении Docker внутри Minikube, чтобы не загружать его в публичный registry (`imagePullPolicy: IfNotPresent`):

```bash
eval $(minikube docker-env)
docker build -t notes-api:lab2 ../lab2
```

2. Применить манифесты:

```bash
kubectl apply -f configmap.yml
kubectl apply -f secret.yml
kubectl apply -f postgres-service.yml
kubectl apply -f postgres-deployment.yml
kubectl apply -f api-service.yml
kubectl apply -f api-deployment.yml
```

3. Проверить статус подов и пробросить порт сервиса:

```bash
kubectl get pods -l app.kubernetes.io/part-of=notes-platform
kubectl logs deployment/notes-api -c db-migrate
minikube service notes-api --url
```
