from django.urls import path
from . import views
from .views import DueCreateView, DueUpdateView, DueDeleteView, dues_list

app_name = 'payments'

urlpatterns = [
    path('', views.payment_page, name='payment_page'),
    path('history/', views.payment_history, name='payment_history'),
    path('verify/<str:reference>/', views.verify_payment, name='verify_payment'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('dues/', dues_list, name='dues_list'),
    path('dues/new/', DueCreateView.as_view(), name='due_create'),
    path('dues/<int:pk>/edit/', DueUpdateView.as_view(), name='due_update'),
    path('dues/<int:pk>/delete/', DueDeleteView.as_view(), name='due_delete'),
]