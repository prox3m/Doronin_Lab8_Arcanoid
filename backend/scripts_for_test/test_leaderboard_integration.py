
from datetime import timedelta

from django.contrib.auth import get_user_model

from accounts.models import UserProfile
from game.models import GameSession, Leaderboard, ProcessedGameSession
from daily_quest.models import DailyQuest, UserDailyQuest
from daily_quest.services import process_game_session
from achivements.models import UserAchievement

User = get_user_model()

# --------------------------------------------------
# ПОДГОТОВКА ТЕСТОВОГО ПОЛЬЗОВАТЕЛЯ
# --------------------------------------------------

user, _ = User.objects.get_or_create(
    username='leaderboard_integration_user'
)

# Очищаем результаты предыдущих запусков
GameSession.objects.filter(user=user).delete()
Leaderboard.objects.filter(user=user).delete()
UserDailyQuest.objects.filter(user=user).delete()
UserAchievement.objects.filter(user=user).delete()

# Проверяем наличие профиля
profile, _ = UserProfile.objects.get_or_create(user=user)
profile.total_points = 0
profile.save(update_fields=['total_points'])

# Создаём ежедневное задание для проверки интеграции
quest, _ = DailyQuest.objects.get_or_create(
    title='TEST Leaderboard integration',
    defaults={
        'quest_type': 'score',
        'target_value': 10000,
        'description': 'Тестовое задание для интеграции',
        'points': 10,
        'is_active': True
    }
)

# Обновляем параметры задания на случай повторного запуска
quest.quest_type = 'score'
quest.target_value = 10000
quest.points = 10
quest.is_active = True
quest.save()

UserDailyQuest.objects.create(user=user, quest=quest)


def create_session(score, is_completed=True):
    return GameSession.objects.create(
        user=user,
        score=score,
        level=1,
        levels_completed=0,
        breakables=0,
        time_played=timedelta(minutes=1),
        is_completed=is_completed
    )


# --------------------------------------------------
# ТЕСТ 1. Незавершённая сессия
# --------------------------------------------------

session0 = create_session(1000, is_completed=False)

try:
    process_game_session(session0)
except ValueError as error:
    print('ТЕСТ 1. Незавершённая сессия')
    print('Получена ожидаемая ошибка:', error)
else:
    raise AssertionError('Незавершённая сессия была обработана')

assert not ProcessedGameSession.objects.filter(
    session=session0
).exists()

assert not Leaderboard.objects.filter(user=user).exists()


# --------------------------------------------------
# ТЕСТ 2. Первая завершённая сессия
# --------------------------------------------------

session1 = create_session(500)
process_game_session(session1)

entry = Leaderboard.objects.get(user=user)

assert entry.score == 500
assert ProcessedGameSession.objects.filter(session=session1).exists()

print('\nТЕСТ 2. Первая завершённая сессия')
print('Рекорд:', entry.score)


# --------------------------------------------------
# ТЕСТ 3. Улучшение рекорда
# --------------------------------------------------

session2 = create_session(800)
process_game_session(session2)

entry.refresh_from_db()

assert entry.score == 800
assert ProcessedGameSession.objects.filter(session=session2).exists()

print('\nТЕСТ 3. Улучшение рекорда')
print('Рекорд:', entry.score)


# --------------------------------------------------
# ТЕСТ 4. Результат ниже рекорда
# --------------------------------------------------

session3 = create_session(600)
process_game_session(session3)

entry.refresh_from_db()

assert entry.score == 800
assert ProcessedGameSession.objects.filter(session=session3).exists()

print('\nТЕСТ 4. Результат ниже рекорда')
print('Рекорд остался:', entry.score)


# --------------------------------------------------
# ТЕСТ 5. Повторная обработка сессии
# --------------------------------------------------

try:
    process_game_session(session2)
except ValueError as error:
    print('\nТЕСТ 5. Повторная обработка')
    print('Получена ожидаемая ошибка:', error)
else:
    raise AssertionError('Повторная обработка не была заблокирована')

entry.refresh_from_db()

assert entry.score == 800

# --------------------------------------------------
# ИТОГОВАЯ ПРОВЕРКА
# --------------------------------------------------

daily_quest = UserDailyQuest.objects.get(user=user, quest=quest)

assert daily_quest.progress == 1900
assert not daily_quest.is_completed

assert ProcessedGameSession.objects.filter(
    session__user=user
).count() == 3

print('\nИТОГОВАЯ ПРОВЕРКА')
print('Рекорд игрока:', entry.score)
print('Прогресс ежедневного задания:', daily_quest.progress)
print(
    'Обработанных игровых сессий:',
    ProcessedGameSession.objects.filter(session__user=user).count()
)

print('\nВсе интеграционные тесты успешно пройдены!')
