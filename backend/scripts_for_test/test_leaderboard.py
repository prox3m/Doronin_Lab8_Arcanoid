
from datetime import timedelta

from django.contrib.auth import get_user_model
from game.models import GameSession, Leaderboard
from game.services import update_leaderboard

User = get_user_model()

# Создаём отдельного тестового пользователя
user, _ = User.objects.get_or_create(
    username='leaderboard_test_user'
)

# Удаляем старый рекорд, если скрипт запускался ранее
Leaderboard.objects.filter(user=user).delete()


def create_session(score, is_completed=True):
    return GameSession.objects.create(
        user=user,
        score=score,
        level=1,
        time_played=timedelta(minutes=1),
        is_completed=is_completed
    )


# --------------------------------------------------
# ТЕСТ 1. Создание первого рекорда
# --------------------------------------------------

session1 = create_session(500)
update_leaderboard(session1)

entry = Leaderboard.objects.get(user=user)

assert entry.score == 500

print('ТЕСТ 1. Первый рекорд')
print('Результат:', entry.score)


# --------------------------------------------------
# ТЕСТ 2. Обновление рекорда
# --------------------------------------------------

session2 = create_session(800)
update_leaderboard(session2)

entry.refresh_from_db()

assert entry.score == 800

print('\nТЕСТ 2. Улучшение рекорда')
print('Результат:', entry.score)


# --------------------------------------------------
# ТЕСТ 3. Результат ниже рекорда
# --------------------------------------------------

date_before = entry.date_achieved

session3 = create_session(600)
update_leaderboard(session3)

entry.refresh_from_db()

assert entry.score == 800
assert entry.date_achieved == date_before

print('\nТЕСТ 3. Результат ниже рекорда')
print('Результат остался:', entry.score)


# --------------------------------------------------
# ТЕСТ 4. Незавершённая игровая сессия
# --------------------------------------------------

session4 = create_session(1000, is_completed=False)

try:
    update_leaderboard(session4)
except ValueError as error:
    print('\nТЕСТ 4. Незавершённая сессия')
    print('Получена ожидаемая ошибка:', error)
else:
    raise AssertionError('Незавершённая сессия не была отклонена')

entry.refresh_from_db()

assert entry.score == 800

print('Рекорд не изменился:', entry.score)

print('\nВсе тесты успешно пройдены!')
