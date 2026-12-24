# ЛР 3. Kubernetes

Развёртывание связки Nextcloud + PostgreSQL в Kubernetes с разделением открытой конфигурации и секретов по сервисам, подключением переменных через `envFrom` и проверками готовности и живости.

## Внесённые изменения по сравнению с базовым примером

Каждый сервис использует только свои `ConfigMap` и `Secret`, без перекрёстных ссылок и без явного перечисления переменных в блоке `env:`/`valueFrom:` внутри `Deployment`:

1. **PostgreSQL (`pg_configmap.yml`, `pg_secret.yml`, `pg_deployment.yml`, `pg_service.yml`):**
   - `POSTGRES_USER` и `POSTGRES_PASSWORD` перенесены из `ConfigMap` в `Secret` (`postgres-secret`).
   - В `postgres-configmap` оставлена переменная `POSTGRES_DB`.
   - В `pg_deployment.yml` оба источника подключены через `envFrom` (`configMapRef` + `secretRef`).
2. **Nextcloud (`nextcloud_configmap.yml`, `nextcloud.yml`):**
   - Все несекретные переменные (`NEXTCLOUD_UPDATE`, `ALLOW_EMPTY_PASSWORD`, `POSTGRES_HOST`, `POSTGRES_DB`, `NEXTCLOUD_TRUSTED_DOMAINS`, `NEXTCLOUD_ADMIN_USER`) вынесены в собственный `ConfigMap` (`nextcloud-configmap`).
   - Все секреты сервиса (`POSTGRES_USER`, `POSTGRES_PASSWORD`, `NEXTCLOUD_ADMIN_PASSWORD`) вынесены в собственный `Secret` (`nextcloud-secret`).
   - В `Deployment` блок `env:` убран; используется только `envFrom` с `nextcloud-configmap` и `nextcloud-secret`.
   - Добавлены `readinessProbe` и `livenessProbe` по HTTP (`GET /status.php` с заголовком `Host: localhost`, чтобы Nextcloud не отклонял запросы `kube-probe` по IP пода).
   - В `nextcloud.yml` добавлен `Service` с типом `NodePort` на порт 80.

## Запуск в Minikube

```bash
minikube start

kubectl apply -f pg_configmap.yml
kubectl apply -f pg_secret.yml
kubectl apply -f pg_service.yml
kubectl apply -f pg_deployment.yml
kubectl apply -f nextcloud_configmap.yml
kubectl apply -f nextcloud.yml

kubectl get pods,svc,configmap,secret
minikube service nextcloud
```

## Скриншоты запуска

Состояние подов, сервисов, `ConfigMap`/`Secret`, пробы и `envFrom` в `Deployment` `nextcloud`:

![Ресурсы ЛР 3 в Minikube](screenshots/kubectl-resources.png)

Веб-интерфейс Nextcloud после авторизации под учётной записью `admin`:

![Веб-интерфейс Nextcloud](screenshots/nextcloud-ui.png)

## Ответы на вопросы

### Важен ли порядок выполнения манифестов? Почему?

Для `ConfigMap`, `Secret`, `Service` и `Deployment` порядок важен на момент создания ресурсов, хотя Kubernetes умеет восстанавливаться и при обратном порядке:

- Если создать `Deployment` раньше, чем `ConfigMap` или `Secret`, на которые он ссылается, kubelet не сможет собрать окружение контейнера, и Pod временно зависнет в статусе `CreateContainerConfigError`. После появления недостающих `ConfigMap`/`Secret` контроллер повторит запуск и Pod поднимется, но лишних рестартов и задержек проще избежать, применяя `ConfigMap` и `Secret` первыми.
- `Service` стоит создавать до зависимого приложения (или одновременно с ним), чтобы к моменту старта Nextcloud DNS-имя `postgres-service` уже резолвилось внутри кластера.

### Что и почему произойдёт, если отскейлить `postgres` в 0 реплик, а затем обратно в 1 и снова зайти в Nextcloud?

В конфигурации `pg_deployment.yml` не подключён `PersistentVolume` / `PersistentVolumeClaim`, поэтому PostgreSQL хранит файлы базы внутри эфемерной файловой системы Pod-а.

1. При `kubectl scale deployment postgres --replicas=0` текущий Pod удаляется вместе со всеми таблицами и данными Nextcloud.
2. При возврате `--replicas=1` Deployment создаёт новый Pod с пустой базой данных, в которой нет ни таблиц Nextcloud, ни созданных пользователей.
3. При обращении к Nextcloud он либо упадёт с ошибкой отсутствующих таблиц (если уже считает себя установленным по локальным файлам/конфигу), либо запустит повторную инициализацию с нуля.
