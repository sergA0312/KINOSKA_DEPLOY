from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from posts.views import home_view, posts_view, post_create_view, post_detail_view
from users.views import register_view, login_view, logout_view, profile_view, edit_profile_view, toggle_favorite_view, \
    verify_email_view, search_suggestions_view, toggle_follow_view, chat_view

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', home_view, name='home'),
    path('posts/', posts_view, name='posts_list'),
    path('posts/create/', post_create_view, name='post_create'),
    path('posts/<int:post_id>/', post_detail_view, name='post_detail'),
    path('posts/<int:post_id>/favorite/', toggle_favorite_view, name='toggle_favorite'),

    path('register/', register_view, name='register'),
    path('login/', login_view, name='login'),
    path('logout/', logout_view, name='logout'),
    path('register/verify/', verify_email_view, name='verify_email'),
    path('posts/search-suggest/', search_suggestions_view, name='search_suggest'),

    # Сначала редактирование, потом профиль юзера
    path('profile/edit/', edit_profile_view, name='edit_profile'),
    path('profile/<str:username>/', profile_view, name='profile'),

    path('accounts/', include('allauth.urls')),
   path('profile/<str:username>/follow/', toggle_follow_view, name='toggle_follow'),
   path('chat/<str:username>/', chat_view, name='chat'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)