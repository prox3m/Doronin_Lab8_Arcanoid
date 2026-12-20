from django.urls import path
from rest_framework.routers import DefaultRouter
from .views import GameSessionView, LeaderboardView

router = DefaultRouter()
router.register(r'session', GameSessionView, basename='session')
router.register(r'leaderboard', LeaderboardView, basename='leaderboard')

urlpatterns = router.urls