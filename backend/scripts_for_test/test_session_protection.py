
from rest_framework.test import APIClient
from game.models import GameSession


def show_response(response):
    if hasattr(response, 'data'):
        return response.data

    return response.content.decode('utf-8', errors='replace')


# Находим последнюю завершённую сессию
session = GameSession.objects.filter(
    is_completed=True
).order_by('-created_at').first()


if session is None:
    print("Нет завершённых игровых сессий для проверки")

else:
    # Создаём авторизованного клиента
    client = APIClient(HTTP_HOST='127.0.0.1')
    client.force_authenticate(user=session.user)

    url = f'/api/session/{session.id}/'

    original_score = session.score

    print(f"Проверяем сессию №{session.id}")
    print(f"Исходный счёт: {original_score}")
    print("-" * 50)

    # 1. Проверяем изменение завершённой сессии
    patch_response = client.patch(
        url,
        {'score': original_score + 1000},
        format='json'
    )

    print("Попытка изменить завершённую сессию:")
    print("Status:", patch_response.status_code)
    print("Response:", show_response(patch_response))

    # 2. Проверяем удаление завершённой сессии
    delete_response = client.delete(url)

    print("\nПопытка удалить завершённую сессию:")
    print("Status:", delete_response.status_code)
    print("Response:", show_response(delete_response))

    # 3. Проверяем состояние записи в базе
    session.refresh_from_db()

    session_exists = GameSession.objects.filter(
        id=session.id
    ).exists()

    print("\nИтоговая проверка:")
    print("Сессия существует:", session_exists)
    print("Счёт после проверок:", session.score)
    print("Сессия завершена:", session.is_completed)

    print("-" * 50)

    # 4. Проверяем результаты
    if (
        patch_response.status_code == 403
        and delete_response.status_code == 403
        and session_exists
        and session.score == original_score
        and session.is_completed
    ):
        print("ТЕСТ ПРОЙДЕН: защита завершённых сессий работает!")
    else:
        print("ТЕСТ НЕ ПРОЙДЕН: обнаружена проблема с защитой.")
