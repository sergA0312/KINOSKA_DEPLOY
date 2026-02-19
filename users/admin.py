from django.contrib import admin
from users.models import Profile, Message

admin.site.register(Profile)
admin.site.register(Message)