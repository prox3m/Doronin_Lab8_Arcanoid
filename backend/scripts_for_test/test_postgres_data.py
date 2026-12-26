from django.contrib.auth import get_user_model

from accounts.models import UserProfile
from game.models import GameSession, ProcessedGameSession, Leaderboard
from achivements.models import Achievement, UserAchievement
from daily_quest.models import DailyQuest, UserDailyQuest

User = get_user_model()

models_to_check = {
    'Пользователи': User,
    'Профили': UserProfile,
    'Игровые сессии': GameSession,
    'Обработанные сессии': ProcessedGameSession,
    'Достижения': Achievement,
    'Полученные достижения': UserAchievement,
    'Ежедневные задания': DailyQuest,
    'Назначенные задания': UserDailyQuest,
    'Записи таблицы лидеров': Leaderboard,
}

print('ПРОВЕРКА ДАННЫХ POSTGRESQL\n')

for name, model in models_to_check.items():
    print(f'{name}: {model.objects.count()}')

print('\nПРОВЕРКА ТАБЛИЦЫ ЛИДЕРОВ\n')

for entry in Leaderboard.objects.select_related('user').order_by('-score')[:10]:
    print(f'{entry.user.username}: {entry.score} очков')

print('\nПроверка завершена!')
