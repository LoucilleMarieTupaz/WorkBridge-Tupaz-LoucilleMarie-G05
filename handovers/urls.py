from django.urls import path
from . import views

app_name = 'handovers'

urlpatterns = [

    path('', views.handover_list, name='list'),

    path('create/', views.handover_create, name='create'),

    path('assigned/', views.assigned_handover_list, name='assigned'),

    path('history/', views.handover_history, name='history'),

    path('<int:pk>/', views.handover_detail, name='detail'),

    path('<int:pk>/edit/', views.handover_update, name='update'),

    path('<int:pk>/delete/', views.handover_delete, name='delete'),

    path('<int:pk>/progress/', views.handover_progress_update, name='progress_update'),
]