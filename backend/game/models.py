from django.db import models
from django.conf import settings
from django.utils import timezone
from common.models import TimeStampedModel

class GameSession(TimeStampedModel):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, verbose_name="Пользовательская сессия", on_delete=models.CASCADE)
    game_state = models.JSONField(default=dict)
    score = models.PositiveIntegerField()
    level = models.PositiveIntegerField()
    levels_completed = models.PositiveIntegerField(default=0)
    breakables = models.PositiveIntegerField(default=0)
    time_played = models.DurationField()
    is_completed = models.BooleanField(default=False)
    
    class Meta:
        ordering = ['user']
    
    def __str__(self):
        return f'User #{self.pk} {self.user.username}: state:{self.game_state}; level-{self.level}/{self.levels_completed}; score-{self.score}; isDone-{self.is_completed}; timePlayed-{self.time_played}'

class ProcessedGameSession(TimeStampedModel):
    session = models.OneToOneField(GameSession, verbose_name="Обработанная игровая сессия", on_delete=models.CASCADE)

    def __str__(self):
        return f'Processed session #{self.pk}: {self.session}'

class Leaderboard(TimeStampedModel):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, verbose_name="Пользователь таблицы лидеров", on_delete=models.CASCADE)
    score = models.PositiveIntegerField()
    date_achieved = models.DateTimeField(default=timezone.now)
    
    class Meta:
        ordering = ['-score', 'date_achieved']

    def __str__(self):
        return f'User #{self.pk} {self.user.username} - score:{self.score}'