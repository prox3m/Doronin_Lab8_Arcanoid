
from django.contrib.auth import get_user_model
from django.db.models import Max
from django.utils import timezone
from rest_framework.test import APIClient

from game.models import Leaderboard

User = get_user_model()

# --------------------------------------------------
# ПОДГОТОВКА ТЕСТОВЫХ ПОЛЬЗОВАТЕЛЕЙ
# --------------------------------------------------

user_top, _ = User.objects.get_or_create(
    username='leaderboard_api_top'
)

user_second, _ = User.objects.get_or_create(
    username='leaderboard_api_second'
)

user_third, _ = User.objects.get_or_create(
    username='leaderboard_api_third'
)

user_last, _ = User.objects.get_or_create(
    username='leaderboard_api_last'
)

# Выбираем результаты выше всех существующих рекордов,
# чтобы тестовые пользователи заняли первые четыре места.
max_score = Leaderboard.objects.aggregate(
    max_score=Max('score')
)['max_score'] or 0

base_score = max_score + 1000

test_scores = {
    user_top: base_score + 600,
    user_second: base_score + 300,
    user_third: base_score + 300,
    user_last: base_score
}

# Создаём или обновляем тестовые записи
test_entries = {}

for user, score in test_scores.items():
    entry, _ = Leaderboard.objects.update_or_create(
        user=user,
        defaults={
            'score': score,
            'date_achieved': timezone.now()
        }
    )
    test_entries[user.username] = entry


def get_items(data):
    if isinstance(data, dict) and 'results' in data:
        return data['results']
    return data


client = APIClient(HTTP_HOST='localhost')
client.force_authenticate(user=user_top)

# --------------------------------------------------
# ТЕСТ 1. Получение таблицы лидеров
# --------------------------------------------------

response = client.get('/api/leaderboard/')

print('ТЕСТ 1. Получение таблицы лидеров')
print('Статус:', response.status_code)

assert response.status_code == 200

items = get_items(response.data)

for item in items:
    print(
        f"{item['rank']} место | "
        f"{item['username']} | "
        f"{item['score']} очков"
    )

# --------------------------------------------------
# ТЕСТ 2. Проверка мест и одинаковых результатов
# --------------------------------------------------

results = {
    item['username']: item
    for item in items
}

assert results['leaderboard_api_top']['rank'] == 1
assert results['leaderboard_api_second']['rank'] == 2
assert results['leaderboard_api_third']['rank'] == 2
assert results['leaderboard_api_last']['rank'] == 4

print('\nТЕСТ 2. Проверка рейтинга')
print('Первое место:', results['leaderboard_api_top']['rank'])
print('Второе место:', results['leaderboard_api_second']['rank'])
print('Третье место:', results['leaderboard_api_third']['rank'])
print('Четвёртое место:', results['leaderboard_api_last']['rank'])

# --------------------------------------------------
# ТЕСТ 3. Проверка сортировки
# --------------------------------------------------

scores = [item['score'] for item in items]

assert scores == sorted(scores, reverse=True)

print('\nТЕСТ 3. Сортировка')
print('Таблица отсортирована по убыванию очков')

# --------------------------------------------------
# ТЕСТ 4. Получение конкретной записи
# --------------------------------------------------

entry = test_entries['leaderboard_api_top']

response = client.get(f'/api/leaderboard/{entry.id}/')

print('\nТЕСТ 4. Получение конкретной записи')
print('Статус:', response.status_code)
print('Ответ:', response.data)

assert response.status_code == 200
assert response.data['username'] == 'leaderboard_api_top'

# --------------------------------------------------
# ТЕСТ 5. Попытка изменить таблицу
# --------------------------------------------------

response = client.post(
    '/api/leaderboard/',
    {'score': 999999},
    format='json'
)

print('\nТЕСТ 5. Попытка создать запись через API')
print('Статус:', response.status_code)

assert response.status_code == 405

# --------------------------------------------------
# ТЕСТ 6. Доступ без авторизации
# --------------------------------------------------

anonymous_client = APIClient(HTTP_HOST='localhost')

response = anonymous_client.get('/api/leaderboard/')

print('\nТЕСТ 6. Доступ без авторизации')
print('Статус:', response.status_code)

assert response.status_code == 401

print('\nВсе тесты успешно пройдены!')
