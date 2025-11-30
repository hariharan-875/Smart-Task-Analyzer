from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('api/tasks/', views.TaskListCreate.as_view(), name='task-list-create'),
    path('api/tasks/<int:pk>/', views.TaskRetrieveUpdateDelete.as_view(), name='task-detail'),
    path('api/analyze/', views.AnalyzeAPIView.as_view(), name='analyze'),
    path('api/suggest/', views.SuggestAPIView.as_view(), name='suggest'),
]
