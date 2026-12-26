from django.shortcuts import render
from .serializers import GameSessionSerializer, LeaderboardSerializer
from rest_framework import permissions, viewsets
from django.contrib.auth import get_user_model
from .models import GameSession, Leaderboard

User = get_user_model()

class GameSessionView(viewsets.ModelViewSet):
    queryset = GameSession.objects.all()
    serializer_class = GameSessionSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return GameSession.objects.filter(user=self.request.user)
    
    def perform_create(self, serializer):
        serializer.save(user = self.request.user)

class LeaderboardView(viewsets.ReadOnlyModelViewSet):
    queryset = Leaderboard.objects.all()
    serializer_class = LeaderboardSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Leaderboard.objects.select_related('user').order_by('-score', 'date_achieved')