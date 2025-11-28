from django.urls import path
from . import views

urlpatterns = [
    # URL для отображения случайного профиля и формы фильтрации
    path('random/', views.random_profile_view, name='random_profile'),
    path('register/', views.user_registration_view, name='user_register'),
    path('login/', views.user_login_view, name='user_login'),
    path('logout/', views.user_logout_view, name='user_logout'),
    path('history/likes/', views.user_likes_view, name='user_likes_history'),
    path('history/dislikes/', views.user_dislikes_view, name='user_dislikes_history'),
    path('history/matches/', views.user_matches_view, name='user_matches_history'),
    path('invitations/', views.invitations_list_view, name='invitations_list'),
    path('invitations/send/<int:match_id>/', views.send_invitation_view, name='send_invitation'),
    path('invitations/respond/<int:invitation_id>/<str:action>/', views.respond_invitation_view,
         name='respond_invitation'),
    # URL для обработки лайков/дизлайков (используем POST-запрос на этот же URL)
    # path('interact/<int:profile_id>/', views.interact_view, name='interact_profile'),
]

