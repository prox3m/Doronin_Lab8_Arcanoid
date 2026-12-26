from django.utils import timezone
from .models import DailyQuest, UserDailyQuest
from game.models import ProcessedGameSession
from game.services import update_leaderboard
from achivements.services import check_user_achievement

def assign_daily_quests(user):
    today = timezone.localdate()
    today_quests = UserDailyQuest.objects.filter(user=user, assigned_at__date=today)

    if today_quests.exists():
        return today_quests
    
    quests = DailyQuest.objects.filter(is_active=True)
    quests = quests.order_by('?')[:3]

    if len(quests) < 3:
        raise ValueError("Недостаточно активных ежедневных заданий")

    for quest in quests:
        UserDailyQuest.objects.create(user=user, quest=quest)
    
    return UserDailyQuest.objects.filter(user=user, assigned_at__date=today)

def process_game_session(session):
    if not session.is_completed:
        raise ValueError("Сессия ещё не завершена")
    
    if ProcessedGameSession.objects.filter(session=session).exists():
        raise ValueError("Сессия уже была обработана")

    user_quests = UserDailyQuest.objects.filter(user=session.user, is_completed=False, assigned_at__date=timezone.localdate())

    profile = session.user.profile
    points_added = 0

    for quest in user_quests:
        data = None

        if quest.quest.quest_type == 'levels':
            data = session.levels_completed
        elif quest.quest.quest_type == 'score':
            data = session.score
        elif quest.quest.quest_type == 'breakables':
            data = session.breakables
        
        quest.progress = min(quest.progress + data, quest.quest.target_value)

        if quest.progress >= quest.quest.target_value:
            quest.is_completed = True
            quest.completed_at = timezone.now()
            points_added += quest.quest.points
        
        quest.save(update_fields=['progress', 'is_completed', 'completed_at'])

    profile.total_points += points_added
    profile.save(update_fields=['total_points'])

    check_user_achievement(session.user)
    update_leaderboard(session)

    ProcessedGameSession.objects.create(session=session)