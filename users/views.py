import random
import base64
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.core.mail import send_mail
from django.db.models import Q
from django.core.files.base import ContentFile
from django.http import JsonResponse

from users.models import Profile, Message
from users.forms import RegisterForm, LoginForm, ProfileEditForm
from posts.models import Post


# 1. РЕГИСТРАЦИЯ С ОТПРАВКОЙ КОДА
def register_view(request):
    if request.method == 'GET':
        return render(request, 'users/register.html', {'form': RegisterForm()})

    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            code = str(random.randint(100000, 999999))
            request.session['reg_code'] = code
            request.session['reg_data'] = form.cleaned_data

            send_mail(
                'Код регистрации KINOSHKA',
                f'Ваш проверочный код: {code}',
                None,
                [form.cleaned_data['email']],
                fail_silently=False,
            )
            return redirect('verify_email')
        return render(request, 'users/register.html', {'form': form})


# 2. ПОДТВЕРЖДЕНИЕ КОДА ИЗ GMAIL
def verify_email_view(request):
    if request.method == 'POST':
        user_code = request.POST.get('code')
        correct_code = request.session.get('reg_code')
        reg_data = request.session.get('reg_data')

        if user_code == correct_code and reg_data:
            user = User.objects.create_user(
                username=reg_data['username'],
                email=reg_data['email'],
                password=reg_data['password'],
                first_name=reg_data.get('first_name', ''),
                last_name=reg_data.get('last_name', '')
            )
            # Сразу создаем профиль, чтобы не было ошибок
            Profile.objects.create(user=user)

            login(request, user, backend='django.contrib.auth.backends.ModelBackend')

            del request.session['reg_code']
            del request.session['reg_data']
            return redirect('home')
    return render(request, 'users/verify.html')


# 3. ВХОД
def login_view(request):
    if request.method == 'GET':
        return render(request, 'users/login.html', {'form': LoginForm()})

    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            user = authenticate(
                username=form.cleaned_data['username'],
                password=form.cleaned_data['password']
            )
            if user:
                login(request, user, backend='django.contrib.auth.backends.ModelBackend')
                return redirect('home')
            form.add_error(None, "Неверный логин или пароль")
        return render(request, 'users/login.html', {'form': form})


# 4. ВЫХОД
def logout_view(request):
    logout(request)
    return redirect('home')


# 5. ПРОФИЛЬ
def profile_view(request, username):
    user_obj = get_object_or_404(User, username=username)
    profile_obj, created = Profile.objects.get_or_create(user=user_obj)
    favorites = profile_obj.favorites.all()

    messages = []
    if request.user.is_authenticated:
        messages = Message.objects.filter(
            (Q(sender=request.user, receiver=user_obj) | Q(sender=user_obj, receiver=request.user))
        ).order_by('created_date')

    return render(request, 'users/profile.html', {
        'profile_user': user_obj,
        'profile': profile_obj,
        'favorites': favorites,
        'messages': messages
    })


# 6. РЕДАКТИРОВАНИЕ ПРОФИЛЯ (С РИСОВАНИЕМ)
@login_required
def edit_profile_view(request):
    if request.method == 'POST':
        profile = request.user.profile
        form = ProfileEditForm(request.POST, request.FILES, instance=profile)

        # Логика сохранения рисунка с холста
        header_data = request.POST.get('header_data')
        if header_data and "base64" in header_data:
            format, imgstr = header_data.split(';base64,')
            ext = format.split('/')[-1]
            data = ContentFile(base64.b64decode(imgstr), name=f'header_{profile.id}.{ext}')
            profile.header_image = data

        if form.is_valid():
            form.save()
            profile.save()
    return redirect('profile', username=request.user.username)


# 7. ИЗБРАННОЕ (СЕРДЕЧКИ) — ТА САМАЯ ВЬЮШКА
@login_required
def toggle_favorite_view(request, post_id):
    post = get_object_or_404(Post, id=post_id)
    profile = request.user.profile

    if post in profile.favorites.all():
        profile.favorites.remove(post)
    else:
        profile.favorites.add(post)

    # Возвращаем пользователя на ту же страницу, где он нажал сердечко
    return redirect(request.META.get('HTTP_REFERER', 'posts_list'))


# 8. ПОДПИСКИ
@login_required
def toggle_follow_view(request, username):
    target_user = get_object_or_404(User, username=username)
    if request.user != target_user:
        if target_user.profile in request.user.profile.follows.all():
            request.user.profile.follows.remove(target_user.profile)
        else:
            request.user.profile.follows.add(target_user.profile)
    return redirect('profile', username=username)


# 9. ЛИЧНЫЕ СООБЩЕНИЯ (ЧАТ)
@login_required
def chat_view(request, username):
    recipient = get_object_or_404(User, username=username)
    if request.method == 'POST':
        text = request.POST.get('text')
        if text:
            Message.objects.create(sender=request.user, receiver=recipient, text=text)
            return redirect('chat', username=username)

    messages = Message.objects.filter(
        (Q(sender=request.user, receiver=recipient) | Q(sender=recipient, receiver=request.user))
    ).order_by('created_date')

    return render(request, 'users/chat.html', {'recipient': recipient, 'chat_messages': messages})


# 10. ПОДСКАЗКИ ДЛЯ ПОИСКА
def search_suggestions_view(request):
    query = request.GET.get('q', '').strip()
    if len(query) > 1:
        posts = Post.objects.filter(title__icontains=query)[:5]
        results = [post.title for post in posts]
        return JsonResponse({'results': results})
    return JsonResponse({'results': []})