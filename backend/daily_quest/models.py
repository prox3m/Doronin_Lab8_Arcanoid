from django.db import models
from django.conf import settings
from common.models import TimeStampedModel

class DailyQuest(TimeStampedModel):
    QUEST_TYPE_CHOICES = [
        ('levels', 'Пройти уровни'),
        ('score', 'Получить очки'),
        ('breakables', 'Разбить блоки'),
    ]
    
    title = models.CharField(max_length=50)
    quest_type = models.CharField(max_length=20, choices=QUEST_TYPE_CHOICES)
    target_value = models.PositiveIntegerField()
    description = models.TextField()
    points = models.PositiveIntegerField()
    is_active = models.BooleanField(default=True)
    last_processed_session = models.ForeignKey('game.GameSession', on_delete=models.SET_NULL, null=True, blank=True)

    class Meta:
        ordering=['points']
    
    def __str__(self):
        return f'Daily Quest #{self.pk} {self.title}: {self.points} / {self.is_active}'

class UserDailyQuest(TimeStampedModel):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, verbose_name="Задание пользователя", on_delete=models.CASCADE)
    quest = models.ForeignKey(DailyQuest, verbose_name="Задание", on_delete=models.CASCADE)
    assigned_at = models.DateTimeField(auto_now_add=True)
    progress = models.PositiveIntegerField(default=0)
    is_completed = models.BooleanField(default=False)
    completed_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        ordering = ['-assigned_at']

    def __str__(self):
        return f'User #{self.pk} {self.user.username}: {self.quest} | {self.completed_at}'