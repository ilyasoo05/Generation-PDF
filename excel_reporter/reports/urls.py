from django.urls import path
from .views import upload_report_view, upload_and_generate, report_history_view

app_name = 'reports'

urlpatterns = [
    path('', upload_report_view, name='upload'),
    path('generate/', upload_and_generate, name='generate'),
    path('history/', report_history_view, name='history'),
]
