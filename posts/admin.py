from django.contrib import admin
from posts.models import Post, Hashtag


@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    # Какие колонки показывать в списке
    list_display = ('id', 'title', 'rate', 'created_date', 'modified_date')

    # По каким полям можно фильтровать (справа появится панель)
    list_filter = ('rate', 'hashtags')

    # По каким полям искать (сверху появится строка поиска)
    search_fields = ('title', 'description')

    # Какие поля можно редактировать прямо в списке, не заходя внутрь фильма
    list_editable = ('rate',)

    # По сколько элементов выводить на страницу
    list_per_page = 10


# Регистрация хештегов остается простой
admin.site.register(Hashtag)