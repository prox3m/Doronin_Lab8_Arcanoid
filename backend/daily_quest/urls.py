from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import DailyQuestView, UserDailyQuestView, AssignDailyQuestView

router = DefaultRouter()
router.register(r'daily-quest', DailyQuestView, basename='daily-quest')
router.register(r'user-daily-quest', UserDailyQuestView, basename='user-daily-quest')

urlpatterns = [
    path('daily-quest/assign/', AssignDailyQuestView.as_view(), name='daily-quest-assign'),
    path('', include(router.urls)),
]