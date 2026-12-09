# Практика 4. Docker: образ приложения и docker-compose

Файлы: `app/Dockerfile`, `docker-compose.yml`, `.env.example`.

## Устройство
**Dockerfile** (python:3.11-slim): `ENV`, `WORKDIR`, отдельный `COPY requirements.txt` + `RUN pip install`
(кэш слоёв), затем `COPY app.py`, запуск от непривилегированного `webuser`, `EXPOSE 8000`,
`HEALTHCHECK` по `/healthz`, `CMD` с gunicorn.

**docker-compose.yml**: сервис `web` (сборка из `./app`) и `db` (`postgres:15-alpine`);
порт `${WEB_PORT}:8000`, переменные из `.env`, именованный том `pgdata`, `init.sql` монтируется в
`docker-entrypoint-initdb.d`, `depends_on` с `service_healthy`, отдельная сеть `backend`, `restart: always`.

## Запуск
```bash
cp .env.example .env          # заполнить пароли
docker compose config -q      # проверка синтаксиса
docker compose up -d --build
docker compose ps
curl localhost:8090/healthz
curl localhost:8090/api/books
docker compose down           # том pgdata сохраняет данные
docker compose down -v        # ...а так данные удаляются
```

## Вопросы для защиты
- `CMD` и `ENTRYPOINT`; `COPY` и `ADD`.
- Зачем `requirements.txt` копируется до остального кода.
- Почему обычный `depends_on` не гарантирует готовность БД.
- Зачем именованный том и что будет без него.
- Почему процесс в контейнере лучше запускать не от root.
