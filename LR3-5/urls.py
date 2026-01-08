from django.urls import path
from . import views

app_name = 'polls'

urlpatterns = [
    # Основные маршруты опросов
    path('', views.index, name='index'),
    path('<int:question_id>/', views.detail, name='detail'),
    path('<int:question_id>/results/', views.results, name='results'),
    path('<int:question_id>/vote/', views.vote, name='vote'),
    
    # Маршруты аутентификации
    path('login/', views.login_view, name='login'),
    path('register/', views.register_view, name='register'),
    path('logout/', views.logout_view, name='logout'),
    
    # Маршруты для создания и управления опросами
    path('create/', views.create_poll, name='create_poll'),
    path('my-polls/', views.my_polls, name='my_polls'),
]