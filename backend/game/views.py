from datetime import timedelta

from django.utils.dateparse import parse_date
from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import NotFound, PermissionDenied, ValidationError
from rest_framework.response import Response

from daily_quest.services import process_game_session
from .models import GameSession, Leaderboard
from .serializers import GameSessionSerializer, LeaderboardSerializer


class GameSessionView(viewsets.ModelViewSet):
    queryset = GameSession.objects.all()
    serializer_class = GameSessionSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return GameSession.objects.filter(user=self.request.user).order_by('-created_at')

    def perform_create(self, serializer):
        if serializer.validated_data.get('is_completed', False):
            raise PermissionDenied('Новая игровая сессия должна быть незавершённой')

        serializer.save(user=self.request.user, game_state={'status': 'started'}, score=0, level=1, levels_completed=0, breakables=0, time_played=timedelta(0), is_completed=False)

    def update(self, request, *args, **kwargs):
        self.get_object()
        raise PermissionDenied('Используй отдельные действия сохранения или завершения игровой сессии')

    def partial_update(self, request, *args, **kwargs):
        self.get_object()
        raise PermissionDenied('Используй отдельные действия сохранения или завершения игровой сессии')

    def perform_destroy(self, instance):
        if instance.is_completed:
            raise PermissionDenied('Завершённую игровую сессию нельзя удалять')
        instance.delete()

    def _validate_session_payload(self, request, session):
        allowed_fields = {'game_state', 'score', 'level', 'levels_completed', 'breakables', 'time_played'}
        unexpected_fields = set(request.data.keys()) - allowed_fields
        if unexpected_fields:
            raise ValidationError({'detail': f'Недопустимые поля: {", ".join(sorted(unexpected_fields))}'})
        if 'game_state' in request.data and not isinstance(request.data['game_state'], dict):
            raise ValidationError({'game_state': 'Состояние игры должно быть JSON-объектом'})
        serializer = self.get_serializer(session, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        return serializer

    @action(detail=False, methods=['get'], url_path='latest')
    def latest(self, request):
        session = self.get_queryset().filter(is_completed=False).order_by('-updated_at', '-created_at').first()
        if session is None:
            raise NotFound('Нет незавершённого сохранения игры')
        return Response(self.get_serializer(session).data)

    @action(detail=True, methods=['patch'], url_path='save')
    def save_progress(self, request, pk=None):
        session = self.get_object()
        if session.is_completed:
            raise PermissionDenied('Завершённую игровую сессию нельзя изменять')

        serializer = self._validate_session_payload(request, session)
        session = serializer.save()
        return Response(self.get_serializer(session).data, status=status.HTTP_200_OK)

    @action(detail=True, methods=['post'], url_path='complete')
    def complete(self, request, pk=None):
        session = self.get_object()
        if session.is_completed:
            raise PermissionDenied('Игровая сессия уже завершена')

        required_fields = {'game_state', 'score', 'level', 'levels_completed', 'breakables', 'time_played'}
        missing_fields = required_fields - set(request.data.keys())
        if missing_fields:
            raise ValidationError({'detail': f'Для завершения сессии не хватает полей: {", ".join(sorted(missing_fields))}'})

        serializer = self._validate_session_payload(request, session)
        session = serializer.save(is_completed=True)

        if isinstance(session.game_state, dict):
            session.game_state['status'] = 'completed'
            session.save(update_fields=['game_state', 'updated_at'])

        process_game_session(session)
        return Response(self.get_serializer(session).data, status=status.HTTP_200_OK)


class LeaderboardView(viewsets.ReadOnlyModelViewSet):
    queryset = Leaderboard.objects.all()
    serializer_class = LeaderboardSerializer
    permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        queryset = Leaderboard.objects.select_related('user').order_by('-score', 'date_achieved')

        date_from_value = self.request.query_params.get('date_from')
        date_to_value = self.request.query_params.get('date_to')

        if date_from_value:
            date_from = parse_date(date_from_value)
            if date_from is None:
                raise ValidationError({'date_from': 'Используй формат даты YYYY-MM-DD'})
            queryset = queryset.filter(date_achieved__date__gte=date_from)

        if date_to_value:
            date_to = parse_date(date_to_value)
            if date_to is None:
                raise ValidationError({'date_to': 'Используй формат даты YYYY-MM-DD'})
            queryset = queryset.filter(date_achieved__date__lte=date_to)

        if date_from_value and date_to_value and date_from > date_to:
            raise ValidationError({'date_to': 'Дата окончания не может быть раньше даты начала'})

        return queryset
