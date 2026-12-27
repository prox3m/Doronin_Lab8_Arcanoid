from .serializers import DailyQuestSerializer, UserDailyQuestSerializer
from rest_framework import permissions, viewsets, generics
from rest_framework.response import Response
from rest_framework.exceptions import ValidationError
from .models import DailyQuest, UserDailyQuest
from .services import assign_daily_quests

class DailyQuestView(viewsets.ReadOnlyModelViewSet):
    queryset = DailyQuest.objects.all()
    serializer_class = DailyQuestSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return DailyQuest.objects.filter(is_active=True)

class UserDailyQuestView(viewsets.ReadOnlyModelViewSet):
    queryset = UserDailyQuest.objects.all()
    serializer_class = UserDailyQuestSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return UserDailyQuest.objects.filter(user = self.request.user)

class AssignDailyQuestView(generics.GenericAPIView):
    serializer_class = UserDailyQuestSerializer
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, *args, **kwargs):
        try:
            daily_quests = assign_daily_quests(self.request.user)
        except ValueError as error:
            raise ValidationError({'detail': str(error)})
        serializer = self.get_serializer(daily_quests, many=True)
        return Response(serializer.data)