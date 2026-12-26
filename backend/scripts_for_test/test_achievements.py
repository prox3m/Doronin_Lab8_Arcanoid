from datetime import timedelta

from django.contrib.auth import get_user_model

from accounts.models import UserProfile
from game.models import GameSession
from achivements.models import Achievement, UserAchievement
from achivements.services import check_user_achievement


User = get_user_model()

# Создаём отдельного тестового пользователя
username = 'achievement_test_user'

if User.objects.filter(username=username).exists():
    print('Тестовый пользователь уже существует. Удали его или выбери другое имя.')
else:
    user = User.objects.create_user(
        username=username,
        password='testpassword123'
    )

    profile = UserProfile.objects.create(user=user)

    # Создаём два активных достижения
    achievement_score = Achievement.objects.create(
        title='TEST Очки',
        description='Набрать 100 очков',
        points=50,
        is_active=True,
        achievement_type='score',
        target_value=100,
        icon='test.png'
    )

    achievement_levels = Achievement.objects.create(
        title='TEST Уровни',
        description='Пройти 2 уровня',
        points=30,
        is_active=True,
        achievement_type='levels',
        target_value=2,
        icon='test.png'
    )

    # Создаём одно неактивное достижение
    achievement_inactive = Achievement.objects.create(
        title='TEST Неактивное',
        description='Набрать 1 очко',
        points=999,
        is_active=False,
        achievement_type='score',
        target_value=1,
        icon='test.png'
    )

    # Создаём завершённую игровую сессию
    GameSession.objects.create(
        user=user,
        score=150,
        level=2,
        levels_completed=2,
        breakables=10,
        time_played=timedelta(minutes=5),
        is_completed=True
    )

    print('\n--- ПЕРВАЯ ПРОВЕРКА ---')

    check_user_achievement(user)

    print('Полученные достижения:')
    for item in UserAchievement.objects.filter(user=user):
        print(item.achievement.title)

    print('Баланс очков:', profile.total_points)

    print('\n--- ПОВТОРНАЯ ПРОВЕРКА ---')

    check_user_achievement(user)

    print('Количество полученных достижений:',
          UserAchievement.objects.filter(user=user).count())

    profile.refresh_from_db()
    print('Баланс очков после повторной проверки:', profile.total_points)