from django.db import models
from django.conf import settings
from common.models import TimeStampedModel

class UserProfile(TimeStampedModel):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='profile')
    avatar = models.ImageField(upload_to="avatars/", height_field=None, width_field=None, max_length=100, blank=True)
    bio = models.TextField(max_length=500, blank=True)
    date_of_birth = models.DateField(auto_now=False, auto_now_add=False, null=True, blank=True)
    total_points = models.PositiveIntegerField(default=0)
    
    class Meta:
        ordering = ['user']
    
    def __str__(self):
        return f'User #{self.pk} {self.user.username} - {self.bio}'