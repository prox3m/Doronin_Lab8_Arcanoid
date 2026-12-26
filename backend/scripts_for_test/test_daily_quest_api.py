
from django.contrib.auth import get_user_model
from django.utils import timezone
from rest_framework.test import APIClient

from daily_quest.models import DailyQuest, UserDailyQuest

User = get_user_model()
today = timezone.localdate()

# --------------------------------------------------
# ПОДГОТОВКА ТЕСТОВЫХ ПОЛЬЗОВАТЕЛЕЙ
# --------------------------------------------------

user1, _ = User.objects.get_or_create(
    username='daily_quest_api_user1'
)

user2, _ = User.objects.get_or_create(
    username='daily_quest_api_user2'
)

# Очищаем только сегодняшние тестовые задания
UserDailyQuest.objects.filter(
    user__in=[user1, user2],
    assigned_at__date=today
).delete()

# Проверяем наличие минимум трёх активных заданий
active_quests = list(
    DailyQuest.objects.filter(is_active=True)[:3]
)

assert len(active_quests) == 3

client = APIClient(HTTP_HOST='localhost')
client.force_authenticate(user=user1)


def get_items(data):
    if isinstance(data, dict) and 'results' in data:
        return data['results']
    return data


# --------------------------------------------------
# ТЕСТ 1. Получение активных заданий
# --------------------------------------------------

response = client.get('/api/daily-quest/')

print('ТЕСТ 1. Список активных заданий')
print('Статус:', response.status_code)

assert response.status_code == 200

items = get_items(response.data)

assert all(item['is_active'] for item in items)

# --------------------------------------------------
# ТЕСТ 2. Назначение ежедневных заданий
# --------------------------------------------------

response = client.post('/api/daily-quest/assign/')

print('\nТЕСТ 2. Назначение ежедневных заданий')
print('Статус:', response.status_code)

assert response.status_code == 200

assigned_items = get_items(response.data)
assigned_ids = {item['id'] for item in assigned_items}

print('Назначено заданий:', len(assigned_ids))

assert len(assigned_ids) == 3

db_count = UserDailyQuest.objects.filter(
    user=user1,
    assigned_at__date=today
).count()

assert db_count == 3

# --------------------------------------------------
# ТЕСТ 3. Повторное назначение заданий
# --------------------------------------------------

response = client.post('/api/daily-quest/assign/')

print('\nТЕСТ 3. Повторное назначение')
print('Статус:', response.status_code)

assert response.status_code == 200

repeated_items = get_items(response.data)
repeated_ids = {item['id'] for item in repeated_items}

assert repeated_ids == assigned_ids

db_count = UserDailyQuest.objects.filter(
    user=user1,
    assigned_at__date=today
).count()

assert db_count == 3

print('Повторные задания совпадают с первоначальными')
print('Количество заданий осталось:', db_count)

# --------------------------------------------------
# ТЕСТ 4. Проверка разграничения доступа
# --------------------------------------------------

# Создаём запись для второго пользователя
foreign_entry = UserDailyQuest.objects.create(
    user=user2,
    quest=active_quests[0]
)

response = client.get('/api/user-daily-quest/')

assert response.status_code == 200

own_items = get_items(response.data)

assert all(
    item['id'] != foreign_entry.id
    for item in own_items
)

# Пробуем обратиться непосредственно к чужой записи
response = client.get(
    f'/api/user-daily-quest/{foreign_entry.id}/'
)

print('\nТЕСТ 4. Попытка получить чужое задание')
print('Статус:', response.status_code)

assert response.status_code == 404

# --------------------------------------------------
# ТЕСТ 5. Проверка доступа без авторизации
# --------------------------------------------------

anonymous_client = APIClient(HTTP_HOST='localhost')

response1 = anonymous_client.get('/api/daily-quest/')
response2 = anonymous_client.get('/api/user-daily-quest/')
response3 = anonymous_client.post('/api/daily-quest/assign/')

print('\nТЕСТ 5. Проверка доступа без авторизации')
print('Активные задания:', response1.status_code)
print('Мои задания:', response2.status_code)
print('Назначение заданий:', response3.status_code)

assert response1.status_code == 401
assert response2.status_code == 401
assert response3.status_code == 401

print('\nВсе тесты успешно пройдены!')
