from django.db import models
from django.contrib.auth.models import User

class Hashtag(models.Model):
    title = models.CharField(max_length=64)
    def __str__(self):
        return self.title

class Post(models.Model):
    preview = models.ImageField(upload_to='post_previews', blank=True, null=True)
    # Поле для загрузки самого видео-файла
    video = models.FileField(upload_to='post_videos', blank=True, null=True)
    title = models.CharField(max_length=128)
    description = models.TextField()
    rate = models.FloatField(default=0.0)
    created_date = models.DateTimeField(auto_now_add=True)
    modified_date = models.DateTimeField(auto_now=True)
    hashtags = models.ManyToManyField(Hashtag, related_name='posts')

    def __str__(self):
        return self.title

# КЛАСС ДОЛЖЕН БЫТЬ БЕЗ ОТСТУПА (на одном уровне с Post)
class Comment(models.Model):
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name='comments')
    author = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    text = models.TextField(blank=True, null=True)
    voice = models.FileField(upload_to='voice_comments', blank=True, null=True)
    created_date = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Comment by {self.author} on {self.post.title}"