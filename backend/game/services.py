from .models import Leaderboard
from django.utils import timezone

def update_leaderboard(session):
    if not session.is_completed:
        raise ValueError("Сессия не завершена")

    user_leaderboard, created = Leaderboard.objects.get_or_create(
        user=session.user,
        defaults={
            'score': session.score,
            'date_achieved': timezone.now()
        }
    )

    if not created and session.score > user_leaderboard.score:
        user_leaderboard.score = session.score
        user_leaderboard.date_achieved = timezone.now()
        user_leaderboard.save(update_fields=['score', 'date_achieved'])