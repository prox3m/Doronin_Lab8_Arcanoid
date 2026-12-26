from django.contrib.auth import get_user_model
from django.utils import timezone
from datetime import timedelta

from accounts.models import UserProfile
from game.models import GameSession, ProcessedGameSession
from daily_quest.models import UserDailyQuest
from daily_quest.services import assign_daily_quests, process_game_session

User = get_user_model()

# 1. Получаем пользователя и его профиль
user = User.objects.first()

if user is None:
    raise ValueError("Пользователи не найдены")

profile, created = UserProfile.objects.get_or_create(user=user)

profile.refresh_from_db()

print("Пользователь:", user.username)
print("Баланс до обработки:", profile.total_points)

# 2. Назначаем ежедневные задания
assign_daily_quests(user)

today = timezone.localdate()

today_quests = list(
    UserDailyQuest.objects.filter(
        user=user,
        assigned_at__date=today
    ).select_related('quest')
)

print("\n=== ЕЖЕДНЕВНЫЕ ЗАДАНИЯ ===")

for quest in today_quests:
    print(
        quest.quest.title,
        "| Тип:", quest.quest.quest_type,
        "| Прогресс:", quest.progress,
        "| Цель:", quest.quest.target_value,
        "| Выполнено:", quest.is_completed
    )

# 3. Определяем задания, которые ещё не выполнены
unfinished_quests = [
    quest for quest in today_quests
    if not quest.is_completed
]

if not unfinished_quests:
    raise ValueError(
        "Все сегодняшние задания уже выполнены. "
        "Для нового теста используйте пользователя с незавершёнными заданиями."
    )

# 4. Рассчитываем необходимые игровые показатели
needed = {
    'levels': 0,
    'score': 0,
    'breakables': 0
}

for quest in unfinished_quests:
    quest_type = quest.quest.quest_type

    remaining = max(
        quest.quest.target_value - quest.progress,
        0
    )

    needed[quest_type] = max(
        needed[quest_type],
        remaining
    )

expected_points = sum(
    quest.quest.points
    for quest in unfinished_quests
)

print("\n=== ПАРАМЕТРЫ ТЕСТОВОЙ СЕССИИ ===")
print("Уровни:", needed['levels'])
print("Очки:", needed['score'])
print("Разбитые блоки:", needed['breakables'])
print("Ожидаемая награда:", expected_points)

# 5. Создаём завершённую игровую сессию
session = GameSession.objects.create(
    user=user,
    score=needed['score'],
    level=max(1, needed['levels']),
    levels_completed=needed['levels'],
    breakables=needed['breakables'],
    time_played=timedelta(minutes=5),
    is_completed=True
)

print("\nСоздана игровая сессия:", session.pk)

# 6. Обрабатываем игровую сессию
process_game_session(session)

# 7. Проверяем прогресс заданий
print("\n=== ПРОГРЕСС ПОСЛЕ ОБРАБОТКИ ===")

today_quests = UserDailyQuest.objects.filter(
    user=user,
    assigned_at__date=today
).select_related('quest')

for quest in today_quests:
    print(
        quest.quest.title,
        "| Прогресс:", quest.progress,
        "| Цель:", quest.quest.target_value,
        "| Выполнено:", quest.is_completed
    )

# 8. Проверяем начисление очков
profile.refresh_from_db()

points_after_first = profile.total_points

print("\n=== ПРОВЕРКА БАЛАНСА ===")
print("Баланс до обработки:", profile.total_points - expected_points)
print("Баланс после обработки:", points_after_first)
print("Ожидалось начислить:", expected_points)
print("Фактически начислено:", points_after_first - (profile.total_points - expected_points))

# 9. Сохраняем состояние прогресса перед повторной обработкой
progress_after_first = {
    quest.pk: (
        quest.progress,
        quest.is_completed,
        quest.completed_at
    )
    for quest in today_quests
}

# 10. Проверяем повторную обработку
print("\n=== ПРОВЕРКА ПОВТОРНОЙ ОБРАБОТКИ ===")

try:
    process_game_session(session)
    print("ОШИБКА: повторная обработка разрешена!")
except ValueError as error:
    print("Повторная обработка заблокирована:", error)

# 11. Проверяем, что баланс и прогресс не изменились
profile.refresh_from_db()

quests_after_repeat = UserDailyQuest.objects.filter(
    user=user,
    assigned_at__date=today
)

progress_after_repeat = {
    quest.pk: (
        quest.progress,
        quest.is_completed,
        quest.completed_at
    )
    for quest in quests_after_repeat
}

print("\n=== ИТОГОВАЯ ПРОВЕРКА ===")

print(
    "Баланс не изменился:",
    profile.total_points == points_after_first
)

print(
    "Прогресс заданий не изменился:",
    progress_after_first == progress_after_repeat
)

print(
    "Сессия зарегистрирована как обработанная:",
    ProcessedGameSession.objects.filter(session=session).exists()
)

print("\n=== ТЕСТ ЗАВЕРШЁН ===")