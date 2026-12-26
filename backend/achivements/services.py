from django.db.models import Sum, Count
from game.models import GameSession
from .models import UserAchievement, Achievement

def get_user_statistics(user):
    sessions = GameSession.objects.filter(user=user, is_completed=True)

    statistics = sessions.aggregate(
        total_score=Sum('score'),
        total_levels=Sum('levels_completed'),
        total_breakables=Sum('breakables'),
        total_sessions=Count('id')
    )

    return {
        'score': statistics['total_score'] or 0,
        'levels': statistics['total_levels'] or 0,
        'breakables': statistics['total_breakables'] or 0,
        'sessions': statistics['total_sessions']
    }

def check_user_achievement(user):
    user_stats = get_user_statistics(user)
    achievements = Achievement.objects.filter(is_active=True)
    user_achievements = UserAchievement.objects.filter(user=user).values_list('achievement_id', flat=True)
    profile = user.profile

    for achievement in achievements:
        if achievement.id in user_achievements:
            continue

        if user_stats[achievement.achievement_type] >= achievement.target_value:
            UserAchievement.objects.create(user=user, achievement=achievement)

            profile.total_points += achievement.points
            profile.save(update_fields=['total_points'])