from django.urls import path
from rest_framework.routers import DefaultRouter
from .views import AchievementView, UserAchievementView

router = DefaultRouter()
router.register(r'achievements', AchievementView, basename='achievements')
router.register(r'user-achievements', UserAchievementView, basename='user-achievements')

urlpatterns = router.urls