from django.contrib.postgres.search import TrigramSimilarity
from django.shortcuts import render, redirect, get_object_or_404
from django.db.models import Q
from django.http import JsonResponse
from posts.models import Post, Comment, Hashtag
from posts.forms import PostCreateForm, CommentCreateForm


# 1. Главная страница (приветствие)
def home_view(request):
    if request.method == 'GET':
        return render(request, 'layouts/home.html')


# 2. Список всех постов (с умным поиском и фильтром по хэштегам)
from django.contrib.postgres.search import TrigramSimilarity
from django.db.models import Q


def posts_view(request):
    search_text = request.GET.get('search', '').strip()
    tag_name = request.GET.get('tag')

    posts = Post.objects.all()

    if tag_name:
        posts = posts.filter(hashtags__title=tag_name)

    if search_text:
        # МАГИЯ: Считаем схожесть заголовка с тем, что ввел юзер
        posts = posts.annotate(
            similarity=TrigramSimilarity('title', search_text),
        ).filter(
            # Либо слово просто содержится, либо похожесть выше 0.1 (можно крутить)
            Q(similarity__gt=0.1) | Q(title__icontains=search_text) | Q(description__icontains=search_text)
        ).order_by('-similarity')  # Самые похожие — в самом верху

    return render(request, 'posts/posts.html', {'posts': posts, 'search_text': search_text})


# 3. Детальная страница фильма (Плеер + Чат + Голосовые)
def post_detail_view(request, post_id):
    # Ищем фильм по ID из URL
    post = get_object_or_404(Post, id=post_id)

    if request.method == 'GET':
        form = CommentCreateForm()
        # Получаем все комментарии к этому фильму (сначала новые)
        comments = post.comments.all().order_by('-created_date')

        context = {
            'post': post,
            'form': form,
            'comments': comments
        }
        return render(request, 'posts/detali.html', context=context)

    if request.method == 'POST':
        # Обрабатываем текст и аудио-файл из формы
        form = CommentCreateForm(request.POST, request.FILES)
        if form.is_valid():
            new_comment = form.save(commit=False)
            new_comment.post = post  # Привязываем коммент к фильму

            # Если пользователь вошел — записываем его как автора
            if request.user.is_authenticated:
                new_comment.author = request.user

            new_comment.save()
            return redirect('post_detail', post_id=post.id)

        # Если форма невалидна, возвращаем страницу с ошибками
        return render(request, 'posts/detali.html', {'post': post, 'form': form})


# 4. Создание новой публикации (Добавление фильма)
def post_create_view(request):
    if request.method == 'GET':
        return render(request, 'posts/create.html', {'form': PostCreateForm()})

    if request.method == 'POST':
        form = PostCreateForm(request.POST, request.FILES)
        if form.is_valid():
            # Создаем объект фильма из проверенных данных формы
            Post.objects.create(
                preview=form.cleaned_data.get('preview'),
                video=form.cleaned_data.get('video'),
                title=form.cleaned_data.get('title'),
                description=form.cleaned_data.get('description'),
                rate=form.cleaned_data.get('rate'),
            )
            return redirect('posts_list')

        return render(request, 'posts/create.html', {'form': form})


def search_suggestions_view(request):
    query = request.GET.get('q', '').strip()
    if len(query) > 1:
        # Ищем фильмы, названия которых похожи на ввод
        posts = Post.objects.annotate(
            similarity=TrigramSimilarity('title', query),
        ).filter(similarity__gt=0.1).order_by('-similarity')[:5]

        results = [post.title for post in posts]
        return JsonResponse({'results': results})
    return JsonResponse({'results': []})