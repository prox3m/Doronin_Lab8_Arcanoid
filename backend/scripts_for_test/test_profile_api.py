from django.contrib.auth import get_user_model
from accounts.models import UserProfile
from rest_framework.test import APIClient

User = get_user_model()


# Функция для вывода ответа API
def print_response(response):
    print("Статус:", response.status_code)

    if hasattr(response, 'data'):
        print("Ответ:", response.data)
        return response.data
    else:
        content = response.content.decode(
            'utf-8',
            errors='replace'
        )
        print("Ответ:", content)
        return None


# 1. Получаем пользователя и его профиль
user = User.objects.get(username='doron')

profile, created = UserProfile.objects.get_or_create(user=user)

profile.refresh_from_db()

points_before = profile.total_points

print("Пользователь:", user.username)
print("Баланс до теста:", points_before)


# 2. Создаём тестовый клиент и авторизуем пользователя
client = APIClient(HTTP_HOST='localhost')
client.force_authenticate(user=user)

url = '/api/accounts/profile/'


# 3. Проверяем GET-запрос
print("\n=== GET PROFILE ===")

response = client.get(url)

get_data = print_response(response)


# 4. Пробуем изменить баланс через PATCH
print("\n=== PATCH PROFILE ===")

response = client.patch(
    url,
    {'total_points': 9999},
    format='json'
)

patch_data = print_response(response)


# 5. Проверяем баланс непосредственно в базе данных
profile.refresh_from_db()

print("\n=== ПРОВЕРКА БАЛАНСА ===")
print("Баланс до теста:", points_before)
print("Баланс после PATCH:", profile.total_points)

print(
    "Баланс защищён:",
    profile.total_points == points_before
)


# 6. Повторно проверяем GET
print("\n=== ПОВТОРНЫЙ GET ===")

response = client.get(url)

final_data = print_response(response)

if final_data is not None:
    print("Баланс через API:", final_data.get('total_points'))


print("\n=== ТЕСТ ЗАВЕРШЁН ===")