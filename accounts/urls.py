from django.urls import path
from . import views

app_name = 'accounts'

urlpatterns = [
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
    # path('register/', views.register, name='register'),
    # path('profile/complete/', views.complete_profile, name='complete_profile'),
    # path('profile/', views.profile, name='profile'),
]