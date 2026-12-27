from django.contrib.auth import get_user_model
from .models import UserProfile
from rest_framework import serializers

User = get_user_model()

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ('username', 'password', 'email', 'first_name', 'last_name')
        extra_kwargs = {
            'password': {'write_only': True}
        }
    
    def create(self, validated_data):
        user = User.objects.create_user(**validated_data)
        UserProfile.objects.create(user = user)
        return user

    def validate_username(self, value):
        value = value.strip()

        if not value:
            raise serializers.ValidationError('Имя пользователя должно быть не пустым')

        if User.objects.filter(username = value).exists():
            raise serializers.ValidationError('Имя пользователя уже занято')

        return value

    def validate_password(self, value):
        if len(value) < 6:
            raise serializers.ValidationError('Пароль должен состоять из 6 и более символов')

        sripVal = value.strip()

        if value != sripVal:
            raise serializers.ValidationError('Пробелы в начале или в коце пароля не допустимы')

        return sripVal

class UserProfileSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source='user.username', read_only=True)

    class Meta:
        model = UserProfile
        fields = ('id', 'username', 'avatar', 'bio', 'date_of_birth', 'total_points', 'created_at', 'updated_at')
        read_only_fields = ('id', 'username', 'total_points', 'created_at', 'updated_at')

class PublicUserProfileSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source='user.username', read_only=True)

    class Meta:
        model = UserProfile
        fields = ('username', 'avatar', 'bio', 'total_points', 'created_at')
        read_only_fields = fields
