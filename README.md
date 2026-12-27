# Арканоид — backend и браузерная игра

Проект состоит из Django REST Framework backend, PostgreSQL и Vue 3 frontend.

## Запуск всего приложения через Docker

Из корневого каталога проекта выполните:

```bash
docker compose up --build
```

Compose запускает PostgreSQL, Django и Vue frontend, применяет миграции и открывает интерфейс на `http://127.0.0.1:5173/`, API — на `http://127.0.0.1:8000/api/`, Django Admin — на `http://127.0.0.1:8000/admin/`.

Создать администратора:

```bash
docker compose exec web python manage.py createsuperuser
```

При необходимости frontend можно запустить отдельно:

```bash
cd frontend
npm ci
npm run dev
```

По умолчанию Vue обращается к `http://127.0.0.1:8000/api/`. При необходимости адрес меняется через `frontend/.env` (`VITE_API_URL`).

Дополнительная инструкция по Docker находится в `DOCKER.md`.

## Основные API-маршруты

| Маршрут | Назначение | Доступ |
|---|---|---|
| `POST /api/accounts/register/` | Регистрация | Гость |
| `GET/PATCH /api/accounts/profile/` | Собственный профиль | Авторизованный пользователь |
| `GET /api/accounts/public/<username>/` | Публичный профиль игрока | Гость и пользователь |
| `POST /api/token/` | Получение JWT | Гость |
| `POST /api/token/refresh/` | Обновление JWT | По refresh-токену |
| `GET /api/leaderboard/` | Таблица лидеров | Гость и пользователь |
| `GET /api/leaderboard/?date_from=YYYY-MM-DD&date_to=YYYY-MM-DD` | Фильтрация рейтинга по дате | Гость и пользователь |
| `POST /api/session/` | Создать игровую сессию | Авторизованный пользователь |
| `GET /api/session/latest/` | Получить последнее незавершённое сохранение | Владелец сессии |
| `PATCH /api/session/<id>/save/` | Сохранить промежуточный прогресс | Владелец незавершённой сессии |
| `POST /api/session/<id>/complete/` | Завершить сессию и обработать награды | Владелец незавершённой сессии |
| `GET /api/achievements/` | Каталог достижений | Авторизованный пользователь |
| `GET /api/user-achievements/` | Достижения текущего пользователя | Авторизованный пользователь |
| `GET /api/daily-quest/` | Каталог ежедневных заданий | Авторизованный пользователь |
| `POST /api/daily-quest/assign/` | Назначить задания на день | Авторизованный пользователь |
| `GET /api/user-daily-quest/` | Задания текущего пользователя | Авторизованный пользователь |

Прямые `PUT/PATCH` для игровой сессии закрыты. Для промежуточного сохранения и завершения используются отдельные действия API.

## XLSX-отчёт

В Django Admin откройте «Игровые сессии» и нажмите «Экспортировать XLSX». На странице экспорта можно выбрать столбцы, которые должны попасть в Excel-файл.

## Настройки окружения

Файл `.env.example` содержит пример переменных окружения. Для реального развёртывания задайте уникальный `DJANGO_SECRET_KEY`, сильный пароль PostgreSQL, корректный `DJANGO_ALLOWED_HOSTS` и `DJANGO_DEBUG=False`. Текущий Docker Compose предназначен для разработки и запускает встроенный Django `runserver`; перед production-развёртыванием его нужно заменить на production WSGI-сервер.
