from django.db import models
from django.contrib.auth.models import User
from posts.models import Post


# users/models.py
class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    avatar = models.ImageField(upload_to='avatars/', default='avatars/default.png', blank=True)
    header_image = models.ImageField(upload_to='headers/', blank=True, null=True)  # Фон-рисунок
    bio = models.TextField(max_length=500, blank=True)
    favorites = models.ManyToManyField('posts.Post', related_name='favorited_by', blank=True)

    # СВЯЗЬ ПОДПИСОК (ManyToManyField на самого себя)
    follows = models.ManyToManyField('self', symmetrical=False, related_name='followers', blank=True)

    def __str__(self):
        return self.user.username

class Message(models.Model):
    sender = models.ForeignKey(User, on_delete=models.CASCADE, related_name='sent_messages')
    receiver = models.ForeignKey(User, on_delete=models.CASCADE, related_name='received_messages')
    text = models.TextField()
    created_date = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"От {self.sender} к {self.receiver}"