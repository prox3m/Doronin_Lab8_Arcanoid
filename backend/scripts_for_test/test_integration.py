
from datetime import timedelta

from django.contrib.auth import get_user_model

from accounts.models import UserProfile
from game.models import GameSession, ProcessedGameSession
from daily_quest.models import DailyQuest, UserDailyQuest
from daily_quest.services import process_game_session
from achivements.models import Achievement, UserAchievement


User = get_user_model()

username = 'integration_test_user'

if User.objects.filter(username=username).exists():
    print('Тестовый пользователь уже существует!')
else:
    # 1. Создаём пользователя и профиль
    user = User.objects.create_user(
        username=username,
        password='testpassword123'
    )

    profile = UserProfile.objects.create(user=user)

    # 2. Создаём ежедневные задания
    quest_score = DailyQuest.objects.create(
        title='TEST Набрать очки',
        quest_type='score',
        target_value=500,
        description='Набрать 500 очков',
        points=50,
        is_active=True
    )

    quest_levels = DailyQuest.objects.create(
        title='TEST Пройти уровни',
        quest_type='levels',
        target_value=3,
        description='Пройти 3 уровня',
        points=30,
        is_active=True
    )

    quest_breakables = DailyQuest.objects.create(
        title='TEST Разрушитель',
        quest_type='breakables',
        target_value=100,
        description='Разбить 100 блоков',
        points=20,
        is_active=True
    )

    # Назначаем пользователю три задания
    UserDailyQuest.objects.create(user=user, quest=quest_score)
    UserDailyQuest.objects.create(user=user, quest=quest_levels)
    UserDailyQuest.objects.create(user=user, quest=quest_breakables)

    # 3. Создаём достижения
    achievement_score = Achievement.objects.create(
        title='INTEGRATION Очки',
        description='Набрать 1000 очков',
        points=100,
        is_active=True,
        achievement_type='score',
        target_value=1000,
        icon='test.png'
    )

    achievement_sessions = Achievement.objects.create(
        title='INTEGRATION Игрок',
        description='Завершить 1 игровую сессию',
        points=40,
        is_active=True,
        achievement_type='sessions',
        target_value=1,
        icon='test.png'
    )

    # 4. Создаём завершённую игровую сессию
    session = GameSession.objects.create(
        user=user,
        score=1200,
        level=3,
        levels_completed=3,
        breakables=120,
        time_played=timedelta(minutes=10),
        is_completed=True
    )

    print('\n--- ПЕРВАЯ ОБРАБОТКА ---')

    process_game_session(session)

    # Обновляем профиль из базы данных
    profile.refresh_from_db()

    print('\nЕжедневные задания:')
    for item in UserDailyQuest.objects.filter(user=user):
        print(
            item.quest.title,
            item.progress,
            '/',
            item.quest.target_value,
            'Выполнено:',
            item.is_completed
        )

    print('\nПолученные достижения:')
    for item in UserAchievement.objects.filter(user=user):
        print(item.achievement.title, item.achievement.points)

    print('\nБаланс очков:', profile.total_points)

    print(
        'Сессия обработана:',
        ProcessedGameSession.objects.filter(session=session).exists()
    )

    print('\n--- ПОВТОРНАЯ ОБРАБОТКА ---')

    try:
        process_game_session(session)
    except ValueError as error:
        print('Повторная обработка заблокирована:', error)

    profile.refresh_from_db()

    print(
        'Количество достижений:',
        UserAchievement.objects.filter(user=user).count()
    )
    print('Баланс после повторной обработки:', profile.total_points)
