
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient
from achivements.models import Achievement, UserAchievement

User = get_user_model()

# Создаём двух тестовых пользователей
user1, _ = User.objects.get_or_create(username='achievement_api_user1')
user2, _ = User.objects.get_or_create(username='achievement_api_user2')

# Создаём тестовые достижения
active_achievement = Achievement.objects.create(
    title='API Test Active',
    description='Активное достижение для проверки API',
    icon='test.png',
    points=50,
    is_active=True,
    achievement_type='score',
    target_value=100
)

inactive_achievement = Achievement.objects.create(
    title='API Test Inactive',
    description='Неактивное достижение для проверки API',
    icon='test.png',
    points=30,
    is_active=False,
    achievement_type='levels',
    target_value=5
)

# Выдаём активное достижение первому пользователю,
# а неактивное — второму
user_achievement = UserAchievement.objects.create(
    user=user1,
    achievement=active_achievement
)

foreign_achievement = UserAchievement.objects.create(
    user=user2,
    achievement=inactive_achievement
)

client = APIClient(HTTP_HOST='localhost')

# --------------------------------------------------
# ТЕСТ 1. Список активных достижений
# --------------------------------------------------

client.force_authenticate(user=user1)

response = client.get('/api/achievements/')

print('ТЕСТ 1. Список активных достижений')
print('Статус:', response.status_code)
print('Ответ:', response.data)

assert response.status_code == 200
assert all(item['is_active'] for item in response.data)

# --------------------------------------------------
# ТЕСТ 2. Полученные достижения текущего пользователя
# --------------------------------------------------

response = client.get('/api/user-achievements/')

print('\nТЕСТ 2. Полученные достижения пользователя')
print('Статус:', response.status_code)
print('Ответ:', response.data)

assert response.status_code == 200

# Проверяем, что в списке есть наше достижение
assert any(
    item['id'] == user_achievement.id
    for item in response.data
)

# Проверяем наличие вложенной информации
assert response.data[0]['achievement']['title']

# --------------------------------------------------
# ТЕСТ 3. Попытка получить чужое достижение
# --------------------------------------------------

response = client.get(
    f'/api/user-achievements/{foreign_achievement.id}/'
)

print('\nТЕСТ 3. Попытка получить чужое достижение')
print('Статус:', response.status_code)
print('Ответ:', response.data)

assert response.status_code == 404

# --------------------------------------------------
# ТЕСТ 4. Доступ без авторизации
# --------------------------------------------------

anonymous_client = APIClient(HTTP_HOST='localhost')

urls = [
    '/api/achievements/',
    '/api/user-achievements/',
    f'/api/user-achievements/{user_achievement.id}/'
]

print('\nТЕСТ 4. Проверка доступа без авторизации')

for url in urls:
    response = anonymous_client.get(url)

    print(f'{url} — статус: {response.status_code}')

    assert response.status_code == 401

print('\nВсе тесты успешно пройдены!')