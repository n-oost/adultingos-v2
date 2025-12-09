from django.urls import path
from . import views

urlpatterns = [
    path('', views.QuizListView.as_view(), name='quiz-list'),
    path('<slug:slug>/', views.QuizDetailView.as_view(), name='quiz-detail'),
]
