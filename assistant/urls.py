from django.urls import path
from . import views

app_name = 'assistant'
urlpatterns = [
    path('', views.upload_document, name='upload'),
    path('chat/<uuid:session_id>/', views.chat_view, name='chat'),
    path('api/ask/', views.ask_question, name='ask_api'),  # AJAX endpoint
]