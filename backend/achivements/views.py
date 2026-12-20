from .serializers import AchievementSerializer, UserAchievementSerializer
from rest_framework import permissions, viewsets
from django.contrib.auth import get_user_model
from .models import Achievement, UserAchievement

User = get_user_model()

class AchievementView(viewsets.ReadOnlyModelViewSet):
    queryset = Achievement.objects.all()
    serializer_class = AchievementSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return Achievement.objects.filter(is_active=True)

class UserAchievementView(viewsets.ReadOnlyModelViewSet):
    queryset = UserAchievement.objects.all()
    serializer_class = UserAchievementSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return UserAchievement.objects.filter(user = self.request.user)
