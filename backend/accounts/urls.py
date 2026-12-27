from django.urls import path
from .views import UserRegistrationView, UserProfileView, PublicUserProfileView

urlpatterns = [
    path('accounts/register/', UserRegistrationView.as_view(), name='register'),
    path('accounts/profile/', UserProfileView.as_view(), name='profile'),
    path('accounts/public/<str:username>/', PublicUserProfileView.as_view(), name='public-profile'),
]
