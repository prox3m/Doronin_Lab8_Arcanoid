from rest_framework.test import APIClient
from game.models import GameSession

# Берём пользователя из существующей сессии
session = GameSession.objects.first()

if session is None:
    print("Нет пользователей для тестирования")
else:
    client = APIClient(HTTP_HOST='127.0.0.1')
    client.force_authenticate(user=session.user)

    # Считаем количество сессий пользователя до теста
    before_count = GameSession.objects.filter(
        user=session.user
    ).count()

    # Пытаемся создать сразу завершённую сессию
    response = client.post(
        '/api/session/',
        {
            'score': 999999,
            'level': 1,
            'levels_completed': 1,
            'breakables': 10,
            'time_played': '00:00:10',
            'is_completed': True
        },
        format='json'
    )

    # Считаем количество сессий после теста
    after_count = GameSession.objects.filter(
        user=session.user
    ).count()

    print("Попытка создать завершённую сессию:")
    print("Status:", response.status_code)
    print("Response:", getattr(response, 'data', response.content))

    print("\nКоличество сессий до:", before_count)
    print("Количество сессий после:", after_count)

    if response.status_code == 403 and before_count == after_count:
        print("\nТЕСТ ПРОЙДЕН: создание завершённой сессии запрещено!")
    else:
        print("\nТЕСТ НЕ ПРОЙДЕН: необходимо проверить защиту.")