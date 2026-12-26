from django.db import models
from django.conf import settings
from common.models import TimeStampedModel

class Achievement(TimeStampedModel):
    ACHIEVEMENT_TYPE_CHOICES = [
        ('score', 'Набрать очки'),
        ('levels', 'Пройти уровни'),
        ('breakables', 'Разбить блоки'),
        ('sessions', 'Завершить игровые сессии'),
    ]

    title = models.CharField(max_length=50)
    description = models.TextField()
    icon = models.ImageField(upload_to="achievements/")
    points = models.PositiveIntegerField()
    is_active = models.BooleanField(default=True)
    achievement_type = models.CharField(max_length=30, choices=ACHIEVEMENT_TYPE_CHOICES, default='score')
    target_value = models.PositiveIntegerField(default=1)

    class Meta:
        ordering=['title']
    
    def __str__(self):
        return f'Achievement #{self.pk} {self.title}: {self.points} points / Target: {self.target_value}'

class UserAchievement(TimeStampedModel):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, verbose_name="Достижения пользователя", on_delete=models.CASCADE)
    achievement = models.ForeignKey(Achievement, verbose_name="Достижение", on_delete=models.CASCADE)
    unlocked_at = models.DateTimeField(auto_now=False, auto_now_add=True)
    
    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['user', 'achievement'],
                name='unique_user_achievement'
            )
        ]
        ordering = ['-unlocked_at']

    def __str__(self):
        return f'User #{self.pk} {self.user.username}: {self.achievement} | {self.unlocked_at}'