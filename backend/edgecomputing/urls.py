from django.urls import path
from .views import upload_file, get_file_result

urlpatterns = [
    path('upload/', upload_file, name='upload_file'),
    path('files/<int:file_id>/', get_file_result, name='get_file_result'),
]