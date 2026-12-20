from django.db import models
from django.conf import settings
from common.models import TimeStampedModel


class GameSession(TimeStampedModel):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, verbose_name="Пользовательская сессия", on_delete=models.CASCADE)
    game_state = models.JSONField(default=dict)
    score = models.PositiveIntegerField()
    level = models.PositiveIntegerField()
    time_played = models.DurationField()
    is_completed = models.BooleanField(default=False)
    
    class Meta:
        ordering = ['user']
    
    def __str__(self):
        return f'User #{self.pk} {self.user.username}: state:{self.game_state}; level-{self.level}; score-{self.score}; isDone-{self.is_completed}; timePlayed-{self.time_played}'

class Leaderboard(TimeStampedModel):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, verbose_name="Пользователь таблицы лидеров", on_delete=models.CASCADE)
    score = models.PositiveIntegerField()
    rank = models.PositiveIntegerField()
    date_achieved = models.DateTimeField(auto_now=False, auto_now_add=True)
    
    
    class Meta:
        ordering = ['-score']

    def __str__(self):
        return f'User #{self.pk} {self.user.username} - rank:{self.rank} dateAchived:{self.date_achieved}'