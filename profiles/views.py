# profiles/views.py
import random
import datetime
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.forms import AuthenticationForm
from django.contrib import messages
from django.db.models import Q

from .models import Profile, LikeDislike, CustomUser, Match, Invitation
from .forms import UserRegistrationForm


# --- Функции аутентификации (Регистрация, Вход, Выход) ---

def user_registration_view(request):
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Вы успешно зарегистрированы!')
            return redirect('random_profile')
    else:
        form = UserRegistrationForm()

    return render(request, 'registration/register.html', {'form': form})


def user_login_view(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            email = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(request, email=email, password=password)
            if user is not None:
                login(request, user)
                messages.success(request, 'Вы успешно вошли в систему!')
                return redirect('random_profile')
            else:
                messages.error(request, 'Неверный email или пароль.')
    else:
        form = AuthenticationForm()

    return render(request, 'registration/login.html', {'form': form})


@login_required
def user_logout_view(request):
    logout(request)
    messages.info(request, 'Вы вышли из системы.')
    return redirect('user_login')


# --- Основная логика поиска и взаимодействия (Лайки/Дизлайки/Мэтчи) ---

@login_required
def random_profile_view(request):
    current_user = request.user

    # --- ОБРАБОТКА POST-ЗАПРОСОВ (ЛАЙК/ДИЗЛАЙК) ---
    if request.method == 'POST':
        user_to_id = request.POST.get('user_to_id')
        action = request.POST.get('action')

        if user_to_id and action in ['like', 'dislike']:
            try:
                user_to = CustomUser.objects.get(id=user_to_id)
                is_like_action = (action == 'like')

                LikeDislike.objects.update_or_create(
                    user_from=current_user,
                    user_to=user_to,
                    defaults={'is_like': is_like_action}
                )

                # ЛОГИКА ПРОВЕРКИ МАТЧА
                if is_like_action:
                    reverse_like = LikeDislike.objects.filter(
                        user_from=user_to,
                        user_to=current_user,
                        is_like=True
                    ).exists()

                    if reverse_like:
                        Match.objects.update_or_create(
                            user1=min(current_user, user_to, key=lambda u: u.id),
                            user2=max(current_user, user_to, key=lambda u: u.id),
                        )
                        messages.success(request, f'🎉 У вас мэтч с {user_to.email}!')

                # После взаимодействия всегда делаем редирект
                return redirect('random_profile')

            except CustomUser.DoesNotExist:
                pass
    # --- КОНЕЦ ОБРАБОТКИ POST ---

    # --- ЛОГИКА ОТОБРАЖЕНИЯ СЛУЧАЙНОГО ПРОФИЛЯ С ФИЛЬТРАМИ (GET-запрос) ---

    interacted_user_ids = LikeDislike.objects.filter(user_from=current_user).values_list('user_to_id', flat=True)

    available_profiles_queryset = Profile.objects.exclude(
        Q(user_id__in=list(interacted_user_ids)) | Q(user=current_user)
    )

    # Применяем фильтры из GET-параметров (gender, city, status, age)
    gender_filter = request.GET.get('gender')
    if gender_filter in ['M', 'F']:
        available_profiles_queryset = available_profiles_queryset.filter(gender=gender_filter)

    city_filter = request.GET.get('city')
    if city_filter:
        available_profiles_queryset = available_profiles_queryset.filter(city__icontains=city_filter)

    status_filter = request.GET.get('status')
    if status_filter in ['IN_SEARCH', 'BUSY', 'COMPLICATED']:
        available_profiles_queryset = available_profiles_queryset.filter(status=status_filter)

    age_min = request.GET.get('age_min')
    age_max = request.GET.get('age_max')

    if age_min and age_max and age_min.isdigit() and age_max.isdigit():
        today = datetime.date.today()
        birth_date_max = today - datetime.timedelta(days=int(age_min) * 365.25)
        birth_date_min = today - datetime.timedelta(days=int(age_max) * 365.25)

        available_profiles_queryset = available_profiles_queryset.filter(
            birth_date__gte=birth_date_min,
            birth_date__lte=birth_date_max
        )

    # ОПТИМИЗАЦИЯ ЗАПРОСА: Подгружаем связанные данные заранее
    available_profiles_queryset = available_profiles_queryset.select_related('user', 'main_photo').prefetch_related(
        'photos')

    # Выбираем случайный профиль
    list_of_profiles = list(available_profiles_queryset)
    random_profile = None
    if list_of_profiles:
        random_profile = random.choice(list_of_profiles)

    context = {
        'profile': random_profile,
        'gender_choices': Profile.GENDER_CHOICES,
        'status_choices': Profile.STATUS_CHOICES,
        'current_filters': request.GET,
    }

    return render(request, 'profiles/random_profile.html', context)


# --- История взаимодействий и Мэтчи (оптимизированы) ---

@login_required
def user_likes_view(request):
    likes_sent = LikeDislike.objects.filter(user_from=request.user, is_like=True) \
        .select_related('user_to__profile') \
        .order_by('-timestamp')
    context = {
        'interactions': likes_sent,
        'title': 'Понравившиеся пользователи',
    }
    return render(request, 'profiles/interaction_history.html', context)


@login_required
def user_dislikes_view(request):
    dislikes_sent = LikeDislike.objects.filter(user_from=request.user, is_like=False) \
        .select_related('user_to__profile') \
        .order_by('-timestamp')
    context = {
        'interactions': dislikes_sent,
        'title': 'Непонравившиеся пользователи',
    }
    return render(request, 'profiles/interaction_history.html', context)


@login_required
def user_matches_view(request):
    matches = Match.objects.filter(Q(user1=request.user) | Q(user2=request.user)) \
        .select_related('user1__profile', 'user2__profile') \
        .order_by('-created_at')
    context = {
        'matches': matches,
        'title': 'Ваши мэтчи',
    }
    return render(request, 'profiles/match_list.html', context)


# --- Система приглашений (Свидания/Контакты) (оптимизированы) ---

@login_required
def send_invitation_view(request, match_id):
    match = get_object_or_404(Match, id=match_id)

    if match.user1 == request.user:
        sender = match.user1
        receiver = match.user2
    elif match.user2 == request.user:
        sender = match.user2
        receiver = match.user1
    else:
        return redirect('user_matches_history')

    if Invitation.objects.filter(match=match, sender=sender).exists():
        messages.info(request, 'Вы уже отправили приглашение этому пользователю.')
        return redirect('user_matches_history')

    Invitation.objects.create(
        match=match,
        sender=sender,
        receiver=receiver,
        message="Привет! Хотел бы с тобой обменяться контактами."
    )
    messages.success(request, f'Приглашение отправлено {receiver.email}!')
    return redirect('user_matches_history')


@login_required
def invitations_list_view(request):
    received_invitations = Invitation.objects.filter(receiver=request.user, status='SENT') \
        .select_related('sender__profile', 'receiver__profile') \
        .order_by('-sent_at')

    sent_invitations = Invitation.objects.filter(sender=request.user).exclude(status='SENT') \
        .select_related('sender__profile', 'receiver__profile') \
        .order_by('-sent_at')

    context = {
        'received': received_invitations,
        'sent': sent_invitations,
    }
    return render(request, 'profiles/invitations_list.html', context)


@login_required
def respond_invitation_view(request, invitation_id, action):
    invitation = get_object_or_404(Invitation, id=invitation_id, receiver=request.user, status='SENT')

    if action == 'accept':
        invitation.status = 'ACCEPTED'
        messages.success(request, f'Вы приняли приглашение от {invitation.sender.email}! Контакты в списке мэтчей.')
    elif action == 'decline':
        invitation.status = 'DECLINED'
        messages.info(request, f'Вы отклонили приглашение от {invitation.sender.email}.')

    invitation.save()
    return redirect('invitations_list')
