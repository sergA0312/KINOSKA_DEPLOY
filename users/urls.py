from django.urls import path
from users.views import profile_view

urlpatterns = [
    # Теперь профиль доступен по адресу /profile/имя_пользователя/
    path('profile/<str:username>/', profile_view, name='profile'),
]