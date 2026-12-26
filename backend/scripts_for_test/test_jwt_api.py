
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient

User = get_user_model()

USERNAME = 'jwt_api_test_user'
PASSWORD = 'TestPassword123!'

# --------------------------------------------------
# ПОДГОТОВКА ТЕСТОВОГО ПОЛЬЗОВАТЕЛЯ
# --------------------------------------------------

user, _ = User.objects.get_or_create(username=USERNAME)

user.set_password(PASSWORD)
user.save(update_fields=['password'])

client = APIClient(HTTP_HOST='localhost')

# --------------------------------------------------
# ТЕСТ 1. Получение JWT-токенов
# --------------------------------------------------

response = client.post(
    '/api/token/',
    {
        'username': USERNAME,
        'password': PASSWORD
    },
    format='json'
)

print('ТЕСТ 1. Получение JWT-токенов')
print('Статус:', response.status_code)

assert response.status_code == 200
assert 'access' in response.data
assert 'refresh' in response.data

access_token = response.data['access']
refresh_token = response.data['refresh']

print('Access Token получен')
print('Refresh Token получен')

# --------------------------------------------------
# ТЕСТ 2. Доступ к API через Access Token
# --------------------------------------------------

client.credentials(
    HTTP_AUTHORIZATION=f'Bearer {access_token}'
)

response = client.get('/api/leaderboard/')

print('\nТЕСТ 2. Доступ с Access Token')
print('Статус:', response.status_code)

assert response.status_code == 200

# --------------------------------------------------
# ТЕСТ 3. Обновление Access Token
# --------------------------------------------------

refresh_client = APIClient(HTTP_HOST='localhost')

response = refresh_client.post(
    '/api/token/refresh/',
    {'refresh': refresh_token},
    format='json'
)

print('\nТЕСТ 3. Обновление Access Token')
print('Статус:', response.status_code)

assert response.status_code == 200
assert 'access' in response.data

new_access_token = response.data['access']

print('Новый Access Token получен')

# --------------------------------------------------
# ТЕСТ 4. Доступ с обновлённым Access Token
# --------------------------------------------------

refresh_client.credentials(
    HTTP_AUTHORIZATION=f'Bearer {new_access_token}'
)

response = refresh_client.get('/api/leaderboard/')

print('\nТЕСТ 4. Доступ с обновлённым токеном')
print('Статус:', response.status_code)

assert response.status_code == 200

# --------------------------------------------------
# ТЕСТ 5. Неправильный пароль
# --------------------------------------------------

bad_client = APIClient(HTTP_HOST='localhost')

response = bad_client.post(
    '/api/token/',
    {
        'username': USERNAME,
        'password': 'WrongPassword123!'
    },
    format='json'
)

print('\nТЕСТ 5. Неправильный пароль')
print('Статус:', response.status_code)

assert response.status_code == 401

# --------------------------------------------------
# ИТОГОВАЯ ПРОВЕРКА
# --------------------------------------------------

print('\nВсе JWT-тесты успешно пройдены!')
