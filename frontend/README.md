# Арканоид: frontend

Frontend приложения на Vue 3, Vue Router и Axios. Подключается к Django REST Framework API.

## Установка

1. Установить Node.js подходящей для установленного Vite версии.
2. Скопировать `.env.example` в `.env`.
3. Проверить адрес `VITE_API_URL` в `.env`.
4. Установить зависимости командой `npm install`.
5. Запустить backend Django на `http://127.0.0.1:8000`.
6. Запустить frontend командой `npm run dev`.

## Основные API-маршруты

- `POST accounts/register/` - регистрация.
- `POST token/` - получение JWT.
- `POST token/refresh/` - обновление Access Token.
- `GET/PATCH accounts/profile/` - профиль пользователя.
- `POST session/` и `PATCH session/{id}/` - создание и завершение игровой сессии.
- `GET daily-quest/` - список активных ежедневных заданий.
- `POST daily-quest/assign/` - назначение ежедневных заданий.
- `GET user-daily-quest/` - задания текущего пользователя.
- `GET achievements/` - каталог активных достижений.
- `GET user-achievements/` - достижения текущего пользователя.
- `GET leaderboard/` - таблица лидеров.

## Авторизация

Access и Refresh Token сохраняются в localStorage. Axios автоматически добавляет Access Token к запросам и пробует обновить его через Refresh Token при ответе 401. Страницы профиля, игры, ежедневных заданий, достижений и рейтинга защищены Vue Router.

## Игровая сессия

При старте игры frontend создаёт незавершённую сессию через `POST session/`. При завершении отправляет итоговые значения через `PATCH session/{id}/`: `score`, `level`, `levels_completed`, `breakables`, `time_played`, `is_completed` и `game_state`.

Важно: чтобы ежедневные задания, достижения и таблица лидеров обновлялись автоматически, Django backend должен вызывать `process_game_session(session)` после PATCH, который переводит сессию в `is_completed=True`. Сам сервис у пользователя уже реализован. Проверь, что `GameSessionView` содержит такой вызов. Например, в `game/views.py` можно использовать:

```python
from daily_quest.services import process_game_session
from .models import ProcessedGameSession

def perform_update(self, serializer):
    session = serializer.save()
    if session.is_completed and not ProcessedGameSession.objects.filter(session=session).exists():
        process_game_session(session)
```

Проверка `ProcessedGameSession` нужна, чтобы повторный PATCH завершённой сессии не запускал начисления второй раз. `perform_create` при этом должен продолжать назначать `user=self.request.user`.

## CORS

Если браузер блокирует запросы к Django из-за CORS, проверь, что backend разрешает origin `http://127.0.0.1:5173` и `http://localhost:5173` через используемую конфигурацию `django-cors-headers`.

## Структура `src`

- `api/client.js` - Axios, JWT-заголовок, обновление токена и обработка ошибок.
- `stores/auth.js` - авторизация и состояние пользователя.
- `router/index.js` - маршруты и защита страниц.
- `views/` - страницы приложения.
- `App.vue` - навигация и переключение темы.
- `style.css` - общие стили и темы оформления.
