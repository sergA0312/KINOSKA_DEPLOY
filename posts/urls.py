from django.urls import path, include

from users.views import register_view, login_view, logout_view, edit_profile_view
from .views import home_view, posts_view, post_create_view, post_detail_view
from users.views import profile_view


urlpatterns = [
    path('', home_view, name='home'),
    path('posts/', posts_view, name='posts_list'),
    path('posts/create/', post_create_view, name='post_create'),  # ✅
    path('posts/<int:post_id>/', post_detail_view, name='post_detail'),
    path('register/', register_view, name='register'),
    path('login/', login_view, name='login'),
    path('logout/', logout_view, name='logout'),
    path('profile/<str:username>/', profile_view, name='profile'),
    path('profile/edit/', edit_profile_view, name='edit_profile'),



    # Google Auth
    path('accounts/', include('allauth.urls')),
]

